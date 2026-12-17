# Omarchy routing cases

Omarchy links its own `omarchy-*` skills next to this collection. These
[cases](omarchy-routing-cases.json) separate this repository's `diagnose-crash`,
`quickshell-development`, and `audit-omarchy-plugin` from Omarchy's
`omarchy-diagnose-crash` and `omarchy-make-plugin`.

Each case names the skill it should route to and nearby skills it should avoid.
Run them with the [workflow](../../skills/evaluate-agent-workflows/SKILL.md)
against a catalog containing both sets of skills. Score a route only from a
successful read of the expected entrypoint, and count any read of an avoided
skill as a miss.

Status: the cases were defined on 2026-12-17 with the descriptions they test.
No model run has been recorded yet.
