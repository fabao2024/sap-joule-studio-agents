# Enterprise AI Agents with SAP Joule Studio

Two agentic AI solutions built with **SAP Joule Studio** on the SAP Business AI Platform. One is a custom agent built from scratch. The other extends an SAP-delivered agent without touching its code.

| | Agent | Type | Business goal |
|---|---|---|---|
| 1 | [Customer Billing Review Agent](agents/01-customer-billing-review-agent) | Custom AI agent + 2 MCP servers | Billing review: **~30 min → ~5 min** (target) |
| 2 | [Financial Closing Escalation Extension](agents/02-financial-closing-escalation-extension) | Extension of SAP's Financial Closing Assistant | Escalate closing issues: **2 h → 15 min** (target) |

Both are **read-only and advisory by design**: the agent recommends, a human acts.

> Company names (Kestrel Industrial Supply, Halvorsen Machinery Group), thresholds and priority labels are fictional sample values. All data shown comes from mock data in Joule Studio's preview environment.

---

## How Joule Studio builds an agent

Joule Studio uses **intent-based development**: you describe the business outcome, and the studio generates the requirements, the specification and the implementation, which you then review and refine.

```mermaid
flowchart LR
    I[Intent] --> P[PRD] --> S[Specification] --> C[Solution<br/>code + assets] --> T[Testing] --> D[Deploy to<br/>SAP-managed runtime]
```

Each solution folder in this repo follows that flow: `intent.md` → `product-requirements-document.md` → `specification/` → `assets/` + `solution.yaml`.

---

## Agent 1 · Customer Billing Review Agent

**Problem.** Billing specialists had to cross-check two systems to answer one question: *is this customer paying the way the contract says?*

**Solution.** A read-only agent that pulls billing documents and contract payment terms from SAP S/4HANA, compares them, and returns a **Customer Billing Review Summary** with a justified recommendation.

```mermaid
flowchart LR
    U[Billing specialist] -- A2A --> A[Billing Review Agent<br/>Python · LangGraph<br/>Claude 4.5 Sonnet via SAP Generative AI Hub<br/>temperature 0]
    A -- MCP --> M1[MCP server<br/>Billing info]
    A -- MCP --> M2[MCP server<br/>Contract info]
    M1 -- OData --> S1[(S/4HANA<br/>CE_BILLINGDOCUMENT_0001)]
    M2 -- OData --> S2[(S/4HANA<br/>CONTRACTACCOUNT_0001)]
```

**Request routing.** The agent classifies each request before calling any tool:

| Request type | Tools called | Output |
|---|---|---|
| Billing-only | Billing tools only | Invoices, payment status, open items |
| Contract-only | Contract tools only | Payment terms, credit limit, payment method |
| Full review | Both, then compare | Customer Billing Review Summary + recommendation |
| Out of scope | None | Clear decline (no credits, write-offs, collections, edits) |

**Read-only, enforced in three layers**

1. **Tool surface.** The generated MCP servers expose read operations only (billing: 84 → 27 tools). No update, delete or post-to-accounting tool exists.
2. **Skill allowlist.** The agent's skill can only call `list`, `get` and `count` tools.
3. **Prompt guardrails.** Never modify data, never fabricate, decline out-of-scope requests.

**Quality and observability**

- 118 / 118 tests passed (unit + integration), ~70% coverage, including 6 behavior scenarios: billing-only, contract-only, full review, out-of-scope under user pressure, tool failure without fabrication, and memory follow-up.
- Prompt-injection detection on every tool result.
- Business milestones M1–M5 logged as `achieved` / `missed`, plus OpenTelemetry spans.

![Test results in Joule Studio](docs/images/test-results.png)

<p>
  <img src="docs/images/preview-summary.png" alt="Preview: full customer review" width="48%">
  <img src="docs/images/preview-billing-table.png" alt="Preview: billing status overview with mock data" width="48%">
</p>

📁 [agents/01-customer-billing-review-agent](agents/01-customer-billing-review-agent) · start with the [agent code](agents/01-customer-billing-review-agent/assets/customer-billing-review-agent/app/agent.py) and the [billing-review skill](agents/01-customer-billing-review-agent/assets/customer-billing-review-agent/app/skills/billing-review/SKILL.md).

---

## Agent 2 · Financial Closing Escalation Extension

**Problem.** A multi-entity manufacturer runs hundreds of interdependent period-end closing tasks. SAP's Financial Closing Assistant already coordinates them, but had no company-specific rules for what needs escalating now.

**Why extend instead of build.** SAP already ships the assistant. An extension adds behavior as a **separate artifact**: SAP's code stays untouched (clean core), existing capabilities keep working, and the agent keeps receiving SAP updates.

```mermaid
flowchart LR
    U[Finance user] --> FCA[SAP Financial Closing Assistant<br/>SAP-delivered, unchanged]
    EXT[Escalation extension<br/>extension.yaml · instructions] -. extends .-> FCA
    FCA --> D[(Closing tasks &<br/>posting data · read-only)]
```

**Escalation rules**

| Priority | Rule |
|---|---|
| **P1 – Critical Posting Error** | Posting error on a closing document above €250,000 |
| **P2 – Deadline at Risk** | Incomplete task with fewer than 6 hours to the period-end deadline |
| **P3 – Blocking Delay** | Overdue task blocking at least one downstream dependency |

The output is one consolidated summary ordered P1 → P2 → P3, with a reference, reason and recommended next step for each item. An item that breaks several rules lists all of them.

**Design decisions**

- **Instruction extension point only.** The rules need only data the assistant already reads, so no new MCP tools or hooks were needed.
- **Advisory and read-only.** The extension never posts, completes, approves or reschedules.
- **Observable.** Milestones M1–M4: scan triggered, rules evaluated, items classified, summary delivered.

📁 [agents/02-financial-closing-escalation-extension](agents/02-financial-closing-escalation-extension) · the whole extension is in [extension.yaml](agents/02-financial-closing-escalation-extension/assets/financial-closing-escalation-agent-extension/extension.yaml).

---

## Lessons learned

See [docs/lessons-learned.md](docs/lessons-learned.md). In short:

1. **Start from intent, not code.** A clear business outcome produced a better PRD, spec and agent.
2. **Build or extend?** Build new only when no standard agent fits.
3. **Put guardrails in the tool surface, not only the prompt.**
4. **Give every agent a measurable business target** and log it from day one.

---

## Repository layout

```
agents/
├── 01-customer-billing-review-agent/
│   ├── intent.md                        # business intent
│   ├── product-requirements-document.md # PRD (REQ-01 … REQ-06)
│   ├── specification/                   # generated technical spec
│   ├── solution.yaml                    # solution = agent + 2 MCP servers
│   └── assets/
│       ├── customer-billing-review-agent/       # Python A2A agent, skill, tests
│       ├── sap-s4-ce-billingdocument-0001-mcp-server/
│       └── sap-s4-contractaccount-0001-mcp-server/
└── 02-financial-closing-escalation-extension/
    ├── intent.md
    ├── product-requirements-document.md
    ├── specification/
    ├── solution.yaml
    └── assets/financial-closing-escalation-agent-extension/extension.yaml
docs/
├── lessons-learned.md
└── images/
```

## Notes

- The solutions were generated in SAP Joule Studio from natural-language intents, then reviewed and tested. The agent scaffold comes from Joule Studio's agent template.
- The agents run on SAP's managed runtime. They need SAP Generative AI Hub, an SAP AI Core destination and S/4HANA access, so they can't run standalone from this repo. The unit tests use mocks.
- SAP's OData API specifications (EDMX) are not included; they are available on the [SAP Business Accelerator Hub](https://api.sap.com).

---

**Fabio Pettian** · Senior AI & Cloud Engineer · [LinkedIn](https://www.linkedin.com/in/fabiopettian-ai) · [Medium](https://medium.com/@fabio.pettian) · [YouTube](https://youtube.com/@AI1stClass)
