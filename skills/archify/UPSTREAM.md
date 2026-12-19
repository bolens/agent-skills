# Upstream

This skill is maintained here as a **hard fork**.

Original project: [https://github.com/tt-a1i/archify](https://github.com/tt-a1i/archify)

Tracked branch: `main`

Original path: `archify`

Last audited reference: `50e924bcff4a9c89feb831b3ba94539e9cd84f72`

Upstream license: [Apache-2.0 AND MIT](LICENSE)

License source: [archify/LICENSE](https://github.com/tt-a1i/archify/blob/50e924bcff4a9c89feb831b3ba94539e9cd84f72/archify/LICENSE)

Preserve during imports: `licenses`

Local changes to retain:
- Keep the fast-uri security override at 3.1.9 or a later audited release.
- Preserve the original error as cause when preview directory watching fails, and attach causes to the CLI, delivery, story, locale and analysis rethrows that the shared source lint flags; keep the other lint fixes (dropped dead initializers, the earlier of duplicate zh-CN keys, split regex classes, explicit BOM escapes) behavior-preserving and marked in each changed file.
- Clear the CodeQL findings from the 3.3.5 import: match tag attributes atomically so runs of ="" cannot backtrack exponentially, strip nested <style> wrappers to a fixed point, and reject vbscript: base URLs.
- Retain upstream LICENSE, NOTICE, and LICENSE-MIT, bundled dependency licenses, third-party attribution additions, modification notices in changed files, and artifact/brand licensing guidance.
- Keep upstream test assertions intact in the test adapter: substitute the fork's Simple Icons and update-manifest pins with exact counts so notice mutation tests still mutate, rebind embedded notices and their recorded digests, and isolate Git configuration. Run the harness on Node 26: build the workspace archive with upstream's runtime-neutral test writer instead of the Node 22 release toolchain, give upstream update checks a private cache, rebind gallery manifest byte counts beside rebound page digests, raise browser readiness deadlines to 60 seconds and run Code Analysis tests two at a time and its self-extraction test alone with sequential captures and a 300-second child limit, disable update checks for the one route-regression finalize call that lacks upstream's opt-out, poll the hosted Viewer's asynchronous Tab focus handoff instead of reading it once, and make the browser-gate probe loader idempotent with TAP output for Node 26.
- Keep the concise task description with architecture, workflow, sequence, data-flow, lifecycle, ERD, class, tree, timeline, waterfall, repository-evidence, Mermaid, and WebM video export routing and the dashboard exclusion; do not adopt proactive explainer routing.
- Keep the pinned GitHub Pages update manifest in skill-release.json and scripts/update-contract.mjs instead of archify.si.
- Run update checks only for explicit discovery or maintenance: deliveries skip the check unless ARCHIFY_DELIVERY_UPDATE_CHECK=1, add no page notice unless ARCHIFY_DELIVERY_UPDATE_NOTICE_PAGE=1, and route imports through hard-fork review. Run upstream notice assertions with both opt-ins and keep the fork default tests.
- Never write an explainer mode line to global agent rules files without explicit user confirmation of the file and line; run pr attach as a dry run before publishing and disclose Code Analysis network use.

Updates are audited and merged manually. This fork does not track or represent upstream releases.

See [`../../PROVENANCE.json`](../../PROVENANCE.json) for the machine-readable record.
