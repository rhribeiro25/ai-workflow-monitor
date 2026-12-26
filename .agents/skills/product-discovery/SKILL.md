---
name: product-discovery
description: Create or refine product stories for this repository, including outcomes, scope, business rules, acceptance criteria, traceability, readiness, and measurable success.
---

# Product discovery

For `create story for "docs/specification/<file-name>.md"`:

- Validate the normalized source is an existing Markdown file under `docs/specification/`; reject absolute paths, traversal, and basename changes.
- Derive the output as `docs/stories/<file-name>.md` using the exact same basename. Never overwrite an existing story without explicit approval.
- Separate Product Owner decisions about value, scope, priority, and acceptance from Business Analyst clarification of rules, processes, ambiguity, and edge cases.
- Define problem, persona, desired outcome, hypothesis, scope, exclusions, business rules, dependencies, assumptions, risks, and success measures.
- Write testable Given/When/Then acceptance criteria and an INVEST-aware delivery slicing proposal.
- Include Definition of Ready, Definition of Done, traceability, and unresolved decisions.
- Do not invent unavailable Codex fields or implementation commitments.
- Update `docs/README.md` after creating the authoritative story and retain traceability to the source specification.
- Write the story and all related documentation in English; non-English source material may be translated, but meaning and traceability must be preserved.

For final acceptance, use `$product-acceptance` instead.

