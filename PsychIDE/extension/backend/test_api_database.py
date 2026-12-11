import contextlib
import io
import json
import unittest
from pathlib import Path

from lua_format import folding_ranges, format_lua
from lua_validator import LuaValidator
from psych_lsp import PsychLanguageServer

DB = json.loads((Path(__file__).parent / "psych_api.json").read_text(encoding="utf-8"))


class ApiDatabaseTests(unittest.TestCase):
    def test_full_v104_coverage(self):
        self.assertGreaterEqual(len(DB["functions"]), 200)
        self.assertGreaterEqual(len(DB["callbacks"]), 40)
        self.assertGreaterEqual(len(DB["globals"]), 80)
        names = [f["name"] for f in DB["functions"]]
        self.assertEqual(len(names), len(set(names)))

    def test_start_tween_real_signature(self):
        # startTween exists in 1.0.4: (tag, object, valuesTable, options?)
        entry = next(f for f in DB["functions"] if f["name"] == "startTween")
        self.assertEqual([a["name"] for a in entry["args"]],
                         ["tag", "object", "values", "options"])
        self.assertTrue(entry["args"][3]["optional"])

    def test_every_arg_typed(self):
        for entry in DB["functions"] + DB["callbacks"]:
            for arg in entry["args"]:
                self.assertIn("type", arg, entry["name"])


class DiagnosticsUpgradeTests(unittest.TestCase):
    def setUp(self):
        self.validator = LuaValidator(DB)

    def test_optional_args_arity_range(self):
        errors, _ = self.validator.validate("playAnim('boyfriend', 'idle')\n")
        self.assertEqual(errors, [])
        errors, _ = self.validator.validate("playAnim('boyfriend')\n")
        self.assertEqual([e["code"] for e in errors], ["psych-arity"])

    def test_unknown_function_did_you_mean(self):
        _, warnings = self.validator.validate("makeLuaSprtie('a', 'b', 0, 0)\n")
        unknown = [w for w in warnings if w["code"] == "psych-unknown-function"]
        self.assertEqual(len(unknown), 1)
        self.assertIn("Did you mean makeLuaSprite?", unknown[0]["message"])

    def test_deprecated_function_warns_with_replacement(self):
        _, warnings = self.validator.validate("objectPlayAnimation('dad', 'idle')\n")
        dep = [w for w in warnings if w["code"] == "psych-deprecated"]
        self.assertEqual(len(dep), 1)
        self.assertIn("playAnim", dep[0]["message"])

    def test_strings_and_comments_not_scanned(self):
        code = "-- makeLuaSprite('only')\nlocal s = 'debugPrint()'\n"
        errors, warnings = self.validator.validate(code)
        self.assertEqual(errors, [])
        self.assertEqual([w for w in warnings
                          if w["code"] == "psych-unknown-function"], [])

    def test_locally_defined_function_not_unknown(self):
        code = "local function helper(x)\n    return x\nend\nhelper(1)\n"
        _, warnings = self.validator.validate(code)
        self.assertEqual([w for w in warnings
                          if w["code"] == "psych-unknown-function"], [])

    def test_method_calls_not_unknown(self):
        _, warnings = self.validator.validate("sprite:play('idle')\n")
        self.assertEqual([w for w in warnings
                          if w["code"] == "psych-unknown-function"], [])

    def test_nested_call_arg_count(self):
        errors, _ = self.validator.validate(
            "makeLuaSprite('bg', getProperty('x.y'), 0, 0)\n")
        self.assertEqual(errors, [])


class FormattingFoldingTests(unittest.TestCase):
    def test_reindents_blocks(self):
        code = "function onCreate()\nmakeLuaSprite('a','b',0,0)\nif true then\ndebugPrint('x')\nend\nend\n"
        out = format_lua(code)
        self.assertIn("\n    makeLuaSprite", out)
        self.assertIn("\n        debugPrint", out)
        self.assertTrue(out.endswith("end\n"))

    def test_for_do_not_double_indented(self):
        code = "for i = 1, 3 do\ndebugPrint(i)\nend\n"
        self.assertIn("\n    debugPrint(i)", format_lua(code))

    def test_folding_ranges(self):
        code = "function onCreate()\n    debugPrint('x')\n    debugPrint('y')\nend\n"
        ranges = folding_ranges(code)
        self.assertEqual(len(ranges), 1)
        self.assertEqual(ranges[0]["startLine"], 0)
        self.assertEqual(ranges[0]["endLine"], 2)


class ServerSurfaceTests(unittest.TestCase):
    def setUp(self):
        self.server = PsychLanguageServer()
        self.uri = "file:///workspace/song.lua"

    def open_doc(self, text):
        with contextlib.redirect_stdout(io.StringIO()):
            self.server.did_open({"textDocument": {"uri": self.uri, "text": text}})

    def test_capabilities_advertise_formatting_and_folding(self):
        caps = self.server.initialize({"rootUri": None})["capabilities"]
        self.assertTrue(caps["documentFormattingProvider"])
        self.assertTrue(caps["foldingRangeProvider"])

    def test_completion_typed_and_deduped(self):
        self.open_doc("make")
        result = self.server.completion({
            "textDocument": {"uri": self.uri},
            "position": {"line": 0, "character": 4},
        })
        labels = [item["label"] for item in result["items"]]
        self.assertEqual(len(labels), len(set(labels)))
        entry = next(i for i in result["items"] if i["label"] == "makeLuaSprite")
        self.assertIn("id: string", entry["detail"])
        self.assertIn("curBeat", labels)  # globals complete too

    def test_hover_global(self):
        self.open_doc("debugPrint(curBeat)")
        result = self.server.hover({
            "textDocument": {"uri": self.uri},
            "position": {"line": 0, "character": 13},
        })
        self.assertIn("Global", result["contents"]["value"])

    def test_semantic_tokens_non_overlapping(self):
        self.open_doc("function onCreate() makeLuaSprite('a', 'b', 0, 0) end")
        data = self.server.get_semantic_tokens(
            {"textDocument": {"uri": self.uri}})["data"]
        line = char = 0
        spans = []
        for i in range(0, len(data), 5):
            d_line, d_char, length = data[i], data[i + 1], data[i + 2]
            line += d_line
            char = char + d_char if d_line == 0 else d_char
            spans.append((line, char, char + length))
        for (_, s1, e1), (_, s2, _) in zip(spans, spans[1:]):
            self.assertLessEqual(e1, s2)


if __name__ == "__main__":
    unittest.main()
