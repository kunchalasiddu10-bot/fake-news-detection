# VeritasAI - Sub-Agent Registry & State Tracker

This file tracks the active states, contexts, and handoffs of specialized sub-agents working under the Antigravity Workflow Orchestrator.

## Sub-Agent Directory

| Agent Name | Role | Primary Objective | State | Target File(s) |
|---|---|---|---|---|
| **Lead Orchestrator** | Coordination & SOP Enforcement | Manage development flow, parse test results, maintain execution loop | `ACTIVE` | `agents.md`, `sop.md` |
| **TDD Test Engineer** | Test Suite Architect | Write comprehensive unit tests in Python (`unittest`) before coding | `IDLE` | `backend/tests/` |
| **AI Feature Engineer** | Backend Logic & ML Dev | Build NLP models (Naive Bayes, TF-IDF, Heuristics, Server) to pass tests | `IDLE` | `backend/` |
| **Frontend Designer** | Premium UI Developer | Create glassmorphic CSS, HTML layout, and app interaction logic | `IDLE` | `frontend/` |

## Execution Progress

```mermaid
stateDiagram-v2
    [*] --> Phase1_Blueprint : Establish SOPs & Agents
    Phase1_Blueprint --> Phase2_TDD_Write : Write Test Suites
    Phase2_TDD_Write --> Phase2_TDD_Code : Develop Components
    Phase2_TDD_Code --> Phase2_TDD_Test : Execute Tests
    Phase2_TDD_Test --> Phase2_TDD_Code : Test Fails (Correct)
    Phase2_TDD_Test --> Phase3_Audit : Tests Pass
    Phase3_Audit --> Phase4_Manifest : Guidelines Complied
    Phase4_Manifest --> [*]
```

## Handoff Logs & Current State

### Step 1: Initialization (Lead Orchestrator)
- **Status**: Completed
- **Details**: Project directory established, `agents.md` and `sop.md` initialized. Ready to begin Phase 2 (Autonomous TDD Execution Loop).
- **Handoff To**: TDD Test Engineer
