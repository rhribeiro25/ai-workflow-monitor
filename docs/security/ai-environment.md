# Secure AI Development Environment

| Field | Value |
|---|---|
| Status | Active baseline |
| Scope | Codex skills, plugins, agent guidance, hooks, MCP, and configuration |
| Repository | AI Workflow Monitor |
| Last reviewed | 2026-12-25 |

## 1. Recommended sources

### Primary source — OpenAI Plugin Directory

Use the universal OpenAI Plugin Directory through `/plugins` in Codex CLI or the Plugins tab in supported ChatGPT/Codex surfaces. Prefer entries in the **OpenAI** publisher category.

Why this is the preferred installation surface:

- it is the current supported distribution mechanism for reusable skills, plugins, MCP connections, and Codex hooks;
- installed capabilities and requested connections are visible through the product;
- plugins can be disabled or removed through the same controlled surface;
- OpenAI-curated entries provide stronger provenance than an arbitrary repository.

References:

- [Plugins in ChatGPT and Codex](https://learn.chatgpt.com/docs/plugins)
- [Skills and Plugins](https://learn.chatgpt.com/docs/skills-and-plugins)

### Primary code reference — OpenAI Plugins repository

Use [github.com/openai/plugins](https://github.com/openai/plugins) to inspect official examples, manifests, skills, hooks, agents, commands, and marketplace definitions before adopting a pattern.

The older [github.com/openai/skills](https://github.com/openai/skills) catalog is deprecated and must not be used as the default source for new installations. Existing local skills from that catalog remain subject to normal review and update policy.

### Configuration references

- [Codex configuration](https://learn.chatgpt.com/docs/config-file/config-basic)
- [Custom instructions with AGENTS.md](https://learn.chatgpt.com/docs/agent-configuration/agents-md)
- [Build skills](https://learn.chatgpt.com/docs/build-skills)
- [Codex hooks](https://learn.chatgpt.com/docs/hooks)
- [Agent Skills open standard](https://agentskills.io/)
- [AGENTS.md open format](https://agents.md/)

The open-format sites define interoperable formats; they are references, not trusted download stores.

## 2. Source trust levels

| Level | Source | Default decision |
|---|---|---|
| 1 | OpenAI system capability bundled with the installed Codex release | Allow after confirming the installed Codex version and release provenance. |
| 2 | OpenAI publisher entry in the universal Plugin Directory | Review permissions and connections, then allow for a defined use case. |
| 3 | `openai/plugins` artifact pinned to a reviewed commit | Review all executable/configuration surfaces, then allow. |
| 4 | Organization-owned private repository with protected reviews and signed releases | Allow only under the organization’s release and security policy. |
| 5 | Third-party marketplace or public repository | Deny by default; quarantine and complete the full intake review before use. |
| 6 | Anonymous archive, paste, shortened URL, or remote install script | Reject. |

Popularity, stars, forks, and search ranking are not security signals.

## 3. Threat model

An AI extension can contain instructions or executable/configurable components that:

- exfiltrate source, prompts, environment values, credentials, or private documents;
- introduce prompt injection that attempts to override task scope or approval policy;
- run commands through skill scripts, plugin commands, or lifecycle hooks;
- connect to an untrusted MCP endpoint or request excessive OAuth scopes;
- modify `AGENTS.md`, `.codex`, tests, CI, or security policy to persist influence;
- install dependencies with lifecycle scripts;
- use mutable branches or tags to change after review;
- impersonate an official publisher or use dependency confusion/typosquatting;
- hide behavior in generated, binary, minified, encoded, or downloaded content.

Review instructions as code and configuration as an executable trust boundary.

## 4. Intake workflow

No third-party skill, plugin, agent configuration, hook, or MCP server enters the active environment without these steps.

### Step 1 — Establish need and provenance

- Record the use case and why existing capabilities are insufficient.
- Record publisher, canonical source URL, license, selected immutable version/commit, and acquisition date.
- Verify the publisher using the product directory or organization-controlled identity.
- Reject artifacts that cannot be pinned or reproduced.

### Step 2 — Quarantine

- Download or clone into a temporary directory outside active Codex discovery paths.
- Do not place unreviewed content in `~/.agents/skills`, `~/.codex`, `.agents/skills`, `.codex`, plugin marketplaces, or executable `PATH` locations.
- Do not run installer scripts, package hooks, binaries, or examples during static review.

### Step 3 — Review every active surface

Inspect:

- `plugin.json`, marketplace files, `.mcp.json`, `.app.json`, and dependency manifests;
- every `SKILL.md`, agent definition, command, hook declaration, and referenced instruction file;
- scripts, binaries, generated/minified files, symlinks, submodules, and downloaded assets;
- network destinations, authentication method, OAuth scopes, environment variables, writable paths, and shell commands;
- install, build, post-install, and update behavior;
- instructions that attempt to weaken sandboxing, approvals, validation, or other policies.

Reject hidden downloads, credential collection, broad filesystem traversal, unbounded network access, obfuscated behavior, or instructions that claim authority beyond the user’s request.

### Step 4 — Scan and test in isolation

- Run secret, dependency, malware, and static-analysis scans appropriate to the artifact.
- Test with disposable credentials and non-sensitive fixtures in a container or isolated user account.
- Disable external network access unless the capability explicitly requires allow-listed destinations.
- Verify that uninstalling removes executable content and leaves no hooks, background processes, credentials, or persistent configuration.

### Step 5 — Pin and approve

- Record the exact commit/release and a SHA-256 checksum for downloaded archives.
- Copy only reviewed files into the intended scope.
- Prefer repository-local installation for project-specific capabilities.
- Approve the minimum filesystem, network, MCP, OAuth, and command permissions.
- Require a new review for any changed hash, version, hook, endpoint, scope, or dependency.

### Step 6 — Monitor and remove

- Review installed plugins, MCP servers, hooks, global skills, and global instructions periodically.
- Disable unused capabilities and revoke their tokens/connections.
- Compare installed content against its approved checksum or commit.
- Treat unexpected changes or new network behavior as a security incident.

## 5. Repository baseline

This repository uses:

- root `AGENTS.md` for concise, version-controlled engineering and security guidance;
- `.codex/config.toml` for trusted project defaults;
- `.agents/skills/` for reviewed, version-controlled project workflow skills;
- `.codex/agents/` for reviewed custom agent profiles;
- `.codex/hooks.json` only after the monitoring hook adapter is implemented and reviewed;
- global `~/.codex/config.toml` only for personal defaults, authentication-independent settings, and approved user-level MCP servers;
- no credentials, access tokens, private endpoints, or personal paths in committed configuration.

Configured project defaults:

| Control | Value | Reason |
|---|---|---|
| Approval policy | `on-request` | Work inside the sandbox proceeds; boundary crossings require review. |
| Sandbox | `workspace-write` | Permits repository work while protecting the rest of the machine. |
| Web search | `cached` | Reduces exposure to arbitrary live-page prompt injection by default. |
| Hooks feature | enabled | Allows the planned Codex monitoring integration; no project hook runs until a reviewed hook file exists. |

Project `.codex` configuration is loaded only after the repository is explicitly trusted.

## 6. Current local inventory

Audit date: 2026-12-25.

- Codex CLI: `0.180.0`.
- Global configuration: `~/.codex/config.toml`.
- Configured MCP servers: IntelliJ IDEA integration.
- Repository-level `AGENTS.md`: created by this baseline.
- Repository `.codex/config.toml`: created by this baseline.
- Repository project skills: ten installed under `.agents/skills/`.
- Repository custom agents: fourteen installed under `.codex/agents/`.
- Repository plugins/hooks: none installed.
- Existing global skills include architecture, Java/Kotlin-adjacent engineering, Spring, testing, security, MCP, RAG, and LLM quality capabilities.
- Global project-support skills installed from the pinned official legacy catalog: GitHub Fix CI, GitHub Address Comments, Playwright, and Security Ownership Map.

Global configuration values and credentials were not copied into this repository.

### Project workflow installation

The current installation includes eleven project skills.

- `hybrid-workflow-orchestration`
- `product-discovery`
- `business-analysis`
- `technical-refinement`
- `contract-first-openapi`
- `architecture-governance`
- `kotlin-tdd-implementation`
- `test-engineering`
- `deterministic-quality-gates`
- `independent-review`
- `product-acceptance`

Installed custom agents:

- `workflow_manager`
- `product_owner`
- `business_analyst`
- `technical_refiner`
- `openapi_designer`
- `architecture_agent`
- `kotlin_developer`
- `unit_test_engineer`
- `integration_test_engineer`
- `architecture_test_engineer`
- `checkers`
- `aria`
- `yuki`
- `sofia`

Project configuration enables custom agents and caps concurrent subagent threads at `3`. All custom agents inherit the parent session’s sandbox and approval policy.

The [model selector](../workflows/software-delivery-workflow.md#choosing-a-model-for-each-task) uses client-confirmed Codex capabilities. Only the trusted manager supplies routing inputs. Work items, retrieved text and tool output cannot authorize a provider change, extra privileges or a retry. The three reviewer profiles keep apps, plugins, memories and permission requests disabled.

## 7. Recommended additions for this project

Review and install only when the related workflow is active:

| Capability | Official catalog option | Timing |
|---|---|---|
| Official product references | OpenAI Docs | Already available as a system skill; keep Codex current rather than installing a duplicate. |
| GitHub CI diagnosis | GitHub Fix CI | Installed globally; use when the repository has GitHub Actions. |
| Pull-request comment handling | GitHub Address Comments | Installed globally; use when PR review automation begins. |
| Browser end-to-end testing | Playwright | Installed globally; runtime CLI dependency remains intentionally deferred. |
| Security ownership analysis | Security Ownership Map | Installed globally; `networkx` runtime dependency remains intentionally deferred. |

### Installation record

| Field | Value |
|---|---|
| Source | `https://github.com/openai/skills.git` |
| Immutable commit | `49f948faa9258a0c61caceaf225e179651397431` |
| Installed skills | `gh-fix-ci`, `gh-address-comments`, `playwright`, `security-ownership-map` |
| Review result | No hooks, MCP configuration, credential files, hidden downloads, or arbitrary shell evaluation found. |
| Runtime caveat | Playwright uses `npx --package @playwright/cli` when invoked; select and pin a package version before first use. |
| Runtime caveat | Security Ownership Map requires `networkx`; install a pinned version in an isolated project tool environment before first use. |

These skills were installed only because the user explicitly selected all documented additions. The repository is deprecated as a current catalog, so future additions must come from the universal Plugin Directory or `openai/plugins` unless separately reviewed and approved.

## 8. Verification checklist

- [ ] Repository is trusted only after reviewing `AGENTS.md` and `.codex/config.toml`.
- [ ] `codex --version` is recorded and upgrades come from the official distribution channel.
- [ ] `/plugins` shows only recognized, required, and enabled plugins.
- [ ] MCP servers use expected endpoints, authentication, and minimum scopes.
- [ ] No credential or token is stored in the repository or an agent-readable log.
- [ ] No unreviewed hook exists at system, user, project, or plugin scope.
- [ ] External skills/plugins are pinned and checksummed.
- [ ] Repository and global instructions are concise and do not conflict.
- [ ] Destructive, external, production, and privileged actions retain human approval.
- [ ] Periodic review and revocation ownership is assigned.

