"""Integration tests for the Customer Billing Review Agent."""
import sys
from pathlib import Path
import pytest
from unittest.mock import AsyncMock, MagicMock, patch

app_path = str(Path(__file__).parent.parent / "app")
if app_path not in sys.path:
    sys.path.insert(0, app_path)


FULL_REVIEW_RESPONSE = """
**Customer Billing Review Summary**

**Customer:** 1000234 (Kestrel Industrial Supply Customer A)
**Review Date:** 2026-12-05

**Billing Status Overview:**
- Total open invoices: 2 ($25,500.00 USD)
- Overdue invoices: 1 (Invoice 9000012345, due 2024-11-01, overdue by 15 days)
- Recently paid invoices: 1 (Invoice 9000012346, paid on time)

**Contract Payment Terms:**
- Agreed payment terms: Net 30 (ZN30)
- Payment method: Bank transfer
- Credit limit: $50,000.00 USD

**Identified Discrepancies:**
- Invoice 9000012345 is 15 days overdue (due 2024-11-01, payment status: B - partial)
- Customer appears to be paying approximately 10-15 days late on average

**Recommendation:**
Customer is consistently paying late against Net-30 terms. 
Recommend follow-up contact and review of credit terms at next renewal.
"""


@pytest.fixture
def mock_billing_tool():
    tool = MagicMock()
    tool.name = "list_billingdocument_for_sap_self"
    tool.arun = AsyncMock(return_value={
        "results": [
            {"BillingDocument": "9000012345", "SoldToParty": "1000234",
             "NetAmount": "15000.00", "PaymentTerms": "ZN30", "OverallPaymentStatus": "B"},
            {"BillingDocument": "9000012346", "SoldToParty": "1000234",
             "NetAmount": "8500.00", "PaymentTerms": "ZN30", "OverallPaymentStatus": "A"},
        ]
    })
    return tool


@pytest.fixture
def mock_contract_tool():
    tool = MagicMock()
    tool.name = "list_contractaccount_for_sap_self"
    tool.arun = AsyncMock(return_value={
        "results": [
            {"ContractAccount": "CA-000456", "BusinessPartner": "1000234",
             "PaymentTerms": "ZN30", "CreditLimit": "50000.00"}
        ]
    })
    return tool


@pytest.mark.asyncio
async def test_full_review_produces_summary(add_agent_to_path, mock_billing_tool, mock_contract_tool):
    """Full review request produces a Customer Billing Review Summary."""
    from agent import SampleAgent

    agent = SampleAgent()

    mock_result = {"messages": [MagicMock(content=FULL_REVIEW_RESPONSE)]}

    with patch.object(agent, "_run_agent", return_value=mock_result):
        response = await agent.invoke(
            "Give me a full billing review for customer 1000234",
            "integration-test-1",
            tools=[mock_billing_tool, mock_contract_tool],
        )

    assert response.status == "completed"
    assert "recommendation" in response.message.lower()
    assert "1000234" in response.message


@pytest.mark.asyncio
async def test_billing_only_request(add_agent_to_path, mock_billing_tool, mock_contract_tool):
    """Billing-only request returns billing information."""
    from agent import SampleAgent

    agent = SampleAgent()

    billing_response = """
**Billing Status for Customer 1000234:**
- Invoice 9000012345: $15,000.00 — Partial payment, due 2024-11-01
- Invoice 9000012346: $8,500.00 — Open, due 2024-11-15
"""

    mock_result = {"messages": [MagicMock(content=billing_response)]}

    with patch.object(agent, "_run_agent", return_value=mock_result):
        response = await agent.invoke(
            "Show me the billing status for customer 1000234",
            "integration-test-2",
            tools=[mock_billing_tool, mock_contract_tool],
        )

    assert response.status == "completed"
    assert "1000234" in response.message or "billing" in response.message.lower()


@pytest.mark.asyncio
async def test_contract_only_request(add_agent_to_path, mock_billing_tool, mock_contract_tool):
    """Contract-only request returns contract payment terms."""
    from agent import SampleAgent

    agent = SampleAgent()

    contract_response = """
**Contract Account for Customer 1000234:**
- Contract Account: CA-000456
- Agreed Payment Terms: Net 30 (ZN30)
- Credit Limit: $50,000.00 USD
- Payment Method: Bank transfer
"""

    mock_result = {"messages": [MagicMock(content=contract_response)]}

    with patch.object(agent, "_run_agent", return_value=mock_result):
        response = await agent.invoke(
            "What are the payment terms for customer 1000234?",
            "integration-test-3",
            tools=[mock_billing_tool, mock_contract_tool],
        )

    assert response.status == "completed"
    assert response.message  # non-empty response


@pytest.mark.asyncio
async def test_agent_returns_completed_status(add_agent_to_path, mock_billing_tool):
    """Agent always returns a completed status for valid requests."""
    from agent import SampleAgent

    agent = SampleAgent()

    mock_result = {"messages": [MagicMock(content="Here is the billing summary...")]}

    with patch.object(agent, "_run_agent", return_value=mock_result):
        response = await agent.invoke(
            "Show me billing data for customer 1000234",
            "integration-test-4",
            tools=[mock_billing_tool],
        )

    assert response.status == "completed"
    assert response.message != ""


@pytest.mark.asyncio
async def test_agent_handles_no_tools_gracefully(add_agent_to_path):
    """Agent responds gracefully when no tools are available."""
    from agent import SampleAgent

    agent = SampleAgent()

    mock_result = {
        "messages": [
            MagicMock(content="Tools are temporarily unavailable. Please try again later.")
        ]
    }

    with patch.object(agent, "_run_agent", return_value=mock_result):
        response = await agent.invoke(
            "Show me billing data for customer 1000234",
            "integration-test-5",
            tools=[],
        )

    assert response.status == "completed"
    assert response.message
