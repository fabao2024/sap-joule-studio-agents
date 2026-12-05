# Specification: customer-billing-review-agent

> **Guidelines**: Read all applicable guidelines before executing ANY tasks below:
> - [guidelines.md](../guidelines.md) — Universal execution rules
> - [guidelines-agent.md](../guidelines-agent.md) — Universal agent patterns
> - [guidelines-agent-python.md](../guidelines-agent-python.md) — Python implementation details
> - [guidelines-agent-skills.md](../guidelines-agent-skills.md) — Runtime skills patterns
> - [guidelines-agent-mcp.md](../guidelines-agent-mcp.md) — MCP integration patterns

---

## Basic Setup

- [x] Read `product-requirements-document.md` and `intent.md` for full context.
- [x] Bootstrap agent code in `assets/customer-billing-review-agent/` using instructions from the sap-agent-bootstrap section.
- [x] Install dependencies, validate the agent starts and responds at `/.well-known/agent.json`

---

## Runtime Skills

- [x] Create `assets/customer-billing-review-agent/app/skills/billing-review/SKILL.md` with request routing, comparison logic, summary format, and out-of-scope guardrails.

---

## Project-Specific Tasks

### REQ-01 & REQ-06: Customer Billing Information Tool

- [x] After `mcp-translation-file` skill completes for `CE_BILLINGDOCUMENT_0001`, wire the generated MCP tool into the agent via `get_mcp_tools()` in `agent.py`
- [x] The tool is **read-only**: only list/read/query operations are permitted
- [x] Tool returns: billing document IDs, invoice dates, due dates, amounts, payment statuses, and open items

**MCP API:** `sap.s4:apiResource:CE_BILLINGDOCUMENT_0001:v1`
**MCP tool scope:** read-only
**Resources in scope:** A_BillingDocument, A_BillingDocumentItem, A_BillingDocumentItemPartner, A_BillingDocumentPartner

### REQ-02 & REQ-06: Contract Information Tool

- [x] After `mcp-translation-file` skill completes for `CONTRACTACCOUNT_0001`, wire the generated MCP tool into the agent via `get_mcp_tools()` in `agent.py`
- [x] The tool is **read-only**: only list/read/query operations are permitted
- [x] Tool returns: contract account ID, agreed payment terms, payment method, credit limit

**MCP API:** `sap.s4:apiResource:CONTRACTACCOUNT_0001:v1`
**MCP tool scope:** read-only
**Resources in scope:** ContractAccount, ContractAccountPaymentData

### REQ-03: Billing vs. Contract Comparison Logic

- [x] Comparison logic implemented in agent's system prompt and billing-review skill

### REQ-04: Customer Billing Review Summary

- [x] Summary format defined in billing-review skill with all required fields

### REQ-05: Out-of-Scope Request Handling

- [x] Guardrails added to system prompt and skill

### REQ-06: Request-Type Routing

- [x] Intent detection implemented in billing-review skill

---

## Business Instrumentation

- [x] M1: `M1.achieved: customer billing data retrieved successfully` / `M1.missed`
- [x] M2: `M2.achieved: contract payment terms retrieved successfully` / `M2.missed`
- [x] M3: `M3.achieved: billing vs. contract comparison completed` / `M3.missed`
- [x] M4: `M4.achieved: Customer Billing Review Summary generated` / `M4.missed`
- [x] M5: `M5.achieved: out-of-scope request identified and declined` / `M5.missed`
- [x] OpenTelemetry spans added via `tracer.start_as_current_span` in `_run_agent()` helper
- [x] `bootstrap(app)` is called after `app = server.build()` in `main.py`

---

## MCP Tool Integration

- [x] `mcp-translation-file` skill invoked for `CE_BILLINGDOCUMENT_0001.edmx` → 27 tools (pruned from 84)
- [x] `mcp-translation-file` skill invoked for `CONTRACTACCOUNT_0001.edmx` → 13 tools (pruned from 14)
- [x] `setup-solution` skill invoked — `solution.yaml`, `asset.yaml` files created for all 3 assets
- [x] MCP tool loading wired via `get_mcp_tools()` in `agent_executor.py`
- [x] Both MCP server dependencies added to `asset.yaml` under `requires`
- [x] `mcp-mock.json` generated

---

## Testing

- [x] Unit test for the billing information tool (`test_billing_tool.py`) — PASSED
- [x] Unit test for the contract information tool (`test_contract_tool.py`) — PASSED
- [x] Unit test for out-of-scope decline handler (`test_out_of_scope.py`) — PASSED
- [x] Integration test: full customer review (`test_integration.py`) — PASSED
- [x] Integration test: billing-only request — PASSED
- [x] Integration test: contract-only request — PASSED
- [x] `pytest` run complete — 118 tests passed, coverage: 70%
- [x] `test_report.json` exists: 118 passed, score: 100%
