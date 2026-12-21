# Agent Skill Studio

**English** | [Tiếng Việt](README.vi.md)

A **self-contained, host-agnostic toolkit** merging two complementary AI Agent engineering skills into one public repository:

- **`ai4all`** — **AI Agent Architecture Advisor** grounded in the **AAIF `4x20 | 8-5-5` (`V4.5`)** framework (bundled offline in [`docs/framework/`](docs/framework/README.md)).
- **`skill`** — **Agent Skill Creator, Reflector & 8-Gate Auditor** with deterministic Python 3.12+ CLI scripts, templates, eval datasets, and 4 specialized subskills.

Works out of the box as an **Antigravity Plugin** (`plugin.json`, `rules/AGENTS.md`) and as portable **AAIF `agentskills.io` v1.0** skills for **Claude Code**, **Codex**, and **Cursor**.

---

## End-to-End Workflow

```mermaid
flowchart LR
    A["1. Problem & Scale\n(Non-AI Filter DC1)"] --> B["2. ai4all\nIPO + 4x20 | 8-5-5 Blueprint"]
    B --> C["3. sipoc-agent-architect\n8-Axis Process Split"]
    C --> D["4. skill (CREATE)\ninit_skill.py Scaffold"]
    D --> E["5. skill-reflection\n7-Layer Critique & Anti-Overfit"]
    E --> F["6. skill-agent-auditor\n8-Gate Lint + Pytest + Review"]
```

---

## Repository Map

| Path | Description |
| :--- | :--- |
| [`skills/ai4all/`](skills/ai4all/SKILL.md) | Architecture advisor (`blueprint`, `diagnose`, `optimize`, `explain`), IPO playbook, blueprint template, worked example, and trigger evals |
| [`skills/skill/`](skills/skill/SKILL.md) | Skill creator, upgrader, reflector, and 8-gate auditor with CLI tools, templates, references, and evals |
| [`skills/skill/subskills/sipoc-agent-architect/`](skills/skill/subskills/sipoc-agent-architect/SKILL.md) | Shared 8-axis `S-I-P-O-C-Im-St-Mo` process decomposition subskill (Full & Compact modes) |
| [`skills/skill/subskills/skill-agent-auditor/`](skills/skill/subskills/skill-agent-auditor/SKILL.md) | Independent 8-gate auditor (`audit_skill_or_agent.py` + fan-out workflow) |
| [`skills/skill/subskills/skill-reflection/`](skills/skill/subskills/skill-reflection/SKILL.md) | 7-layer / 7-tier design reflection & overfitting maintenance |
| [`skills/skill/subskills/skill-creator/`](skills/skill/subskills/skill-creator/SKILL.md) | Upstream vendor library (`lint_cruft.py`, `package_skill.py`, `quick_validate.py`) — see [`THIRD_PARTY_NOTICES.md`](THIRD_PARTY_NOTICES.md) |
| [`docs/framework/`](docs/framework/README.md) | Sanitized, offline-ready core **AAIF `4x20 | 8-5-5` (`V4.5`)** reference docs, 27-pain diagnostic matrix, glossary, and `solution_catalog.json` |
| [`scripts/verify_public_safety.py`](scripts/verify_public_safety.py) | Zero-leak, zero-broken-link, and zero-cache safety gate |
| [`AGENTS.md`](AGENTS.md) · [`plugin.json`](plugin.json) | Multi-platform agent guide and Antigravity plugin manifest |

---

## Quick Start

### 1. Clone

```bash
git clone https://github.com/minhgssp/agent-skill-studio.git
cd agent-skill-studio
```

### 2. Use with Your AI Coding Tool

- **Antigravity:** Load the repository root as a plugin (reads `plugin.json`, `rules/AGENTS.md`, and `skills/`). Invoke `/ai4all` or `/skill`.
- **Claude Code:** Copy or symlink `skills/ai4all` and `skills/skill` (plus `docs/framework/` if keeping offline links) into your project's skills folder, or reference `AGENTS.md`.
- **Codex / Cursor:** Attach `@AGENTS.md`, `@skills/ai4all/SKILL.md`, or `@skills/skill/SKILL.md` in your prompt.

### 3. Deterministic CLI Commands (`Python 3.12+`)

```bash
# Scaffold a new skill (dry-run preview)
python skills/skill/scripts/init_skill.py my-helper --type skill --domain ops --path ./skills --dry-run --json

# Lint skill packages against strict v5.0 rules
python skills/skill/scripts/lint_skill_package.py --path skills/skill --strict-v5
python skills/skill/scripts/lint_skill_package.py --path skills/ai4all --strict-v5

# Run the fast mechanical audit
python skills/skill/subskills/skill-agent-auditor/scripts/audit_skill_or_agent.py --path skills/ai4all --strict-v5 --fast --json

# Run trigger routing evaluation (prompt-only, no API key required)
python skills/skill/scripts/eval_trigger.py skills/skill --prompt-only --json

# Verify repository safety (zero leaks, zero broken links, zero cache artifacts)
python scripts/verify_public_safety.py --json

# Run unit tests (run skill-creator separately to avoid init_skill module shadowing)
pytest -p no:asyncio skills/skill/scripts/tests skills/skill/subskills/skill-agent-auditor/scripts/tests
pytest -p no:asyncio skills/skill/subskills/skill-creator/scripts/tests
```

---

## Privacy & Sanitization

This public repository has been scrubbed of all personal information, internal paths, private IP addresses, API keys, internal project identifiers, and private transcript-derived evaluation datasets. You can re-verify at any time with:

```bash
python scripts/verify_public_safety.py --json
```

---

## License

- **Code, CLI tools, templates, and skill manifests (`skills/`, `scripts/`, `plugin.json`, `AGENTS.md`):** **MIT License** (see [`LICENSE`](LICENSE)).
- **Educational & framework reference documentation (`docs/framework/`):** **CC BY-SA 4.0**.
- **Third-party upstream library (`skills/skill/subskills/skill-creator/`):** Retains its upstream licenses (`LICENSE.txt` and `LICENSE-MIT.txt`) — see [`THIRD_PARTY_NOTICES.md`](THIRD_PARTY_NOTICES.md).
