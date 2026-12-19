"""Verify the fork test adapter preserves coverage and fails on contract drift."""

import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest

SPEC = importlib.util.spec_from_file_location("test_archify", Path(__file__).resolve().parents[1] / "scripts/test_archify.py")
RUNNER = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(RUNNER)


class ArchifyRunnerTests(unittest.TestCase):
    def test_shard_boundaries(self):
        for valid in ("1/1", "1/2", "2/2"):
            self.assertEqual(RUNNER.shard(valid), valid)
        for invalid in ("0/2", "3/2", "1/0", "1", "-1/2", "1/100", "01/2"):
            with self.subTest(invalid=invalid), self.assertRaises(argparse.ArgumentTypeError):
                RUNNER.shard(invalid)

    def test_stage_replaces_runtime_and_adapts_exact_notice_version(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            source, workspace = root / "local", root / "upstream"
            source.mkdir()
            (workspace / "archify").mkdir(parents=True)
            (workspace / "scripts").mkdir()
            for path, version in ((source, "16.29.0"), (workspace / "archify", "16.28.0")):
                (path / "package.json").write_text(json.dumps({"devDependencies": {"simple-icons": version}}))
            (source / "runtime.mjs").write_text("local fork")
            for path in (source, workspace / "archify"):
                for name in ("NOTICE", "LICENSE", "LICENSE-MIT"):
                    (path / name).write_text(f"{name} <terms>\n")
            (source / "THIRD_PARTY_NOTICES.md").write_text("complete local notices")
            (workspace / "archify/THIRD_PARTY_NOTICES.md").write_text("upstream notices")
            upstream_block = RUNNER.embedded_notices(workspace / "archify")
            self.assertIn("\\u003cterms>", upstream_block)
            (workspace / "examples").mkdir()
            page = workspace / "examples/web-app-rendered.html"
            page.write_text(f"<script>{upstream_block}</script><p>render</p>"
                            f"<iframe srcdoc=\"{RUNNER.attribute_escape(upstream_block)}\"></iframe>")
            receipt = workspace / "examples/web-app-rendered.receipt.json"
            receipt.write_text(json.dumps({"artifact": {
                "sha256": hashlib.sha256(page.read_bytes()).hexdigest(), "bytes": len(page.read_bytes())}}))
            unrelated = workspace / "examples/older.html"
            unrelated.write_text('<script>"older notices"</script>')
            (source / "node_modules").mkdir()
            (source / "node_modules/generated").touch()
            (workspace / "archify/stale.mjs").touch()
            contract = workspace / "scripts/third-party-notices-contract.mjs"
            contract.write_text("16.28.0\n" * 4 + "keep every disclosure check")
            fork_manifest = "https://fork.example/stable.json"
            (source / "skill-release.json").write_text(json.dumps({"updateManifestUrl": fork_manifest}))
            (workspace / "test").mkdir()
            pinned = {
                "clean-skill-staging": ("Simple Icons 16.28.0\n", 2),
                "release-package-gates": ("Simple Icons 16.28.0\n", 2),
                "delivery-update": (RUNNER.UPSTREAM_MANIFEST_URL + "\n", 1),
                "release-identity": (RUNNER.UPSTREAM_MANIFEST_URL + "\n", 2),
                "update-contract": (RUNNER.UPSTREAM_MANIFEST_URL + "\n", 2),
                "update-notice": (RUNNER.UPSTREAM_MANIFEST_URL + "\n", 1),
                "update-notifier": (RUNNER.UPSTREAM_MANIFEST_URL + "\n", 1),
            }
            pinned["skill-metadata"] = (RUNNER.UPSTREAM_EXPLAINER_DESCRIPTION, 1)
            for name, (line, count) in pinned.items():
                (workspace / f"test/{name}.test.mjs").write_text(line * count)
            rejected = "  for (const updateManifestUrl of [\n    '{}',\n"
            with (workspace / "test/update-contract.test.mjs").open("a") as handle:
                handle.write(rejected.format(fork_manifest))
            RUNNER.stage_skill(source, workspace)
            self.assertEqual((workspace / "archify/runtime.mjs").read_text(), "local fork")
            self.assertFalse((workspace / "archify/stale.mjs").exists())
            self.assertEqual((workspace / "THIRD_PARTY_NOTICES.md").read_text(), "complete local notices")
            self.assertFalse((workspace / "archify/node_modules").exists())
            self.assertEqual(contract.read_text(), "16.29.0\n" * 4 + "keep every disclosure check")
            self.assertEqual((workspace / "test/release-package-gates.test.mjs").read_text(), "Simple Icons 16.29.0\n" * 2)
            self.assertEqual((workspace / "test/update-contract.test.mjs").read_text(),
                             (fork_manifest + "\n") * 2 + rejected.format(RUNNER.UPSTREAM_MANIFEST_URL))
            self.assertEqual((workspace / "test/skill-metadata.test.mjs").read_text(), RUNNER.FORK_EXPLAINER_DESCRIPTION)
            fork_block = RUNNER.embedded_notices(source)
            self.assertEqual(page.read_text(), f"<script>{fork_block}</script><p>render</p>"
                             f"<iframe srcdoc=\"{RUNNER.attribute_escape(fork_block)}\"></iframe>")
            self.assertEqual(json.loads(receipt.read_text())["artifact"], {
                "sha256": hashlib.sha256(page.read_bytes()).hexdigest(), "bytes": len(page.read_bytes())})
            self.assertEqual(unrelated.read_text(), '<script>"older notices"</script>')

    def test_stage_rejects_changed_upstream_notice_embedding(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            (root / "examples").mkdir()
            (root / "examples/web-app-rendered.html").write_text("no embedded notices")
            with self.assertRaisesRegex(ValueError, "embedded notices changed"):
                RUNNER.rebind_embedded_notices(root, '"old"', '"new"')


if __name__ == "__main__":
    unittest.main()
