"""Verify compiled wellmanifest/registry Policy DSL projections for wellmanifest/polycell."""

from __future__ import annotations

import hashlib
import json
import shutil
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def _verify_projection(proj_path: Path) -> dict:
    meta_path = Path(f"{proj_path}.meta.json")
    assert proj_path.is_file() and not proj_path.is_symlink()
    assert meta_path.is_file() and not meta_path.is_symlink()
    raw = proj_path.read_bytes()
    doc = json.loads(raw.decode("utf-8"))
    meta = json.loads(meta_path.read_text(encoding="utf-8"))
    if doc.get("authority") != "catalog_only_no_execution_grant" or doc.get("grants_execution_authority") is not False:
        raise ValueError("REG-AUTH-001: projection cannot grant execution authority")
    actual_sha = f"sha256:{hashlib.sha256(raw).hexdigest()}"
    if meta.get("artifactSha256") != actual_sha:
        raise ValueError(f"REG-DRIFT-001: artifactSha256 mismatch ({meta.get('artifactSha256')} != {actual_sha})")
    if meta.get("specSha256") != doc.get("spec_sha256"):
        raise ValueError("REG-DRIFT-002: specSha256 mismatch")
    return doc


class RegistryPolicyDSLTests(unittest.TestCase):
    def test_polycell_services_and_endpoints_parity(self) -> None:
        gen = ROOT / "contracts" / "registry" / "generated"
        self.assertTrue((gen / "endpoints-registry.toon").is_file())

        svc_doc = _verify_projection(gen / "services-registry.json")
        ep_doc = _verify_projection(gen / "endpoints-registry.json")
        src = json.loads((ROOT / "gen" / "registry.json").read_text(encoding="utf-8"))

        self.assertEqual(
            sorted(e["id"] for e in svc_doc["entries"]),
            sorted(s["id"] for s in src["services"]),
        )
        self.assertEqual(len(ep_doc["entries"]), len(src["endpoints"]))

    def test_polycell_projection_rejects_tamper_and_authority(self) -> None:
        src_proj = ROOT / "contracts" / "registry" / "generated" / "services-registry.json"
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            dst_proj = tmp_path / "services-registry.json"
            shutil.copy2(src_proj, dst_proj)
            shutil.copy2(Path(f"{src_proj}.meta.json"), Path(f"{dst_proj}.meta.json"))

            dst_proj.write_bytes(dst_proj.read_bytes() + b"\n")
            with self.assertRaisesRegex(ValueError, "REG-DRIFT-001"):
                _verify_projection(dst_proj)

            doc = json.loads(src_proj.read_text(encoding="utf-8"))
            doc["grants_execution_authority"] = True
            dst_proj.write_text(json.dumps(doc), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "REG-AUTH-001"):
                _verify_projection(dst_proj)


if __name__ == "__main__":
    unittest.main()
