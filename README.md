# AI Registry Spec

> An open specification for building enterprise AI agent registries — schema definitions, lifecycle states, governance patterns, and API contracts for managing AI systems at scale.

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![PRs Welcome](https://img.shields.io/badge/PRs-welcome-brightgreen.svg)](CONTRIBUTING.md)

---

## The Problem

Most enterprises deploying AI agents have no centralised answer to:

- What AI agents are running in production right now?
- Who owns each agent, and who approved it?
- What data does each agent have access to?
- When was it last evaluated? Is it still performing?
- How do we prove AI governance to compliance and auditors?

Without a registry, AI spreads as shadow infrastructure — ungoverned, unaudited, and unaccountable.

**This spec gives you the blueprint to fix that.**

---

## What Is an AI Registry?

An AI Registry is a centralised governance and discovery platform that manages the full lifecycle of every AI agent, model, and automated system in your enterprise.

Think of it as the **source of truth** for all AI activity — the equivalent of a software catalog (like Backstage) but purpose-built for AI systems.

### Core Functions

| Function | Description |
|---|---|
| **Discovery** | Find any AI agent running in the organisation |
| **Governance** | Approve, reject, or escalate agents before production |
| **Evaluation** | Track performance metrics and compliance status |
| **Lifecycle** | Manage agents from proposal through decommission |
| **Audit** | Complete, queryable history of every AI decision |

---

## Quick Start

```bash
git clone https://github.com/nextleap002-collab/ai-registry-spec.git
cd ai-registry-spec

# Validate an agent registration file
pip install pyyaml jsonschema
python scripts/validate_agent.py --file examples/claims_agent_registration.yaml

# List all agents in a registry directory
python scripts/list_agents.py --registry examples/
```

---

## Repository Structure

```
ai-registry-spec/
├── README.md
├── SPEC.md                                  # Full specification document
├── schemas/
│   ├── agent_registration.schema.yaml       # Schema for registering an agent
│   ├── governance_review.schema.yaml        # Schema for governance review records
│   ├── lifecycle_states.yaml                # All valid lifecycle states + transitions
│   └── access_control.schema.yaml          # RBAC and permission model
├── examples/
│   ├── claims_agent_registration.yaml       # Healthcare RCM agent example
│   ├── code_review_agent_registration.yaml  # Dev tools agent example
│   ├── governance_review_example.yaml       # Completed governance review
│   └── registry_index.yaml                  # Sample registry index file
├── scripts/
│   ├── validate_agent.py                    # Validate agent YAML against schema
│   ├── list_agents.py                       # List and filter registry entries
│   └── check_lifecycle.py                   # Check valid state transitions
├── docs/
│   ├── governance.md                        # Governance model deep dive
│   ├── lifecycle.md                         # Lifecycle states explained
│   ├── rbac.md                              # Access control model
│   └── integrations.md                      # Backstage, ServiceNow, Jira integrations
└── CONTRIBUTING.md
```

---

## The Agent Registration Schema

Every AI agent in the registry is defined by a registration record:

```yaml
agent:
  id: "rcm-claims-001"
  name: "Claims Pre-Submission Risk Scorer"
  version: "2.1.0"
  status: "production"           # See lifecycle states below
  owner:
    team: "revenue-cycle-platform"
    lead: "eng-lead@company.com"
    pm: "pm@company.com"
  classification:
    type: "prediction"           # prediction | generation | action | orchestrator
    risk_level: "high"           # low | medium | high | critical
    data_sensitivity: "phi"      # public | internal | confidential | phi | pii
  capabilities:
    - "claim-risk-scoring"
    - "denial-prediction"
  integrations:
    - system: "claims-processor"
      access: "read"
    - system: "billing-db"
      access: "read"
  governance:
    approved_by: "ai-governance-board"
    approval_date: "2024-08-28"
    last_reviewed: "2025-03-01"
    next_review: "2025-06-01"
    agent_score: 94.0            # From AGENT Score framework
```

---

## Lifecycle States

Every agent in the registry exists in exactly one of these states:

```
  PROPOSED ──► UNDER_REVIEW ──► APPROVED ──► STAGING ──► PRODUCTION
                    │                                          │
                    ▼                                          ▼
                REJECTED                                   RETIRED
                                          │
                                     SUSPENDED ◄── (policy violation)
```

| State | Meaning | Who Can Transition |
|---|---|---|
| `proposed` | Agent submitted for consideration | Any engineer |
| `under_review` | Governance review in progress | AI governance team |
| `approved` | Cleared for staging deployment | Governance approver |
| `staging` | Limited deployment, monitored | Platform team |
| `production` | Full deployment, actively governed | Platform team |
| `suspended` | Temporarily halted — issue detected | Governance or on-call |
| `retired` | Permanently decommissioned | Governance approver |
| `rejected` | Not approved for deployment | Governance approver |

---

## Governance Model

### Who Approves What

```
Risk Level    │ Approver Required
──────────────┼────────────────────────────────────
low           │ Team lead sign-off
medium        │ AI Platform PM + Security review
high          │ AI Governance Board + Legal review
critical      │ C-suite sign-off + External audit
```

### What Gets Reviewed

Every agent undergoing governance review must document:

1. **Purpose & scope** — What does the agent do? What is it NOT allowed to do?
2. **Data access** — What data does it read, write, or transmit?
3. **Human oversight** — When does it escalate? Who reviews escalations?
4. **Failure modes** — What happens when it fails? What's the fallback?
5. **Evaluation plan** — How will performance be measured? (See [AGENT Score](https://github.com/nextleap002-collab/agent-score-framework))
6. **Compliance check** — HIPAA / GDPR / SOC2 / internal policy as applicable

---

## Access Control Model

The registry uses role-based access control (RBAC) with four default roles:

| Role | Can Do |
|---|---|
| `agent-author` | Submit proposals, update own agent records |
| `reviewer` | Conduct governance reviews, add review notes |
| `approver` | Approve/reject agents, trigger lifecycle transitions |
| `registry-admin` | Full access, manage roles, view audit logs |

All actions are logged with actor, timestamp, and reason.

---

## Audit Trail

Every registry action generates an immutable audit log entry:

```yaml
audit_event:
  event_id: "evt-20250301-0042"
  timestamp: "2025-03-01T14:23:11Z"
  actor: "governance-board"
  actor_role: "approver"
  action: "status_transition"
  agent_id: "rcm-claims-001"
  from_state: "under_review"
  to_state: "approved"
  reason: "All governance checks passed. AGENT Score 94.0. Approved for staging."
  evidence_links:
    - "https://jira.company.com/AIREV-204"
```

---

## Integration Patterns

### Backstage (Internal Developer Portal)
Register agents as Backstage catalog entities using the `kind: AIAgent` custom entity type. See [docs/integrations.md](docs/integrations.md).

### CI/CD Pipeline
Add registry validation as a deployment gate — agents not in `approved` or `production` state cannot deploy:

```bash
python scripts/check_lifecycle.py --agent rcm-claims-001 --required-state approved
# Exits 0 if agent is approved, 1 otherwise — use as pipeline gate
```

### AGENT Score
Pair with [AGENT Score Framework](https://github.com/nextleap002-collab/agent-score-framework) to automatically update registry records with evaluation scores on a schedule.

---

## Real-World Context

This specification was developed from direct experience governing **30+ production AI agents** at enterprise scale in a healthcare technology environment. Key lessons:

- **Lifecycle states matter more than metadata** — most governance failures happen at transitions, not at rest
- **Audit trails are the product** — compliance teams care about the log, not the dashboard
- **Risk classification drives everything** — a `low` risk agent and a `critical` risk agent need completely different governance paths
- **Integration with existing tools wins** — registries that require new tooling get abandoned; ones that plug into Backstage/Jira/Slack get used

---

## Related Projects

- [AGENT Score Framework](https://github.com/nextleap002-collab/agent-score-framework) — evaluate and score production AI agents

---

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md). Especially welcome:
- Integration guides for specific platforms (ServiceNow, Salesforce, etc.)
- Industry-specific governance templates (financial services, legal, education)
- API contract definitions (OpenAPI spec for a registry REST API)

---

## About

Built from real enterprise experience. Not theoretical.

**Author:** Vikash Singh — AI Platform & Product Leader
**LinkedIn:** [linkedin.com/in/vikash-singh-13b0b8120](https://linkedin.com/in/vikash-singh-13b0b8120)
**Related:** [AGENT Score Framework](https://github.com/nextleap002-collab/agent-score-framework)

---

## License

MIT — free to use, adapt, and build on.
