---
name: contract-first-openapi
description: Define and validate OpenAPI-first HTTP contracts for this project before API implementation, including schemas, constraints, errors, security, examples, compatibility, and conformance tests.
---

# Contract-first OpenAPI

- Activate only when an HTTP API is added or changed; record `NOT_APPLICABLE` otherwise.
- Derive operations and schemas from accepted behavior, not controller implementation.
- Define stable identifiers, validation constraints, pagination, timestamps, versioned errors, security, and representative examples.
- Keep provider payloads and internal persistence models out of the public contract.
- Place authoritative contracts under `docs/contracts/` and validate syntax plus backward compatibility deterministically.
- Give implementation agents the contract and acceptance examples; do not implement controllers in this skill.
- After implementation, verify conformance and report exact differences.

