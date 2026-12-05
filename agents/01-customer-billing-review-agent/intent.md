# Customer Billing Review Agent

Kestrel Industrial Supply — AI Agent for Billing Specialists

## Business challenge

Billing specialists at Kestrel Industrial Supply need to review whether a customer's current payment behavior matches their agreed payment terms. Today, billing data and contract information must be checked in separate systems. Kestrel wants a read-only AI agent that retrieves and compares this information, highlights differences requiring attention, and produces a Customer Billing Review Summary with a justified recommendation.

The agent must handle four request types:
- **Billing-only**: retrieve billing information only
- **Contract-only**: retrieve contract/payment terms information only
- **Full review**: retrieve both, compare, and produce a summary with recommendation
- **Out-of-scope**: decline clearly

The agent must remain strictly read-only — no modifications to invoices or contracts, no credits, write-offs, payment arrangement changes, or collections actions.

## Business Goals & Success Criteria

| Metric | Baseline | Target | Timeline | Process / Capability | Source |
|--------|----------|--------|----------|----------------------|--------|
| Time to complete a customer billing review | ~30 min (manual, two separate systems) | ~5 min | — | Invoice to Cash / Customer Billing Review | user |

## Key Milestones

| Milestone | Condition |
|-----------|-----------|
| 1. Billing data retrieved | Agent successfully queries and returns customer billing documents and open items |
| 2. Contract terms retrieved | Agent successfully queries and returns contractual payment terms for the customer |
| 3. Comparison performed | Agent identifies and articulates relevant differences between billing behavior and contract terms |
| 4. Summary generated | Agent produces a structured Customer Billing Review Summary with a justified recommendation |
| 5. Out-of-scope handled | Agent clearly declines requests outside its defined read-only scope |

## Business Architecture (RBA)

### End-to-End Process

Lead to Cash (Invoice to Cash)

### Process Hierarchy

```
Lead to Cash (E2E)
└── Invoice to Cash (Phase)
    └── Process Accounts Receivables and Collect Payment (BPS-366)
        └── Review customer payment behavior vs. agreed terms
        └── Compare billing documents against contract payment conditions
        └── Identify discrepancies and produce billing review summary
```

### Summary

The billing review challenge maps to the Invoice to Cash phase of Lead to Cash, specifically the sub-process of processing accounts receivables and collecting payment. The agent introduces AI-driven comparison and advisory reasoning at the point where billing specialists must assess customer payment compliance.

## Fit Gap Analysis

| Requirement (business) | Standard asset(s) found | API ORD ID | MCP Server ORD ID | MCP Server Version | Webhook API ORD ID | Gap? | Notes / assumptions |
| ---------------------- | ----------------------- | ---------- | ----------------- | ------------------ | ------------------ | ---- | ------------------- |
| Retrieve customer billing documents and open items | SAP S/4HANA Cloud — Open Item Management (FI-AR), Collections Management | `sap.s4:apiResource:CE_BILLINGDOCUMENT_0001:v1` | — | — | — | Yes | No prebuilt MCP server; MCP translation file must be generated |
| Retrieve contract / payment terms per customer | SAP S/4HANA Cloud — Contract Account (FI-CA) | `sap.s4:apiResource:CONTRACTACCOUNT_0001:v1` | — | — | — | Yes | No prebuilt MCP server; MCP translation file must be generated |
| Compare billing behavior vs. contract terms and highlight differences | AI reasoning layer | — | — | — | — | Yes | Requires AI agent reasoning; no standard SAP tool covers this |
| Produce Customer Billing Review Summary with recommendation | AI agent output | — | — | — | — | Yes | Custom agent behavior |
| Decline out-of-scope requests | Agent guardrails / system prompt | — | — | — | — | No | Handled via agent instructions |

### Key findings

- SAP S/4HANA Cloud (Public or Private Edition) is the core platform; FI-AR and FI-CA capabilities cover accounts receivable and contract account management.
- Two OData APIs are available: `CE_BILLINGDOCUMENT_0001` (billing documents) and `CONTRACTACCOUNT_0001` (contract accounts) — but neither has a prebuilt MCP server; MCP translation files must be generated for both.
- Payment Terms and Accounts Receivable Open Items REST APIs are marked unavailable in this landscape and must not be used.
- The comparison, discrepancy highlighting, and recommendation logic cannot be met by standard SAP products — it requires a custom AI agent with reasoning capability.
- The agent is strictly read-only by design, which significantly reduces integration complexity and risk.

## Recommendations

### Customer Billing Review AI Agent

#### Executive Summary

Read-only Python AI agent comparing billing data and contract terms via S/4HANA APIs.

#### Recommended Solution

Build a pro-code Python AI agent (A2A protocol) that exposes two MCP-based tools:
1. **Customer Billing Information** — calls `CE_BILLINGDOCUMENT_0001` to retrieve billing documents and payment status for a customer.
2. **Contract Information** — calls `CONTRACTACCOUNT_0001` to retrieve contractual payment terms for a customer.

The agent reasons over the results to identify discrepancies, produces a structured Customer Billing Review Summary, and handles out-of-scope requests with a clear decline message.

#### Recommended solution category

AI Agent

#### Intent fit
90%
