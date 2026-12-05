# Specification: financial-closing-escalation-agent-extension

> **Guidelines**: Read [guidelines.md](../guidelines.md) and [guidelines-agent-extension.md](../guidelines-agent-extension.md) before executing ANY tasks below. Follow all constraints described there throughout execution.

## Basic Setup

- [x] Read `product-requirements-document.md` and `intent.md` to confirm scope and rules
- [x] Confirm base agent to extend: `sap.agtcloass:agent:financial-closing-assistant:v1`

## Feature Flag Check

- [x] Invoke `create-agent-extension` execution.md Step 0 to retrieve feature flags:
  - Check `enable_agent_extension_mcp_server` (MCP tool integration)
  - Check `enable_agent_extension_n8n_hooks` (n8n hook integration)
- [x] Record results — both flags are `false`; extension uses instruction capability only

## Agent Discovery

- [x] Retrieve the extensible agent card for `sap.agtcloass:agent:financial-closing-assistant:v1`
- [x] Confirm `instructionSupported: true` on the base agent (required for this extension)
- [x] Note whether `tools.additions.enabled` and `supportedHooks` are available (record for extension.yaml scoping)

## Extension Content: Escalation Rules Instruction

- [x] Draft the custom instruction block for `extension.yaml` covering all three escalation rules:

  **Rule 1 — High-Value Posting Error (P1)**
  - Identify closing documents with posting errors where the posting amount exceeds €250,000
  - Classify as: `P1 – Critical Posting Error`
  - Each entry must include: document reference, error description, amount (€), recommended next step

  **Rule 2 — Close Deadline Proximity (P2)**
  - Identify incomplete closing tasks where fewer than 6 hours remain before the official period-end deadline
  - Classify as: `P2 – Deadline at Risk`
  - Each entry must include: task reference, time remaining (hours/minutes), responsible party, recommended next step

  **Rule 3 — Overdue Task Escalation (P3)**
  - Identify closing tasks that have passed their scheduled completion time AND are blocking at least one downstream dependency
  - Classify as: `P3 – Blocking Delay`
  - Each entry must include: task reference, overdue duration, list of blocked downstream tasks, recommended next step

- [x] Add multi-rule detection instruction: if a single item satisfies more than one rule, all applicable classifications must be listed for that item in the summary

- [x] Add output format instruction for the consolidated escalation summary:
  - Present in strict priority order: P1 → P2 → P3
  - Use clear section headers for each priority level
  - If no items exist for a priority level, omit that section or state "No issues found"
  - Include a brief summary line at the top: total number of P1 / P2 / P3 items found

- [x] Add read-only advisory enforcement instruction:
  - The extension must never post documents, complete tasks, approve entries, or modify the closing schedule
  - All recommendations are advisory only
  - If asked to perform any write operation, decline and explain the read-only constraint
  - The base Financial Closing Assistant's existing capabilities must remain fully intact

## Create Agent Extension Assets

- [x] Invoke `create-agent-extension` skill from `assets/financial-closing-escalation-agent-extension/` to generate:
  - `extension.yaml` — with `capabilityImplementations` containing the `instruction` capability only
  - `asset.yaml` — with `requires` referencing base agent `sap.agtcloass:agent:financial-closing-assistant:v1`
- [x] Verify `extension.yaml`:
  - `capabilityImplementations[].instruction` contains the full escalation rules, output format, and read-only constraints
  - No `hooks` section (flag is false)
  - No `tools` section (flag is false)
- [x] Verify `asset.yaml`:
  - `requires` has entry: `{ kind: agent, ordId: sap.agtcloass:agent:financial-closing-assistant:v1 }`
  - No MCP server or n8n workflow requires entries

## Setup Solution

- [x] Invoke `setup-solution` skill to create `solution.yaml` and register `assets/financial-closing-escalation-agent-extension/asset.yaml`
- [x] Confirm `solution.yaml` lists `./assets/financial-closing-escalation-agent-extension/asset.yaml`

## Final Validation

- [x] `assets/financial-closing-escalation-agent-extension/extension.yaml` exists and is well-formed YAML
- [x] `assets/financial-closing-escalation-agent-extension/asset.yaml` exists and is well-formed YAML
- [x] `asset.yaml` `requires` references the base agent by ordId and version
- [x] `extension.yaml` instruction contains all three escalation rules, correct priority order, multi-rule detection, and read-only enforcement
- [x] `solution.yaml` includes the asset reference
- [x] No write, post, approve, or complete operations are referenced anywhere in the extension
