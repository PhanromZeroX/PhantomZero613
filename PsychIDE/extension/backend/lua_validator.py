"""
Lua code validator - checks Lua code against the Psych Engine v1.0.4 API.

Single source of truth: psych_api.json (functions, callbacks, globals).
No hardcoded API tables live here anymore.
"""

import difflib
import re
from typing import Any, Dict, List, Optional, Tuple

# Lua 5.1 standard globals that are legitimately callable in Psych scripts.
LUA_STDLIB = {
    "print", "pairs", "ipairs", "next", "type", "tostring", "tonumber",
    "select", "unpack", "require", "pcall", "xpcall", "error", "assert",
    "setmetatable", "getmetatable", "rawget", "rawset", "rawequal",
    "collectgarbage", "loadstring", "load", "dofile", "loadfile",
    "setmetatable", "gcinfo", "newproxy",
}
LUA_KEYWORDS = {
    "and", "break", "do", "else", "elseif", "end", "false", "for",
    "function", "goto", "if", "in", "local", "nil", "not", "or",
    "repeat", "return", "then", "true", "until", "while",
}


def _mask_strings_and_comments(code: str) -> str:
    """Blank out string/comment contents, preserving length and newlines."""
    out = list(code)
    i, n = 0, len(code)
    while i < n:
        if code.startswith("--[[", i) or code.startswith("--[=[", i):
            end = code.find("]]", i + 4)
            end = n if end == -1 else end + 2
            for j in range(i, end):
                if out[j] != "\n":
                    out[j] = " "
            i = end
        elif code.startswith("--", i):
            end = code.find("\n", i)
            end = n if end == -1 else end
            for j in range(i, end):
                out[j] = " "
            i = end
        elif code.startswith("[[", i):
            end = code.find("]]", i + 2)
            end = n if end == -1 else end + 2
            for j in range(i, end):
                if out[j] != "\n":
                    out[j] = " "
            i = end
        elif code[i] in "'\"":
            quote = code[i]
            j = i + 1
            while j < n:
                if code[j] == "\\":
                    j += 2
                    continue
                if code[j] == quote or code[j] == "\n":
                    break
                j += 1
            for k in range(i, min(j + 1, n)):
                if out[k] != "\n":
                    out[k] = " "
            i = j + 1
        else:
            i += 1
    return "".join(out)


class LuaValidator:
    """Validates Lua code against the Psych Engine API database."""

    def __init__(self, api_db: Optional[Dict[str, Any]] = None):
        self.errors: List[Dict[str, Any]] = []
        self.warnings: List[Dict[str, Any]] = []
        self.api_db = api_db or {}
        self.functions = self._build_specs(self.api_db.get("functions", []))
        self.callbacks = self._build_specs(self.api_db.get("callbacks", []))
        self.PSYCH_GLOBALS = {
            g["name"]: g.get("type", "any")
            for g in self.api_db.get("globals", [])
            if isinstance(g, dict) and g.get("name")
        }
        self._known_names = sorted(
            set(self.functions) | set(self.callbacks) | LUA_STDLIB
        )

    @staticmethod
    def _build_specs(entries: List[Dict[str, Any]]) -> Dict[str, Dict[str, Any]]:
        specs: Dict[str, Dict[str, Any]] = {}
        for entry in entries:
            name = entry.get("name")
            if not name:
                continue
            args = entry.get("args", []) or []
            normalized = []
            for arg in args:
                if isinstance(arg, dict):
                    normalized.append({
                        "name": arg.get("name", "arg"),
                        "type": arg.get("type", "any"),
                        "optional": bool(arg.get("optional")),
                    })
                else:  # legacy plain-string arg
                    normalized.append({"name": str(arg), "type": "any", "optional": False})
            required = sum(1 for a in normalized if not a["optional"])
            specs[name] = {
                "params": [a["name"] for a in normalized],
                "args": normalized,
                "min_args": required,
                "max_args": len(normalized),
                "return": entry.get("return", entry.get("return_type", "void")),
                "description": entry.get("description", ""),
                "deprecated": bool(entry.get("deprecated")),
                "replacedBy": entry.get("replacedBy"),
            }
        return specs

    # ------------------------------------------------------------ public
    def validate(self, lua_code: str) -> Tuple[List[Dict], List[Dict]]:
        self.errors = []
        self.warnings = []
        masked = _mask_strings_and_comments(lua_code)
        defined = self._defined_function_names(masked)
        self._check_function_calls(lua_code, masked, defined)
        for line_no, line in enumerate(lua_code.split("\n"), 1):
            self._check_shader_usage(line, line_no)
        return self.errors, self.warnings

    def get_diagnostics(self) -> Dict[str, List[Dict]]:
        return {"errors": self.errors, "warnings": self.warnings}

    # ------------------------------------------------------------ helpers
    @staticmethod
    def _defined_function_names(masked: str) -> set:
        names = set()
        for m in re.finditer(r"\bfunction\s+([A-Za-z_]\w*)\s*\(", masked):
            names.add(m.group(1))
        for m in re.finditer(r"\b([A-Za-z_]\w*)\s*=\s*function\s*\(", masked):
            names.add(m.group(1))
        return names

    @staticmethod
    def _line_col(text: str, offset: int) -> Tuple[int, int]:
        line = text.count("\n", 0, offset) + 1
        col = offset - (text.rfind("\n", 0, offset) + 1)
        return line, col

    def _call_arg_spans(self, masked: str, code: str, open_paren: int) -> Optional[List[Tuple[int, int]]]:
        """(start, end) spans of top-level args of the call whose '(' is at open_paren."""
        depth = 0
        start = open_paren + 1
        spans: List[Tuple[int, int]] = []
        i = open_paren
        while i < len(masked):
            char = masked[i]
            if char in "([{":
                depth += 1
            elif char in ")]}":
                depth -= 1
                if depth == 0:
                    if code[start:i].strip() or spans:  # masked strings look empty
                        spans.append((start, i))
                    return spans
            elif char == "," and depth == 1:
                spans.append((start, i))
                start = i + 1
            i += 1
        return None  # unbalanced; structure analyzer reports it

    def _check_function_calls(self, code: str, masked: str, defined: set):
        for match in re.finditer(r"([A-Za-z_]\w*)\s*\(", masked):
            name = match.group(1)
            start = match.start(1)
            if name in LUA_KEYWORDS:
                continue
            # Skip definitions: `function name(` / `local function name(`
            before = masked[max(0, start - 20):start].rstrip()
            if before.endswith("function"):
                # Callback definitions still get their parameter count checked.
                callback = self.callbacks.get(name)
                if callback is not None:
                    spans = self._call_arg_spans(masked, code, match.end() - 1)
                    if spans is not None:
                        line_no, col = self._line_col(code, start)
                        args = [masked[a:b].strip() for a, b in spans]
                        self._check_arity(name, args, callback, line_no, col,
                                          "psych-callback-arity")
                continue
            # Skip method/field calls: obj.name( / obj:name(
            if before.endswith(".") or before.endswith(":"):
                continue
            spans = self._call_arg_spans(masked, code, match.end() - 1)
            if spans is None:
                continue
            args = [masked[a:b].strip() for a, b in spans]
            line_no, col = self._line_col(code, start)
            spec = self.functions.get(name)
            if spec is not None:
                self._check_arity(name, args, spec, line_no, col, "psych-arity")
                # Type-check against the ORIGINAL text (literals live there),
                # sliced by the masked-text spans so strings can't break parsing.
                raw_args = [code[a:b].strip() for a, b in spans]
                self._check_argument_types(name, raw_args, spec["args"], line_no, col)
                if spec["deprecated"]:
                    hint = f" Use {spec['replacedBy']} instead." if spec["replacedBy"] else ""
                    self.warnings.append({
                        "line": line_no, "col": col, "length": len(name),
                        "code": "psych-deprecated",
                        "message": f"{name} is deprecated in Psych Engine 1.0.4.{hint}",
                        "severity": "warning",
                    })
                continue
            callback = self.callbacks.get(name)
            if callback is not None:
                self._check_arity(name, args, callback, line_no, col, "psych-callback-arity")
                continue
            if name in LUA_STDLIB or name in defined:
                continue
            suggestion = difflib.get_close_matches(name, self._known_names, n=1, cutoff=0.6)
            message = f"Unknown function: {name}"
            if suggestion:
                message += f". Did you mean {suggestion[0]}?"
            self.warnings.append({
                "line": line_no, "col": col, "length": len(name),
                "code": "psych-unknown-function",
                "message": message,
                "severity": "info",
            })

    def _check_arity(self, name, args, spec, line_no, col, code):
        count = len(args)
        low, high = spec["min_args"], spec["max_args"]
        if low <= count <= high:
            return
        if low == high:
            expected = f"{low} args"
        else:
            expected = f"{low}-{high} args"
        self.errors.append({
            "line": line_no, "col": col, "length": len(name), "code": code,
            "message": f"Argument mismatch: {name} expects {expected}, but got {count}.",
        })

    def _check_argument_types(self, func_name, args, specs, line_no, col):
        for index, (argument, spec) in enumerate(zip(args, specs)):
            expected = spec.get("type", "").lower()
            expected = {"bool": "boolean", "int": "number", "float": "number"}.get(expected, expected)
            actual = self._literal_type(argument)
            if not expected or expected in ("any", "dynamic") or actual is None or actual == expected:
                continue
            self.errors.append({
                "line": line_no, "col": col, "length": len(func_name),
                "code": "psych-type",
                "message": f"Argument {index + 1} of {func_name} expects {expected}, but got {actual}.",
            })

    @staticmethod
    def _literal_type(argument: str) -> Optional[str]:
        value = argument.strip()
        if re.fullmatch(r"(['\"]).*\1", value, flags=re.DOTALL):
            return "string"
        if re.fullmatch(r"-?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][+-]?\d+)?", value):
            return "number"
        if value in ("true", "false"):
            return "boolean"
        if value.startswith("{") and value.endswith("}"):
            return "table"
        if value.startswith("function"):
            return "function"
        if value == "nil":
            return None  # nil is legal for optional params; stay quiet
        return None

    def _check_shader_usage(self, line: str, line_no: int):
        if "initLuaShader" in line:
            match = re.search(r"initLuaShader\s*\(\s*['\"]([^'\"]+)['\"]\s*\)", line)
            if match and (".frag" in match.group(1) or ".vsh" in match.group(1)):
                shader_name = match.group(1)
                self.errors.append({
                    "line": line_no,
                    "col": line.find(shader_name),
                    "length": len(shader_name),
                    "code": "psych-shader-name",
                    "message": f'Invalid Shader Name: "{shader_name}". Do not include .frag or .vsh extensions.',
                })
