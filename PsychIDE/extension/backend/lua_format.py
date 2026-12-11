"""Lua formatting (re-indent) and folding ranges for PsychIDE.

Deliberately conservative: only leading indentation and trailing
whitespace change. String/comment contents are never touched (block
keywords are counted on a masked copy of each line).
"""

import re
from typing import Any, Dict, List

from lua_validator import _mask_strings_and_comments

_OPENERS = re.compile(r"\b(function|if|for|while|do|repeat)\b")
# `do` after for/while is part of the same block, not a second opener.
_FOR_WHILE_DO = re.compile(r"\b(?:for|while)\b.*\bdo\b")
_CLOSERS = re.compile(r"\b(end|until)\b")
_MID = re.compile(r"^\s*(else|elseif|until)\b")


def _block_delta(masked_line: str) -> int:
    opens = len(_OPENERS.findall(masked_line))
    if _FOR_WHILE_DO.search(masked_line):
        opens -= 1
    # `if ... then` is one block; `then` is not counted as an opener.
    closes = len(_CLOSERS.findall(masked_line))
    return opens - closes


def format_lua(text: str, tab_size: int = 4, insert_spaces: bool = True) -> str:
    indent_unit = " " * tab_size if insert_spaces else "\t"
    masked_lines = _mask_strings_and_comments(text).split("\n")
    out: List[str] = []
    depth = 0
    for raw, masked in zip(text.split("\n"), masked_lines):
        stripped = raw.strip()
        if not stripped:
            out.append("")
            continue
        line_depth = depth
        if _MID.match(masked) or masked.lstrip().startswith("end"):
            line_depth = max(depth - 1, 0)
        out.append(indent_unit * line_depth + stripped)
        depth = max(depth + _block_delta(masked), 0)
    result = "\n".join(out)
    if text.endswith("\n") and not result.endswith("\n"):
        result += "\n"
    return result


def folding_ranges(text: str) -> List[Dict[str, Any]]:
    masked_lines = _mask_strings_and_comments(text).split("\n")
    ranges: List[Dict[str, Any]] = []
    stack: List[int] = []
    for idx, masked in enumerate(masked_lines):
        stripped = masked.strip()
        if not stripped:
            continue
        # Closers first so `end` pairs with the innermost opener.
        for _ in _CLOSERS.findall(masked):
            if stack:
                start = stack.pop()
                if idx > start:
                    ranges.append({
                        "startLine": start,
                        "startCharacter": len(masked_lines[start]),
                        "endLine": idx - 1 if idx - 1 > start else start,
                        "endCharacter": len(masked_lines[idx - 1]) if idx > start else 0,
                    })
        opens = len(_OPENERS.findall(masked))
        if _FOR_WHILE_DO.search(masked):
            opens -= 1
        # A block that opens and closes on one line needs no fold.
        net = opens - len(_CLOSERS.findall(masked))
        for _ in range(max(net, 0)):
            stack.append(idx)
    ranges.sort(key=lambda r: (r["startLine"], -r["endLine"]))
    return ranges
