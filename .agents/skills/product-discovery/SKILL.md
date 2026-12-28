---
name: product-discovery
description: Turn a repository specification into a Product Owner story for create story requests. Establish scope and measurable outcomes before technical refinement.
---

# Product discovery

For `create story for "docs/specification/<file-name>.md"`:

- Validate the normalized source is an existing Markdown file under `docs/specification/`; reject absolute paths, traversal, and basename changes.
- Derive the output as `docs/stories/<file-name>.md` using the exact same basename. Never overwrite an existing story without explicit approval.
- Separate Product Owner decisions about value, scope, priority, and acceptance from Business Analyst clarification of rules, processes, ambiguity, and edge cases.
- Define problem, persona, desired outcome, hypothesis, scope, exclusions, business rules, dependencies, assumptions, risks, and success measures.
- Write testable Given/When/Then acceptance criteria and an INVEST-aware delivery slicing proposal.
- Start with a concrete decision the user needs to make. Show the smallest valuable slice, an expected outcome and a failure visible to that user. Trace each criterion to its source and state which sensitive information must stay hidden.
- For a rate or latency goal identify the measured population, denominator or percentile, observation window and evidence source. Label missing targets as open decisions. Avoid turning a suggested technology into a business requirement.
- Include Definition of Ready, Definition of Done, traceability, and unresolved decisions.
- Do not invent unavailable Codex fields or implementation commitments.
- Update `docs/README.md` after creating the authoritative story and retain traceability to the source specification.
- Write the story and all related documentation in English; non-English source material may be translated, but meaning and traceability must be preserved.

For final acceptance, use `$product-acceptance` instead.

