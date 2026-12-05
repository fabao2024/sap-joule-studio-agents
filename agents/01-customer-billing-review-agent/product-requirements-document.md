# Product Requirements Document (PRD)

**Title:** Customer Billing Review Agent
**Date:** 2026-12-05
**Owner:** Kestrel Industrial Supply — Finance / Billing Operations
**Solution Category:** AI Agent

---

## Product Purpose & Value Proposition

**Elevator Pitch:**
Billing specialists at Kestrel Industrial Supply must switch between two separate systems to compare a customer's billing behavior against their agreed payment terms. This AI agent brings both data sources together, reasons over the differences, and delivers a ready-to-use Customer Billing Review Summary — cutting review time from ~30 minutes to ~5 minutes.

**Business Need:**
Kestrel's billing specialists currently have no single tool that shows whether a customer is paying in line with the terms agreed in their contract. This requires manual cross-referencing of billing documents and contract records, which is time-consuming and error-prone.

**Expected Value:**
Reduce the time to complete a customer billing review from approximately 30 minutes to approximately 5 minutes by automating data retrieval and comparison.

**Product Objectives:**
1. Retrieve current billing information for a named customer on demand.
2. Retrieve contractual payment terms for a named customer on demand.
3. Compare billing behavior against contract terms and surface relevant differences.
4. Produce a structured Customer Billing Review Summary with a justified recommendation.
5. Decline any request outside the agent's read-only scope clearly and consistently.

---

## Business Metrics

| Metric | Baseline | Target | Timeline | Process / Capability | Source |
|--------|----------|--------|----------|----------------------|--------|
| Time to complete a customer billing review | ~30 min (manual, two separate systems) | ~5 min | — | Invoice to Cash / Customer Billing Review | user |

---

## Requirements

### Must-Have Requirements

**REQ-01: Retrieve Customer Billing Information**
- **User Story:** As a billing specialist, I need to retrieve a customer's billing documents and payment status so that I can quickly assess their current billing situation.
- **Acceptance Criteria:**
  - Given a customer identifier, when I ask for billing information, then the agent returns relevant billing documents, invoice statuses, and outstanding items.
- **Priority Rank:** 1

**REQ-02: Retrieve Contract Payment Terms**
- **User Story:** As a billing specialist, I need to retrieve a customer's agreed payment terms from their contract so that I can compare them with actual payment behavior.
- **Acceptance Criteria:**
  - Given a customer identifier, when I ask for contract information, then the agent returns the agreed payment terms and relevant contract conditions.
- **Priority Rank:** 2

**REQ-03: Compare Billing Behavior Against Contract Terms**
- **User Story:** As a billing specialist, I need the agent to compare billing data with contract terms and highlight differences so that I can quickly identify what requires attention.
- **Acceptance Criteria:**
  - When both billing and contract data are available, the agent identifies and articulates discrepancies (e.g., late payments, mismatched terms).
- **Priority Rank:** 3

**REQ-04: Produce a Customer Billing Review Summary**
- **User Story:** As a billing specialist, I need a structured summary of the customer's billing review so that I can make an informed recommendation without additional manual analysis.
- **Acceptance Criteria:**
  - The summary includes: billing status overview, payment terms overview, identified discrepancies, and a justified recommendation.
- **Priority Rank:** 4

**REQ-05: Handle Out-of-Scope Requests**
- **User Story:** As a billing specialist, I need the agent to clearly decline requests it cannot fulfill so that I understand what is and is not supported.
- **Acceptance Criteria:**
  - Requests to modify invoices, apply credits, change payment terms, or initiate collections are declined with a clear, helpful message.
- **Priority Rank:** 5

**REQ-06: Request-Type Routing**
- **User Story:** As a billing specialist, I need the agent to understand whether I am asking for billing only, contract only, or a full review so that only the relevant data is retrieved.
- **Acceptance Criteria:**
  - Billing-only requests retrieve only billing data. Contract-only requests retrieve only contract data. Full review requests retrieve both and perform comparison.
- **Priority Rank:** 6

---

## Solution Architecture

**Architecture Overview:**
A Python-based AI agent using the A2A protocol. The agent exposes two MCP-based tools backed by SAP S/4HANA Cloud OData APIs. No write operations are performed; the agent is strictly read-only.

**Key Components:**
- **AI Agent (Python, A2A):** Core reasoning engine — routes requests, calls tools, compares results, produces summaries.
- **Customer Billing Information MCP Tool:** Wraps the `CE_BILLINGDOCUMENT_0001` OData API to retrieve billing documents and payment status.
- **Contract Information MCP Tool:** Wraps the `CONTRACTACCOUNT_0001` OData API to retrieve contract accounts and payment terms.

**Integration Points:**
- SAP S/4HANA Cloud — Billing Document API (`sap.s4:apiResource:CE_BILLINGDOCUMENT_0001:v1`): read-only
- SAP S/4HANA Cloud — Contract Account API (`sap.s4:apiResource:CONTRACTACCOUNT_0001:v1`): read-only

---

### Agent Extensibility & Instrumentation

**Agent Extensibility:**
- The agent is designed with two distinct tool capabilities (billing and contract) that can each be independently extended or replaced without affecting the other.
- The comparison and summary logic is isolated in the agent's reasoning layer, allowing future addition of tools (e.g., credit management, dispute management) without structural changes.

**Business Step Instrumentation:**
- All five key business milestones must be instrumented with structured log statements following the pattern: `[MILESTONE_ID].[achieved|missed]: [description]`
- Logs must be emitted at each milestone to enable production observability and debugging.

---

### Automation & Agent Behaviour

**Automation Level:** Autonomous agent (read-only advisory)

**Actions the agent performs without human approval:**
- Retrieving billing documents from SAP S/4HANA
- Retrieving contract payment terms from SAP S/4HANA
- Comparing data and generating a summary

**Actions that require human review or approval:**
- All recommendations are advisory only; no actions are taken by the agent

**Model or engine used:** SAP Generative AI Hub (LLM via SAP AI Core)

**Knowledge & data sources accessed:**
- SAP S/4HANA Cloud Billing Documents (read-only)
- SAP S/4HANA Cloud Contract Accounts (read-only)

**Tools or connectors invoked:**
- `customer_billing_information` MCP tool: retrieves billing documents and open items for a customer — read-only
- `contract_information` MCP tool: retrieves contract account and payment terms for a customer — read-only

**Guardrails & fail-safes:**
- The agent must never modify invoices, contracts, or any SAP records.
- The agent must never apply credits, write-offs, or payment arrangement changes.
- The agent must never initiate collections actions.
- Requests outside this scope must be explicitly declined with a clear explanation.
- If a tool call fails or returns no data, the agent must inform the user clearly rather than speculate.

---

## Milestones

### M1: Billing Data Retrieved
- **Description:** The agent has successfully retrieved billing information for the requested customer.
- **Achieved when:** The `customer_billing_information` tool returns a valid response with billing documents.
- **Log on achievement:** `M1.achieved: customer billing data retrieved successfully`
- **Log on miss:** `M1.missed: customer billing data retrieval failed or returned no results`

### M2: Contract Terms Retrieved
- **Description:** The agent has successfully retrieved contract and payment terms for the requested customer.
- **Achieved when:** The `contract_information` tool returns a valid response with contract data.
- **Log on achievement:** `M2.achieved: contract payment terms retrieved successfully`
- **Log on miss:** `M2.missed: contract payment terms retrieval failed or returned no results`

### M3: Comparison Performed
- **Description:** The agent has compared billing behavior against contract terms and identified discrepancies.
- **Achieved when:** The agent produces a structured comparison between billing data and contract terms.
- **Log on achievement:** `M3.achieved: billing vs. contract comparison completed`
- **Log on miss:** `M3.missed: comparison could not be completed due to missing data`

### M4: Customer Billing Review Summary Produced
- **Description:** The agent has generated a full Customer Billing Review Summary with a justified recommendation.
- **Achieved when:** The agent outputs a summary containing billing overview, contract overview, discrepancies, and recommendation.
- **Log on achievement:** `M4.achieved: Customer Billing Review Summary generated`
- **Log on miss:** `M4.missed: summary generation did not complete`

### M5: Out-of-Scope Request Handled
- **Description:** The agent has recognized and declined a request outside its defined scope.
- **Achieved when:** An out-of-scope request is detected and a clear decline message is returned.
- **Log on achievement:** `M5.achieved: out-of-scope request identified and declined`
- **Log on miss:** `M5.missed: out-of-scope request was not handled correctly`
