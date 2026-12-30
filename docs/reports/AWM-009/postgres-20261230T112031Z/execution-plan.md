# AWM-009 — PostgreSQL integration test

Execution `postgres-20261230T112031Z` began 2026-12-30 at 11:20:31 UTC for `implement AWM-009`. Intake baseline `363a86b`. [Card](../../../kanban/tasks/AWM-009.md) · [Refinement](../../../kanban/product-discovery-input-tasks.md#awm-009--add-postgresql-integration-test-source-set).

POLICY-009 permits the accepted AWM-008 context test, the Spring-managed PostgreSQL Testcontainers module in integration tests only and the user's existing Docker group for disposable test resources. The orchestration router selected `workflow_manager` with `hybrid-workflow-orchestration` for `intake009run`. Sensitive intake covers container permissions and dependency approval. Requested `gpt-6.3-astra:high`, observed UNAVAILABLE.

1. Use a clean coordination checkout sharing the existing Git lock and worktree inventory. Preserve the local IDE and Gradle edits. Allocate only `task/AWM-009` at `../ai-workflow-monitor-awm-009` through the repository script. Apply only the AWM-008 test prerequisite and verify the baseline.
2. Keep a single writer for Gradle test configuration and integration test sources. Demonstrate the absent task, fail a real database assertion and validate the corrected behavior. No domain rule, API or migration changes. Use isolated build directories, disposable PostgreSQL, dynamically mapped ports and bounded waits. No local database credentials or global configuration changes.
3. Check JUnit XML, separate unit and integration test selection, packaging and container cleanup. Run all mandatory gates and a separate combined check where possible. Missing Docker blocks validation. Keep reviews and Product Owner acceptance pending if mandatory gates fail. Preserve evidence and release a clean checkout at run end.
