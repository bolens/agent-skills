#!/usr/bin/env python3
"""Test the local Archify fork using its exact audited upstream test workspace."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[1]
FORK_TESTS = ROOT / "scripts/archify-fork-tests"
# Upstream's suite exercises the update check and in-page notice. This fork
# disables both by default, so the upstream assertions run with them opted in
# and the fork's own tests check the defaults without these variables.
UPSTREAM_TEST_ENV = {
    "ARCHIFY_DELIVERY_UPDATE_CHECK": "1",
    "ARCHIFY_DELIVERY_UPDATE_NOTICE_PAGE": "1",
}


def shard(value: str) -> str:
    """Accept a one-based, nonempty Node test partition."""
    if not re.fullmatch(r"[1-9][0-9]?/[1-9][0-9]?", value):
        raise argparse.ArgumentTypeError("shard must be INDEX/COUNT")
    index, count = map(int, value.split("/"))
    if index > count:
        raise argparse.ArgumentTypeError("shard index exceeds count")
    return value


def stage_skill(source: Path, workspace: Path) -> None:
    """Replace upstream runtime files; retain only its external test fixtures."""
    destination = workspace / "archify"
    upstream = json.loads((destination / "package.json").read_text())
    local = json.loads((source / "package.json").read_text())
    old_version = upstream["devDependencies"]["simple-icons"]
    new_version = local["devDependencies"]["simple-icons"]
    if not all(re.fullmatch(r"[0-9]+\.[0-9]+\.[0-9]+", value) for value in (old_version, new_version)):
        raise ValueError("Simple Icons notice checks require exact dependency versions")
    # The upstream harness hardcodes its dependency version in four disclosure
    # checks. Require the fork's pinned version while retaining every check.
    contract = workspace / "scripts/third-party-notices-contract.mjs"
    content = contract.read_text()
    if old_version != new_version:
        if content.count(old_version) != 4:
            raise ValueError("Upstream notice contract changed; review the adapter")
        contract.write_text(content.replace(old_version, new_version))
    # Notice mutation tests edit the pinned version string; keep them mutating.
    replace_exact(workspace, {
        "test/clean-skill-staging.test.mjs": 2,
        "test/release-package-gates.test.mjs": 2,
    }, f"Simple Icons {old_version}", f"Simple Icons {new_version}")
    # Update tests use upstream's manifest URL; the fork pins its own.
    fork_manifest = json.loads((source / "skill-release.json").read_text())["updateManifestUrl"]
    replace_exact(workspace, {
        "test/delivery-update.test.mjs": 1,
        "test/release-identity.test.mjs": 2,
        "test/update-contract.test.mjs": 2,
        "test/update-notice.test.mjs": 1,
        "test/update-notifier.test.mjs": 1,
    }, UPSTREAM_MANIFEST_URL, fork_manifest)
    # Upstream rejects the fork's pinned URL; the fork rejects upstream's instead.
    rejected = "  for (const updateManifestUrl of [\n    '{}',\n"
    replace_exact(workspace, {"test/update-contract.test.mjs": 1},
                  rejected.format(fork_manifest), rejected.format(UPSTREAM_MANIFEST_URL))
    # The fork keeps a narrow description that does not route explainer offers;
    # assert that policy instead. The SKILL.md explainer assertions still run.
    replace_exact(workspace, {"test/skill-metadata.test.mjs": 1}, UPSTREAM_EXPLAINER_DESCRIPTION, FORK_EXPLAINER_DESCRIPTION)
    # Upstream packaging requires the root and packaged notices to byte-match.
    # Mirror the fork notice into the disposable harness, never into the fork.
    shutil.copyfile(source / "THIRD_PARTY_NOTICES.md", workspace / "THIRD_PARTY_NOTICES.md")
    upstream_notices = embedded_notices(destination)
    shutil.rmtree(destination)
    shutil.copytree(source, destination, ignore=shutil.ignore_patterns("node_modules", "__pycache__", ".git"))
    rebind_embedded_notices(workspace, upstream_notices, embedded_notices(destination))


NOTICE_FILES = ("NOTICE", "LICENSE", "LICENSE-MIT", "THIRD_PARTY_NOTICES.md")
UPSTREAM_MANIFEST_URL = "https://archify.si/skill-updates/archify/stable.json"
UPSTREAM_EXPLAINER_DESCRIPTION = """  assert.match(description, /by default, briefly offer/i);
  assert.match(description, /generate only on request/i);
  for (const mode of ['on-demand', 'proactive']) {
    assert.ok(description.includes('[archify explainer: ' + mode + ']'));
  }
"""
FORK_EXPLAINER_DESCRIPTION = """  assert.doesNotMatch(description, /explainer|offer/i);
"""


def replace_exact(workspace: Path, expected: dict[str, int], old: str, new: str) -> None:
    """Substitute a fork pin where upstream tests hardcode it, failing on drift."""
    if old == new:
        return
    for relative, count in expected.items():
        path = workspace / relative
        content = path.read_text()
        if content.count(old) != count:
            raise ValueError(f"{relative} changed its pinned {old!r}; review the adapter")
        path.write_text(content.replace(old, new))


# Browser suites poll for page readiness with fixed deadlines of 2-15 seconds.
# A busy CI runner throttles headless animation frames past them. Raise only
# those deadlines; every condition and assertion stays as upstream wrote it.
# Elapsed-interval waits that measure motion (150 ms, 500 ms) are untouched.
BROWSER_WAIT_DEADLINE = "60000"
BROWSER_WAITS = (
    ("performance.now()-start>12000", "performance.now()-start>", {
        "test/focus-browser.test.mjs": 1, "test/semantic-lens-browser.test.mjs": 1,
        "test/intent-trace-browser.test.mjs": 1, "test/route-probe-browser.test.mjs": 1}),
    ("performance.now() - start > 12000", "performance.now() - start > ", {
        "test/motion-governor-browser.test.mjs": 1}),
    ("performance.now()-start>15000", "performance.now()-start>", {
        "test/sequence-note-export-browser.test.mjs": 1}),
    ("performance.now()-started>10000", "performance.now()-started>", {
        "test/reading-address-browser.test.mjs": 1}),
    ("performance.now() - start > 10000", "performance.now() - start > ", {
        "test/bottom-node-index-browser.test.mjs": 1, "test/node-index-route-browser.test.mjs": 1}),
    ("performance.now()-start > 10000", "performance.now()-start > ", {
        "test/finder-browser.test.mjs": 1}),
    ("performance.now()-start>5000", "performance.now()-start>", {
        "test/export-selection-browser.test.mjs": 2}),
    ("performance.now()-start>2000", "performance.now()-start>", {
        "test/explainer-embeds-browser.test.mjs": 2}),
    ("Date.now() - start > 10000", "Date.now() - start > ", {
        "test/code-analysis-browser.test.mjs": 1}),
    ("createViewerClick({ send, run, timeout: 10000 })", None, {
        "test/bottom-node-index-browser.test.mjs": 1, "test/finder-browser.test.mjs": 1,
        "test/node-index-route-browser.test.mjs": 1}),
    ("createViewerClick({ send, run, timeout: 5000 })", None, {
        "test/export-selection-browser.test.mjs": 1}),
    ("createViewerClick({ send, run, timeout: 12000 })", None, {
        "test/route-probe-browser.test.mjs": 1}),
)


# Every other upstream finalize test sets upstream's update-check kill switch.
# This one does not, so under the harness's upstream defaults it raced a live
# manifest request and the shared update cache against concurrent tests.
ROUTE_FINALIZE = ("test/architecture-route-regressions.test.mjs",
                  "output, '--json'],\n    { encoding: 'utf8' });",
                  "output, '--json'],\n    { encoding: 'utf8', env: { ...process.env,"
                  " ARCHIFY_UPDATE_CHECK_DISABLED: '1' } });")
# The hosted Viewer is an out-of-process iframe, so Tab moves focus into it
# asynchronously. Upstream reads focus once, one task after the key; a loaded
# runner can read it before the handoff. Poll for it instead, same assertion.
HOSTED_TAB = ("test/explainer-embeds-browser.test.mjs",
              "pageValue(browser,`document.activeElement.matches('#diagram-dialog iframe')`)",
              "pageValue(browser,`new Promise(resolve=>{const start=performance.now();"
              "(function check(){if(document.activeElement.matches('#diagram-dialog iframe'))"
              "return resolve(true);if(performance.now()-start>" + BROWSER_WAIT_DEADLINE + ")"
              "return resolve(false);setTimeout(check,50);})();})`)")
# Self-bootstrap extracts the whole package twice at about 2 GB each. Run the
# two independent captures one after another, alone, with a 300-second limit,
# so a shared 6 GiB runner is not OOM-killed. The comparison is unchanged.
SELF_EXTRACT_TEST = "test/extract-self.test.mjs"
SELF_EXTRACT = (
    ("{ cwd: MODULE_ROOT, timeout: 60000 }", "{ cwd: MODULE_ROOT, timeout: 300000 }"),
    ("const [first, second] = await Promise.all([capture(OUT_A), capture(OUT_B)]);",
     "const first = await capture(OUT_A);\n  const second = await capture(OUT_B);"),
)


def relax_browser_waits(workspace: Path) -> None:
    """Give browser readiness polls a CI-safe deadline, failing on drift."""
    for old, prefix, expected in BROWSER_WAITS:
        new = (prefix + BROWSER_WAIT_DEADLINE if prefix is not None
               else f"createViewerClick({{ send, run, timeout: {BROWSER_WAIT_DEADLINE} }})")
        replace_exact(workspace, expected, old, new)


def embedded_notices(skill: Path) -> str:
    """Mirror renderers/shared/software-notices.mjs: the notice JSON in every page."""
    text = "\n\n".join(f"{name}\n{(skill / name).read_text().rstrip()}" for name in NOTICE_FILES)
    return json.dumps(text, ensure_ascii=False).replace("<", "\\u003c")


def attribute_escape(value: str) -> str:
    """Match the renderer's escaping of a document embedded in an attribute."""
    for raw, escaped in (("&", "&amp;"), ("<", "&lt;"), (">", "&gt;"), ('"', "&quot;"), ("'", "&#39;")):
        value = value.replace(raw, escaped)
    return value


def rebind_embedded_notices(workspace: Path, old: str, new: str) -> None:
    """Committed upstream pages embed upstream notices; expect the fork's instead.

    Only the exact current upstream notice block is replaced, so any other
    rendering drift still fails the golden and gallery comparisons.
    """
    if old == new:
        return
    sentinel = workspace / "examples/web-app-rendered.html"
    if old not in sentinel.read_text():
        raise ValueError("Upstream embedded notices changed; review the adapter")
    digests = {}
    sizes = {}
    for path in sorted(workspace.glob("**/*.html")):
        if "archify" in path.relative_to(workspace).parts[:1] or "node_modules" in path.parts:
            continue
        content = path.read_text()
        if old not in content:
            continue
        before = hashlib.sha256(content.encode()).hexdigest()
        before_bytes = len(content.encode())
        # Comparison pages also embed whole Viewer documents in srcdoc attributes.
        content = content.replace(old, new).replace(attribute_escape(old), attribute_escape(new))
        path.write_text(content)
        digests[before] = hashlib.sha256(content.encode()).hexdigest()
        sizes[before] = (before_bytes, len(content.encode()))
        # A delivery receipt beside the page binds its bytes; rebind it too.
        receipt = path.with_suffix(".receipt.json")
        if receipt.exists():
            data = json.loads(receipt.read_text())
            artifact = data.get("artifact", {})
            if artifact.get("sha256") == before:
                artifact["sha256"] = hashlib.sha256(content.encode()).hexdigest()
                artifact["bytes"] = len(content.encode())
                receipt.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n")
    # Gallery and showcase manifests record page digests; follow the rebinding.
    for path in sorted(workspace.glob("**/*")):
        parts = path.relative_to(workspace).parts
        if parts[0] in ("archify", ".git") or "node_modules" in parts or not path.is_file():
            continue
        if path.suffix not in (".json", ".md", ".mjs", ".html", ".txt"):
            continue
        content = path.read_text()
        updated = content
        for before, after in digests.items():
            # Manifests record each page's size beside its digest; when the
            # fork's notices change the page length, follow that byte count too.
            old_bytes, new_bytes = sizes[before]
            updated = re.sub(rf'("artifactBytes":\s*){old_bytes}(,\s*"artifactSha256":\s*"){before}"',
                             rf'\g<1>{new_bytes}\g<2>{before}"', updated)
            updated = updated.replace(before, after)
            # Gallery receipts display a 12-character prefix after the full title.
            updated = updated.replace(f'{after}">{before[:12]}<', f'{after}">{after[:12]}<')
        if updated != content:
            path.write_text(updated)


def run(command: list[str], cwd: Path, env: dict[str, str] | None = None) -> None:
    subprocess.run(command, cwd=cwd, check=True, env=env)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--shard", type=shard, default="1/1")
    parser.add_argument("--browser", action="store_true", help="run serialized WebM, site, and browser suites")
    args = parser.parse_args()
    node_major = subprocess.check_output(["node", "-p", "process.versions.node.split('.')[0]"], text=True).strip()
    if node_major != "26":
        parser.error("the Archify test harness requires Node 26")
    upstream = json.loads((ROOT / "UPSTREAMS.json").read_text())["skills"]["archify"]
    if upstream["url"] != "https://github.com/tt-a1i/archify" or upstream["path"] != "archify":
        raise ValueError("Review the test adapter when changing Archify's source")
    if not re.fullmatch(r"[0-9a-f]{40}", upstream["audited_ref"]):
        raise ValueError("The test harness requires an immutable audited revision")
    with tempfile.TemporaryDirectory(prefix="archify-ci-") as temporary:
        workspace = Path(temporary) / "repo"
        workspace.mkdir()
        run(["git", "init", "--quiet"], workspace)
        run(["git", "fetch", "--depth=1", upstream["url"], upstream["audited_ref"]], workspace)
        run(["git", "checkout", "--quiet", "--detach", "FETCH_HEAD"], workspace)
        stage_skill(ROOT / "skills/archify", workspace)
        # Upstream tests live outside the skill. Add the fork's own policy tests.
        fork_tests = []
        for test in sorted(FORK_TESTS.glob("*.test.mjs")):
            shutil.copyfile(test, workspace / "test" / f"fork-{test.name}")
            fork_tests.append(f"test/fork-{test.name}")
        # Node 26 can pass a module through the probe loader twice and prints
        # spec output by default. Keep upstream's Chrome-probe assertions, but
        # make the source rewrite idempotent and ask the nested runner for TAP.
        replace_exact(workspace, {"test/browser-gate.test.mjs": 1},
                      "  if (!url.endsWith('/archify/bin/visual-check-browser.mjs')) return result;",
                      "  if (!url.endsWith('/archify/bin/visual-check-browser.mjs')"
                      " || String(result.source).includes('function uninstrumentedFindChrome(')) return result;")
        replace_exact(workspace, {"test/browser-gate.test.mjs": 1},
                      "'--experimental-loader', loader, '--test', '--test-concurrency=2',",
                      "'--experimental-loader', loader, '--test', '--test-reporter=tap', '--test-concurrency=2',")
        relax_browser_waits(workspace)
        for relative, old, new in (ROUTE_FINALIZE, HOSTED_TAB):
            replace_exact(workspace, {relative: 1}, old, new)
        # Packaging tests use the Git index to select files. Include this fork's
        # additions and removals in the disposable index, without publishing it.
        run(["git", "add", "-A", "--", "archify", "test", "scripts", "THIRD_PARTY_NOTICES.md"], workspace)
        # Install the pinned pnpm CLI privately, as upstream CI does. The fork's
        # Simple Icons pin differs from the upstream lockfile, so pnpm updates
        # that entry inside the disposable workspace only.
        package_manager = json.loads((workspace / "package.json").read_text())["packageManager"]
        pnpm_home = Path(temporary) / "pnpm"
        run(["npm", "install", "--prefix", str(pnpm_home), "--no-save", "--no-package-lock",
             "--no-audit", "--no-fund", package_manager], workspace)
        env = {**os.environ, "PATH": f"{pnpm_home / 'node_modules/.bin'}{os.pathsep}{os.environ['PATH']}"}
        # Upstream git fixtures assume Git defaults, not the caller's settings.
        env.update({"GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_NOSYSTEM": "1"})
        for name in UPSTREAM_TEST_ENV:
            env.pop(name, None)
        upstream_env = {**env, **UPSTREAM_TEST_ENV}
        run(["pnpm", "install", "--no-frozen-lockfile", "--ignore-scripts"], workspace, env)
        # Upstream's update checks share the caller's cache unless told otherwise.
        cache = {"ARCHIFY_UPDATE_CACHE_DIRECTORY": str(Path(temporary) / "update-cache")}
        env.update(cache)
        upstream_env.update(cache)
        if args.browser:
            run(["pnpm", "run", "test:webm"], workspace, upstream_env)
            run(["pnpm", "run", "test:browser"], workspace, upstream_env)
            return 0
        # Only upstream's Node 22 release toolchain may run build-zip.sh. Build
        # the fork's archive with upstream's runtime-neutral test writer, which
        # its own package tests use on every other Node version.
        run(["node", "--input-type=module", "-e",
             "import { buildTestArchive } from './scripts/package-archive.mjs';"
             " buildTestArchive(process.cwd(), 'archify.zip');"], workspace, env)
        if args.shard.startswith("1/"):
            for target in ("check:viewer", "check:brand-marks", "check:validators", "check:release-identity"):
                run(["pnpm", "--dir", "archify", "run", target], workspace, env)
            run(["node", "test/golden.mjs"], workspace, env)
            if fork_tests:
                run(["node", "--test", *fork_tests], workspace, env)
            # Upstream's module script runs every file at full CPU parallelism,
            # which exhausts a shared runner's memory; run two files at a time.
            analysis = workspace / "archify/modules/code-analysis"
            run(["pnpm", "run", "pretest"], analysis, env)
            analysis_tests = sorted(path.relative_to(analysis).as_posix() for path in (analysis / "test").glob("*.test.mjs"))
            analysis_tests.remove(SELF_EXTRACT_TEST)
            run(["node", "--test", "--test-concurrency=2", *analysis_tests], analysis, env)
            # The Skill's own files are in the packaging index; restore this
            # test after its run so later suites see the staged bytes.
            original = (analysis / SELF_EXTRACT_TEST).read_text()
            for old, new in SELF_EXTRACT:
                replace_exact(analysis, {SELF_EXTRACT_TEST: 1}, old, new)
            try:
                run(["node", "--test", SELF_EXTRACT_TEST], analysis, env)
            finally:
                (analysis / SELF_EXTRACT_TEST).write_text(original)
        run(["node", "scripts/run-tests.mjs", "--shard=" + args.shard], workspace, upstream_env)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
