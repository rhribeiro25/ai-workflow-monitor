---
name: contract-first-openapi
description: Define and validate OpenAPI-first HTTP contracts for this project before API implementation, including schemas, constraints, errors, security, examples, compatibility, and conformance tests.
---

# Contract-first OpenAPI

- Activate only when an HTTP API is added or changed; record `NOT_APPLICABLE` otherwise.
- Derive operations and schemas from accepted behavior, not controller implementation.
- Define stable identifiers, validation constraints, pagination, timestamps, versioned errors, security, and representative examples.
- Trace each operation to an actor and criterion. Specify object-level access checks alongside authentication. Pair success with a denied or invalid example using synthetic data, including which fields must never appear in errors.
- For writes define duplicate and retry semantics. For lists specify bounds, stable ordering and cursor behavior across project changes. Distinguish omitted fields from explicit nulls.
- Keep provider payloads and internal persistence models out of the public contract.
- Place authoritative contracts under `docs/contracts/` and validate syntax plus backward compatibility deterministically.
- Give implementation agents the contract and acceptance examples; do not implement controllers in this skill.
- Compare against the last accepted contract for breaking changes to required fields, enums, status codes and security. Request human approval before a breaking change. Return the operation IDs, compatibility result and executable examples. After implementation, verify conformance and report exact differences.

