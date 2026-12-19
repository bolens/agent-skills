# Delivery playbook

[Documentation](docs/README.md)

This collection delivers reviewed hard forks through `main`. There are no
versioned packages, release tags, or release-artifact publication steps.
Provenance remains authoritative in `UPSTREAMS.json`, generated
`PROVENANCE.json`, and each skill's `UPSTREAM.md`.

The [fleet delivery policy](https://github.com/bolens/.github/blob/main/RELEASING.md#push-and-merge)
sets the shared push and merge rules. This guide supplies the repository's
validation, installation boundary, and recovery steps. Existing authorization
carries forward. A readiness-only task does not authorize a push or merge.

## Prepare and validate

Start a feature branch from current `origin/main` in a clean worktree. Verify
that `origin` points to `bolens/agent-skills` and preserve unrelated local work.
Use [CONTRIBUTING.md](CONTRIBUTING.md) for source ownership, provenance generation,
and upstream imports. Keep one coherent purpose per commit and review the
complete staged diff before committing.

From the canonical installed checkout, run:

```sh
make check-fast
make check
```

An isolated checkout does not own the installed symlinks. Run the portable CI
gate there and record that installation verification remains with the canonical
checkout:

```sh
make check-fast test portability
```

Do not repoint installed skills to hide a link-check mismatch. Run any additional
behavioral checks needed by the affected skill, and report skipped tools or
unexecuted paths. Review the publication boundary using [SECURITY.md](SECURITY.md).

## Push and merge

Before submission or an update, follow [Git freshness](skills/git-hygiene/references/freshness.md)
to refresh the intended base and existing feature head, reconcile intervening
changes, and validate the resulting candidate. Push the reviewed feature branch
when authorized:

```sh
git push --set-upstream origin HEAD
```

Open a PR against `main`. Describe the resulting behavior, relevant validation,
and remaining limitations. Review the full diff separately from implementation
and resolve actionable feedback, including review nits. For substantive changes,
use the [independent review workflow](skills/code-review/references/independent-reviews.md)
when reviewers are available and permitted.

All CI runs in Woodpecker; the [README](README.md#woodpecker-validation) maps
each workflow. Branch protection requires `ci/woodpecker/pr/portable`,
`repository`, `archify` and `devenv`, which start on every PR. The `archify`
and `devenv` workflows skip their heavy steps when their selected paths are
untouched, so a green status there can mean "not selected". The `macos`
workflow is not required because it only starts for installation-path PRs; when
it runs, treat its result as blocking. Verify current host protection settings
as well as the committed workflows; YAML alone does not establish which status
names the host requires.
Require applicable Woodpecker checks on the current PR head. New commits or a base refresh
need checks for that updated state. A green run on an older head or a queued
merge is not completion evidence.

Before merge, verify the PR title and final squash message follow
[semantic conventions](skills/git-hygiene/references/semantic-conventions.md).
Preserve any breaking marker and migration footer in the resulting commit.

Squash-merge without bypassing protection. Do not push directly to `main`, rewrite
shared history, or skip failing hooks. Confirm the host reports the PR as merged,
record the resulting main SHA, and verify CI on that revision. Diagnose failures
before retrying; repair source through a corrective PR.

## Deliver and verify

The reviewed main commit is the delivery boundary. Installation or repointing
links is a separate authorized action. Source changes in an already linked
checkout are immediately visible to its clients, even before a merge. Keep that
checkout at a stable path and do not remove it as temporary-worktree cleanup.

After merge, fetch the verified base and fast-forward the clean, task-owned
canonical checkout to that target. Confirm its HEAD and status, preserving and
reporting any dirty, active, or divergent checkout that cannot be synchronized.
Do not mistake refreshed remote-tracking refs for updated local files.

After an authorized installation or synchronization of the canonical checkout:

```sh
python3 scripts/link-installed.py --check
```

Verify the affected skill and its referenced resources resolve. Repository CI
does not prove installation on the maintainer's machine.

Use [Git hygiene's branch cleanup](skills/git-hygiene/references/branch-cleanup.md)
for completed local branches, related remote branches, and temporary worktrees.
Verify the exact work was merged, including squash-merge evidence. Preserve
advanced tips, dependent tasks, dirty or valuable ignored files, installed paths,
and default or protected branches. Recheck ownership before removal and guard
remote deletion against a concurrently changed tip. A host-deleted branch can
still have a local branch or worktree to clean up.

Record the PR, merged SHA, check results, installation evidence when applicable,
and cleanup outcome. Explain retained work without treating a successful merge
as proof that every delivery step finished.

## Recover

Before merge, fix the feature branch and repeat the affected checks. After merge,
correct or revert the faulty content through another PR. Preserve upstream
provenance and local customizations. Do not rewrite published history.

For an authorized installation rollback, restore a previously verified checkout
or link target and recheck the links and affected skill resources. Preserve any
independent installed copy and unrelated working changes. A repository rollback
does not undo external actions an agent already performed. Assess and recover
those through the affected system's own workflow.

## Source lint

The native `repository` lane checks Python and JavaScript
files selected by [`.github/source-lint.json`](.github/source-lint.json), then
runs actionlint and the zizmor security audit. It calls `bash scripts/ci/check-policy.sh` for the same policy, using the exact
SourceLint ref below and pinned actionlint/zizmor versions.
`make check` does not run these shared tools. See the
[CI index](docs/woodpecker-transition.md#ci-organization) for prerequisites and
the retained platform, browser and publication boundaries.
Use the [shared local reproduction instructions](https://github.com/bolens/.github/blob/96705dc8d8147b92eee283dec1f43e91bd30c4e9/docs/source-lint.md)
with the same tooling revision pinned in
[the native helper](scripts/ci/check-policy.sh). Review exclusions when adding
source files; generated and imported files retain their native validation.
Require the applicable source and workflow-security checks to pass on the current
PR head before merging.

## Archify test coverage

With Node 26 active, `make test-archify` fetches the exact `UPSTREAMS.json` audited revision into a
temporary workspace, replaces its entire Archify directory with this local
fork, installs upstream's pinned pnpm privately, and installs the workspace
dependencies. Only the fork's Simple Icons entry may change the temporary
lockfile. Only upstream's Node 22 release toolchain certifies canonical
ZIP bytes, so the harness builds the workspace archive with upstream's
runtime-neutral test writer, as upstream's own tests do on other Node versions. It runs the generated-file and golden checks, the fork's policy tests
from `scripts/archify-fork-tests/`, the Code Analysis module suite at a bounded
concurrency of four, and the complete repository Node suite. Upstream keeps its
tests outside the packaged skill, so the parent directory supplies them along
with website and release fixtures. Tests run with Git's global and system
configuration disabled.

The adapter keeps upstream assertions intact. Several upstream tests and
contracts hardcode the Simple Icons version and the archify.si update manifest;
the adapter substitutes the fork's pins, with an exact count per file. Upstream
update-check and page-notice tests run with the fork's opt-in variables set,
while the fork tests verify the defaults without them. Checked-in upstream
pages embed the software notices, so the adapter rebinds that exact block to
the fork's notices and updates every recorded digest of those pages. Any other
rendering drift still fails. The packaged notice is mirrored into the temporary
repository root, the temporary index includes the fork files, and the ZIP
fixture is rebuilt for the fork. The run does not verify the upstream release
ZIP or publish an archive. Installed skills and links are untouched. Network
access is required.

Woodpecker runs the complete Node harness and, as a separate step, the
serialized WebM/site integration (`ARCHIFY_TEST_ARGS=--browser`, with FFmpeg),
both with distribution Chromium. PRs run them when Archify, its runner,
provenance, the Makefile or the workflow change; main pushes, manual runs and
the weekly cron always run the full fork. Reproduce with `make test-archify`,
`ARCHIFY_TEST_ARGS=--shard=1/2` (then 2/2), or `ARCHIFY_TEST_ARGS=--browser`.
Set `ARCHIFY_CHROME` to a headless Chrome executable for browser coverage.

At Archify 3.3.5, a local Linux run with Chromium (2026-12-17) ran three
suites: the fork policy suite (5 of 5 passed), the Code Analysis suite (979 of
1,005 passed, 26 skipped), and the repository suite (5,614 of 5,638 passed, 24
skipped). The skips are Windows-, case-, and normalization-only filesystem
cases, jscpd and libclang integrations that are not installed, an external MCO
fixture, a non-canonical toolchain case, an FFmpeg decode check, and the
serialized site cases covered by `--browser`. The same day, `--browser` passed the WebM smoke (6 of 6),
site integration (7 of 7), and browser suites (577 of 579, 2 skipped). Code
Analysis's Java, Go, and Rust
extractor tests expect those toolchains; record their result in the native
container before relying on it. Record actual native workflow results,
Chromium version, and skip reasons when the harness changes.

## Managed integration validation

`bash scripts/ci/check-spec-kit.sh` verifies the current Spec Kit manifests and
managed files without updating them. The existing native repository-policy
command, `bash scripts/ci/check-policy.sh`, includes this check in its existing
container and status context. It downloads only the public validator at
`bolens/.github@c161a6757130ea687def9eb1e81c6a4190488f07`, verifies its
SHA-256, limits the download to 64 KiB and 60 seconds, and bounds validation to
four minutes. Local reproduction needs Bash and Python 3 on Linux/macOS with
HTTPS access. It uses temporary files and requires no secrets or installed skill links.

Source/workflow policy runs in Woodpecker. The hosted Spec Kit workflow stays
only for manual read-only validation and its scheduled/manual updater, which
opens PRs and needs GitHub write access. Automatic PR/push validation is the
native repository-policy gate.

The repository maintainer reviews the validator pin during monthly dependency
maintenance and whenever a shared-validator security fix is published. Review
the immutable commit and SHA-256 together and require actual native validation
on the updated source. Existing dependency automation does not monitor this
embedded supplier pin. Preserve the current check names and publication/platform
boundaries.
