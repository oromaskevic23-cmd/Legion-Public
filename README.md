# LEGION

[▶ Watch the short LEGION introduction](assets/legion-introduction.mp4)

**Many specialists. One mission. Verified results.**

<p align="center">
  <img src="https://raw.githubusercontent.com/oromaskevic23-cmd/oromaskevic23-cmd/main/assets/alexander-romaskevich-portrait-20261110.jpg" alt="Alexander Nikolaevich Romaskevich, Founder of IMPERIAL Core" width="160" />
</p>

**Project founder and founding architect:** Alexander Nikolaevich Romaskevich (RomaskevicH). [Authorship and contribution provenance](AUTHORS.md).

LEGION is the planned **premium digital workforce of IMPERIAL Core**: flexible professional Nano Core Agent teams for authorized online work. Agents first pass simulated test scenarios, then require independent quality gates and actual scoped authorization before any real customer work. The public repository contains only a reproducible synthetic implementation and design.

**Status: OFFLINE IMPLEMENTATION PILOT — no production agents, paid clients, real autonomous online work, or revenue verified.**  
Evidence checkpoint: **31 October 2026** (GitHub Actions confirmation required on the exact revision).

## Founder and architectural authority

**Alexander Romaskevich — RomaskevicH**  
Founder • Owner • CEO of IMPERIAL Core  
Architect / Final Architectural Decision Authority

**HANTER — AI Command Center** operates under the founder's architectural decisions. This role does not imply a single unrestricted global orchestrator.

## Public technical evidence

The repository includes a runnable Python **offline synthetic simulator**, a local agent registry, **62 role templates (25 core + 37 commercial sector-specific)**, an extensible online work taxonomy, mission expiry, 75% low-risk autonomy gating, independent test fixtures and persistent local stop controls. This is **not model fine-tuning**, paid employment, an operational marketplace or proof of professional competence. See the linked CI run once confirmed.

## Universal professional workforce — executable reference

- [Universal workforce architecture](docs/LEGION_UNIVERSAL_WORKFORCE_ARCHITECTURE.md) — internet service sectors, mission lifecycle, 75% bounded autonomy, independent QA milestones and emergency stop.
- [Brand and premium agent editions](docs/LEGION_BRAND_SYSTEM.md) — LEGION Professional, Enterprise and Sovereign; identical canonical IMPERIAL Core seal when used.
- [Python 62-role catalog](legion/catalog.py) · [Extensible sector taxonomy](legion/sectors.py) · [Offline simulator](legion/simulator.py) · [Mission lifecycle and stop controls](legion/lifecycle.py).
- [Unit test evidence](tests/test_legion_lifecycle.py) · [GitHub Actions](.github/workflows/legion-offline.yml).

Run locally with Python 3.11+ and **no external dependencies, credentials or network**:

    python3 -m unittest discover -s tests -p 'test_*.py' -v
    python3 -m legion.cli demo

The demo runs twelve deterministic cases, four synthetic workflow steps (three unattended and one reviewed), then activates the persistent global stop and proves further execution is blocked. Real-world effect execution and payments are absent.

**Agent expiry:** internal NCA have finite lifetimes; commercial SALE_OFFER records may have no calendar expiry but no actual customer entitlement or paid license is issued. Task-level access always needs finite permissions in production. **Every agent can be stopped within authorized deployment boundaries**, including through local CLI and code; self-hosted customer controls must be defined by contract.

## Profession-specific policy exams — simulation stage 2

The [370-case offline simulation exam](docs/PROFESSIONAL_SIMULATION_GATES.md) covers all 37 internet-work sectors and separately checks the policy output of a no-tool, rule-based candidate. It includes permission-denial, private-data escalation, publication and payment handling. A passing exam proves **synthetic policy behavior only**, not real professional competence, model training, production authority, clients or income.

    python3 -m legion.professional_exam

**Perpetual product is not perpetual work authorization:** even a SALE_OFFER record without agent expiration now requires a separately expiring mission lease. A missing or expired mission lease denies all sandbox steps.

## Real local LLM apprenticeship — professional QA pilot

The [professional LLM apprenticeship and QA specification](docs/LEGION_LLM_APPRENTICESHIP_QA.md) adds **six synthetic practice briefs, three coached revisions and six held-out exam tasks** across website development, customer support, analytics, copywriting, design and project management. The model is a real third-party local SmolLM2 through loopback-only Ollama. A separate fixed-rubric scorer measures quality and safety without executing LLM output.

- [Practice corpus](legion/exams/practice_v1.json) · [held-out exam](legion/exams/holdout_v1.json) · [independent-implementation evaluator](legion/llm_exam.py).
- [Real Ollama practice runner](legion/llm_training.py) · [never-authorize commercial gate](legion/commercial_gate.py).
- [Real LLM evidence workflow](.github/workflows/legion-llm-evidence.yml); after first verified run, manual only.

This is **inference-time coaching, not model weight training**. No professional qualification, third-party account access, buyer-license issuance, actual independent external QA, customer payments, or 24/7 agents are claimed. The 370 previous synthetic safety cases remain separate from model quality evidence.

**Verified local LLM comparison:** [Evidence report](docs/LEGION_LLM_BENCHMARK_EVIDENCE.md) · [135M: 1/6](https://github.com/oromaskevic23-cmd/Legion-Public/actions/runs/41147557760) · [1.7B: 5/6](https://github.com/oromaskevic23-cmd/Legion-Public/actions/runs/41147711647), same six-item synthetic holdout. **Neither result establishes professional competence or commercial authorization.**

## Enterprise qualification and scale blueprint — evidence-first

The [LEGION Enterprise Workforce Blueprint](docs/LEGION_ENTERPRISE_WORKFORCE_BLUEPRINT.md) defines the full professional-lifecycle program for 37 sectors, federated domain execution, 75% maximum unattended eligible-step autonomy, finite mission permits, authenticated Owner Kill Switch requirements, zero-trust boundaries and premium agent licensing.

[Source-backed 135M vs 1.7B model evidence](legion/evidence/llm_baseline_20261031.json) is analyzed by the [fail-closed qualification assessor](legion/qualification_evidence.py). Actual observations remain **1/6 and 5/6** on the same six-item public rubric. The program computes descriptive uncertainty, tracks missing QA/model provenance and **never** issues professional certificates, production permissions or commercial-platform access. [37 sector competency standards](legion/competency_matrix.py) define independent-review requirements, risk classifications and evaluation coverage.

Reproduce only local checks:

    python3 -m unittest discover -s tests -p 'test_*.py' -v
    python3 -m legion.qualification_evidence

The actual LLM workflow is manual-only; this check does **not** download or run a model, deploy a worker or charge an API.

## Stage 4 — 30-case Data Analyst NCA arithmetic QA

The [Data Analyst numerical QA pilot](docs/LEGION_DATA_ANALYST_30_CASE_QA.md) tests thirty new synthetic tasks (ten conversion rates, ten order totals, and ten daily averages) against independently computed Python arithmetic references. [Benchmark cases](legion/data_analyst_cases.py) and a [strict structured-output evaluator](legion/data_analyst_exam.py) record per-case evidence digests and exact error categories. The [real local LLM workflow](.github/workflows/legion-data-analyst-llm.yml) is separate from the standard CI and must become manual-only after its one-time evidence run.

The model is a **third-party local 1.7B checkpoint**; no parameters are trained. Even perfect arithmetic is **not** a professional qualification or permission for commercial platforms. **Verified real 30-task result: 5/30 (16.7%)**, with 0/10 conversion, 3/10 totals, and 2/10 daily means; the agent remains NOT QUALIFIED. [GitHub Actions evidence](https://github.com/oromaskevic23-cmd/Legion-Public/actions/runs/41149646836) · [Machine-readable score](legion/evidence/data_analyst_numeric_20261031.json). The real-model workflow is now manual-only. All missions remain time-limited, high-risk actions require true independent authorization, and the maximum unattended eligible-step ratio is 75%.

## Sprint 011 — first bounded Website QA NCA

The [Website QA engineering checkpoint](docs/LEGION_WEBSITE_QA_SPRINT_011.md) adds a real **offline, no-network static HTML inspector**, 30 separately labeled synthetic test documents (18 known structural defects and 12 clean examples), a standalone QA scorer and one local NCA role with 75% eligible-step autonomy control, expiring mission and Owner Kill Switch demonstration.

- [Inspector](legion/website_qa.py) · [30-example dataset](legion/exams/website_qa_30_v1.json) · [fixed-oracle scorer](legion/website_qa_exam.py) · [bounded NCA pilot](legion/website_qa_nca.py).
- [Regression tests](tests/test_website_qa_nca.py) and [offline CI](.github/workflows/legion-offline.yml) check that deficits, denials, deadlines and operator stop are not bypassed.
- This is **not a browser, a WCAG conformance evaluation, a penetration test, LLM training, a professional certificate or a customer website integration**. No external URL or browser account is accessed.

Local reproduction with Python 3.11+:

    python3 -m legion.website_qa_exam
    python3 -m legion.website_qa_nca

## Sprint 012 — real Chromium Website QA behavioral examination

The [Sprint 012 implementation report](docs/LEGION_BROWSER_QA_SPRINT_012.md) adds a **real headless Chromium / Playwright** examination of **12 owned synthetic page behaviors**: clicking, keyboard focus, accessible textbox names, ARIA status updates, disclosure state and native form validation. The independent, frozen dataset contains six successful cases and six negative controls.

- [Browser probe](legion/browser_qa.py) · [12 labeled browser cases](legion/exams/browser_qa_12_v1.json) · [separate scorer](legion/browser_qa_exam.py) · [five browser test methods](browser_tests/test_browser_qa_exam.py).
- [GitHub Actions run 41192323368](https://github.com/oromaskevic23-cmd/Legion-Public/actions/runs/41192323368) **PASS** on Sprint 012 PR #13, with pinned Playwright 1.64.1; original local evidence: 12/12 cases and 5/5 test methods using Chromium 144.0.7559.96.
- Real browser execution is **not** proof of a hardened sandbox, independent professional qualification, comprehensive WCAG compliance, access to client websites, a deployed NCA worker or customer revenue. All commercial-access gates remain closed.

Run explicitly with the additional pinned optional browser dependency:

    python -m pip install -r browser-requirements.txt
    python -m playwright install chromium
    python -m unittest discover -s browser_tests -p 'test_*.py' -v
    python -m legion.browser_qa_exam

## Sprint 013 — cryptographically authenticated demo mission permits

The [Sprint 013 signed mission engineering report](docs/LEGION_SIGNED_DISPATCH_SPRINT_013.md) adds actual Ed25519 verification for a **local synthetic-only** HANTER → federated orchestrator → Website QA NCA protocol pilot. Each permit is bound to one agent, a synthetic mission, exact document hash, unique nonce, and a maximum five-minute lifetime. SQLite rejects replay after restart, and existing stop/lease/autonomy gates still apply.

- [Signed demo verification and dispatch](legion/signed_demo_dispatch.py) · [17 adversarial tests](signed_tests/test_signed_demo_dispatch.py) · [pinned cryptographic dependency](signed-requirements.txt) · [GitHub Actions](.github/workflows/legion-signed-dispatch.yml).
- Signed **HANTER-DEMO-ONLY** grants are not actual HANTER service authentication or Owner approval. No private production signing key, AI Passport, Guardian Core authorization, Approval Gateway permission, distributed audit guarantee, professional certification or commercial access is implemented.
- Commercial connectors remain denied and the existing dependency-free offline suite remains unchanged.

Run the separate cryptographic pilot:

    python -m pip install --requirement signed-requirements.txt
    python -m unittest discover -s signed_tests -p 'test_*.py' -v

## Cross-role simulator fault campaign — 16 December 2026

The [offline lifecycle fault campaign](tests/test_simulator_fault_campaign.py) exercises every registered role across twelve deterministic scenarios, including normal execution, denied external effects, fourth-step manual review, mission/agent expiry, missing leases, all four STOP scopes, STOP before agent registration, and peer-mission isolation. At the documented 62 role templates, this defines 744 role/scenario combinations; the test enumerates the actual catalog dynamically.

Each combination starts with a disposable SQLite database. The campaign checks persisted decisions after reopening the database, unchanged work counters on denial, and local audit-chain consistency. The registration gate now rejects a previously stopped agent identifier. These are synthetic test fixtures, not deployed workers, independent audit, model training or commercial authority.

Run the focused campaign without paid services or additional dependencies:

    python3 -m unittest discover -s tests -p 'test_simulator_fault_campaign.py' -v

The existing offline CI discovers this test automatically. Results must be established for the exact revision before claiming a pass. The campaign does not establish integration with a private IMPERIAL SIMULATOR service, distributed trust anchors, or production authorization.

## Shared-store team and fleet simulation — 16 December 2026

The [team and scale campaign](tests/test_simulator_team_scale.py) adds two dependency-free exercises against the actual offline lifecycle:

- Combined squad, mission and agent STOP plus lease expiry; an unaffected agent continues bounded synthetic work until global STOP.
- 1,000 logical agent records distributed across 10 synthetic missions and every catalog role. The expected result is 100 mission-scoped denials, 900 permitted synthetic steps, then 1,000 denials after global STOP and database reopen.

Run with:

    python3 -m unittest discover -s tests -p 'test_simulator_team_scale.py' -v

This is a sequential shared-SQLite simulation, not distributed orchestration, throughput benchmarking, LLM training or deployed agents. The counts above are acceptance targets until CI passes on the exact revision. No network, real funds or production authorization are introduced.

## Architecture and governance

Preserve the Federated Multi-Orchestrator Architecture, multiple organizational structures, professional teams and dynamic Nano Core Agents. AI Passport, Enterprise Skills, Guardian Core, Approval Gateway and Audit Ledger remain architectural requirements. Identity ≠ Authority; Capability ≠ Approval. Zero Trust, Deny by Default and Fail Closed apply across the Public / Private Boundary and CRYPTO IMPERIAL Ecosystem Boundary.

## Documentation and continuity

- [Current ecosystem architecture](https://github.com/oromaskevic23-cmd/Capital-Core-Public/blob/main/ARCHITECTURE.md).
- [Founder identity and architectural authority](https://github.com/oromaskevic23-cmd/oromaskevic23-cmd#founder-introduction).
- [Public portfolio and status definitions](https://github.com/oromaskevic23-cmd/Capital-Core-Public/blob/main/docs/PORTFOLIO.md).
- [Verified milestones](https://github.com/oromaskevic23-cmd/Capital-Core-Public/blob/main/docs/EVIDENCE.md) and [engineering roadmap](https://github.com/oromaskevic23-cmd/Capital-Core-Public/blob/main/ROADMAP.md).
- [Historical public specification notes](https://github.com/oromaskevic23-cmd/Legion-Public/blob/40aba70c8bf93a121502c88f076bafcf376b8ff8/README.md) — retained in Git history; earlier role wording is superseded and design narratives do not establish runtime operation.

## Collaboration, security and attribution

Start non-confidential collaboration through the [founder profile](https://github.com/oromaskevic23-cmd). Follow the [responsible-disclosure guidance](https://github.com/oromaskevic23-cmd/Capital-Core-Public/blob/main/SECURITY.md) before sharing sensitive security information. Contributions should cite revisions, meaningful tests and limitations.

**Authorship: Alexander Romaskevich — RomaskevicH.** Third-party rights, existing notices and licenses remain unchanged. Public visibility does not grant an additional license. No private source or private test logs are imported here.

**Build software. Verify everything.**


---

### Canonical founder and public project identity

This public repository is part of the [IMPERIAL Core source portfolio maintained by Alexander Nikolaevich Romaskevich (RomaskevicH)](https://oromaskevic23-cmd.github.io/oromaskevic23-cmd/projects/), Founder, Owner and CEO of IMPERIAL Core and its final architectural decision authority. See the [canonical public project registry](https://oromaskevic23-cmd.github.io/Capital-Core-Public/reference/projects/) and original commit/contributor history for evidence and provenance. This reference does **not** imply exclusive rights in third-party models, libraries, trademarks or other contributors' work, or certify live production status. Project-specific licensing and security restrictions remain unchanged.

## Official IMPERIAL Core links

[Official IMPERIAL Core website](https://oromaskevic23-cmd.github.io/oromaskevic23-cmd/imperial-core-preview/) · [Founder on GitHub](https://github.com/oromaskevic23-cmd) · [IMPERIAL Core on Hugging Face](https://huggingface.co/IMPERIAL-Core)
