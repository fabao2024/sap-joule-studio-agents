# Lessons learned

## 1. Start from intent, not code

Joule Studio turns a plain-language intent into a PRD, a specification and an implementation. The quality of everything downstream depended on how precise the intent was: request types, scope limits and success metrics written into the intent all showed up correctly in the PRD, the skill and the tests.

## 2. Build or extend?

- **Build new** when no standard agent covers the need. The billing review agent needed its own tools (two MCP servers over S/4HANA APIs) and its own routing logic.
- **Extend** when SAP already ships the agent. The closing extension is one `extension.yaml` of instructions. SAP's agent stays untouched (clean core) and keeps getting updates; the extension only needs a compatibility check after each update.

## 3. Guardrails belong in the tool surface, not only the prompt

The billing agent's prompt and skill both say it must never suggest collections actions or write-offs. In one preview run with mock data, the agent still *recommended* a collections escalation and a credit hold for a customer with invoices two years overdue.

It could not *do* any of it: the MCP servers expose read operations only, and the skill allowlist blocks everything else. That is exactly why read-only is enforced in three layers. Prompt rules shape behavior, but only the tool surface guarantees it.

Next step for a production version: an output check (or an evaluation scenario) that flags recommendations outside the allowed advisory scope.

## 4. Measure the business, not just the model

Each agent has a time-saved target in its PRD (billing review ~30 → ~5 min; closing escalation 2 h → 15 min) and milestone logs (`M1.achieved` … `M5.missed`) that map runtime behavior back to business steps. That makes it possible to measure the real effect once the agent runs on live data.

## 5. Test behavior, not just code

Beyond unit tests, the generated suite covers behavior: out-of-scope requests under user pressure, tool failures (the agent must report the error, not invent data), and follow-up questions that rely on conversation memory.
