"""Zero-skip conformance and live-invocation tests for standard/dockuri.json."""

from __future__ import annotations

import importlib.util
import json
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

MANIFEST_PATH = ROOT / "standard" / "dockuri.json"


def _load_strict(path: Path) -> dict:
    def unique_object(pairs: list[tuple[str, object]]) -> dict:
        result: dict = {}
        for key, value in pairs:
            if key in result:
                raise ValueError(f"duplicate JSON key: {key}")
            result[key] = value
        return result

    return json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=unique_object)


def _load_module_from_path(rel_path: str):
    path = ROOT / rel_path
    module_name = f"polycell_manifest_{rel_path.replace('/', '_').removesuffix('.py')}"
    spec = importlib.util.spec_from_file_location(module_name, path)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


class PolycellDockuriManifestTests(unittest.TestCase):
    def test_manifest_is_closed_read_only_and_non_authoritative(self) -> None:
        manifest = _load_strict(MANIFEST_PATH)
        self.assertEqual(manifest["schema"], "wellmanifest.dockuri/manifest/v1")
        self.assertEqual(manifest["app"], "wellmanifest-polycell")
        self.assertEqual(manifest["repository"], "https://github.com/wellmanifest/polycell")
        self.assertEqual(manifest["authority"], "catalog_only_no_execution_grant")
        self.assertIs(manifest["grants_execution_authority"], False)

        ops = manifest["operations"]
        self.assertEqual(len(ops), 6)
        ids = [op["id"] for op in ops]
        uris = [op["uri"] for op in ops]
        self.assertEqual(len(ids), len(set(ids)))
        self.assertEqual(len(uris), len(set(uris)))

        for op in ops:
            self.assertTrue(op["uri"].startswith("proc://wellmanifest-polycell/"))
            self.assertTrue(op["uri"].endswith("/v1"))
            self.assertTrue(op["effects"])
            self.assertTrue(set(op["effects"]).issubset({"pure", "read"}))
            self.assertEqual(op["inputSchema"]["type"], "object")
            self.assertIs(op["inputSchema"]["additionalProperties"], False)
            self.assertEqual(op["outputSchema"]["type"], "object")
            self.assertIs(op["outputSchema"]["additionalProperties"], False)

    def test_runtime_refs_resolve_and_invoke_all_six_operations(self) -> None:
        manifest = _load_strict(MANIFEST_PATH)
        resolved: dict[str, object] = {}
        for op in manifest["operations"]:
            rel_path, symbol = op["runtimeRef"].split(":", 1)
            self.assertTrue(
                rel_path.startswith(("standard/", "tools/polycell/")),
                rel_path,
            )
            module = _load_module_from_path(rel_path)
            target = getattr(module, symbol, None)
            self.assertTrue(callable(target), f"{op['runtimeRef']} is not callable")
            resolved[op["id"]] = target

        conformance_run = resolved["polycell_conformance_run"]
        assert callable(conformance_run)
        self.assertEqual(conformance_run(ROOT), [])

        interface_hash = resolved["polycell_interface_hash"]
        assert callable(interface_hash)
        digest = interface_hash(
            {
                "urn": "urn:wm:cell:demo:add:v1",
                "owner": "python",
                "input": {},
                "output": {},
                "types": {},
                "effects": ["pure"],
            }
        )
        self.assertRegex(digest, re.compile(r"^[0-9a-f]{12}$"))

        has_forbidden_io = resolved["polycell_has_forbidden_io"]
        assert callable(has_forbidden_io)
        self.assertIs(has_forbidden_io("py", "def add(a, b): return a + b\n"), False)
        self.assertIs(has_forbidden_io("py", "print('hi')\n"), True)

        guard_matches = resolved["polycell_guard_matches"]
        assert callable(guard_matches)
        self.assertIs(guard_matches('$.status == "ok"', {"status": "ok"}), True)
        self.assertIs(guard_matches('$.status == "ok"', {"status": "fail"}), False)

        outputs_equal = resolved["polycell_outputs_equal"]
        assert callable(outputs_equal)
        self.assertIs(outputs_equal({"v": 1}, {"v": 1}), True)
        self.assertIs(outputs_equal({"v": 1}, {"v": 2}), False)

        inventory_src = resolved["polycell_inventory_src"]
        assert callable(inventory_src)
        inv = inventory_src(ROOT / "tools/polycell")
        self.assertIsInstance(inv, dict)
        self.assertTrue(inv)


if __name__ == "__main__":
    unittest.main()
