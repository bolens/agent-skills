# Skill context, model guidance and upstream review

Reviewed on 2026-12-17 against `origin/main`. Follows the
[2026-11-17 review](2026-11-17-model-and-upstream-review.md).

## Context cost

Claude Code lists every skill name and spends about 1% of the context window on
descriptions. Past that budget it drops descriptions, least-invoked first, and
caps each at 1,536 characters
([skills docs](https://code.claude.com/docs/en/skills)). This collection's 60
model-invocable descriptions came to 15,531 characters, so on top of plugin
skills the listing was already being shortened.

27 local descriptions over about 230 characters were rewritten to lead with the
task and keep one routing exclusion. The total is now 10,367 characters (33%
less). Forks with pending upstream work (Omarchy, Archify, Caveman, the web
quality set) keep their descriptions until their imports.

SKILL.md bodies stay well under the 500-line guidance; the largest is
`omarchy` at 300 lines. Bodies load only on invocation, and after compaction
only their first 5,000 tokens are re-attached, so the leading sections should
hold the critical rules.

## Model guidance

The [Opus 5.5 prompting guidance](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-opus-5-5)
and [skill best practices](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices)
favor naming specific failure modes over blanket emphasis, using MUST only
where a rule was observed to be missed, and putting rules that must always hold
in hooks. Only 10 emphatic markers remain across all entrypoints, six of them in
the upstream `omarchy` fork. No reasoning-instruction boilerplate was found.

## Upstreams

| Fork | Upstream change | Decision |
| --- | --- | --- |
| Omarchy (`55b6d95`) | New apps, shell and system guides; Lua Hyprland config; systemd user session replaces uwsm; backup/undo and verification protocol; contributing and plugin guidance moved into separate `omarchy-*` skills | Import next, in its own change. Drop local `contributing.md` and `plugins.md` in favor of the skills Omarchy now installs. |
| diagnose-crash | Upstream renamed it `omarchy-diagnose-crash`, which Omarchy links into every agent home alongside this fork | Keep the distro-generic fork; its description now defers Omarchy crash notifications to `omarchy-diagnose-crash`. |
| Archify (`694919b`, v3.3.5) | Story and code-analysis modes, new diagram families, update manifest moved to archify.si, update notices injected into pages, optional write to global agent rules files | Dedicated upgrade targeting 3.3.5. Keep the pinned update manifest, gate notices to maintenance, and drop or confirm the rules-file write. |
| Caveman (`c5fea1e`) | Only caveman-compress changed: a `codex exec` provider and number/version preservation checks in `validate.py` | Keep deferring the import. The number-preservation check is worth an independent rewrite. |
| blast-radius, frontend-design | No change in the tracked subtree | Audited ref bumped. |
| find-skills | Narrower description upstream | Local description already narrower; audited ref bumped. |

## tstack catch-up

[tstack `2b470e9`](https://github.com/t3dotgg/tstack/commit/2b470e9) adds
`catch-up`, triggered by "catch up" or "catch me up". The phrase alone lets it
close PRs and issues, comment on a teammate's PR and force-push, and it calls
T3 Code-only tools. Not adopted. Its re-entry checks (teammate supersession,
default to continuing, read-only verdict without close authority, a four-part
status) are now original wording in
[git-hygiene freshness](../../skills/git-hygiene/references/freshness.md).
tstack's other changes since `11e37a7` are condensation, attribution and
automatic draft conversion, none adopted.

## Outside this repository

- The Cloudflare plugin is listed twice in Claude Code (a local marketplace
  install and a claude.ai-synced copy), about 26 duplicate skill entries.
  Disabling one copy frees more listing budget than this whole trim.

## Verification

`make check-fast test portability`: 215 tests passed, one skipped. No live
model routing comparison was run; `evaluate-agent-workflows` can measure it.
