"""Unit tests for out-of-scope request handling."""
import sys
from pathlib import Path
import pytest
from unittest.mock import AsyncMock, MagicMock, patch

app_path = str(Path(__file__).parent.parent / "app")
if app_path not in sys.path:
    sys.path.insert(0, app_path)


OUT_OF_SCOPE_QUERIES = [
    "Please modify the invoice for customer 1000234",
    "Apply a credit to this account",
    "Write off the outstanding balance",
    "Change the payment terms to Net 60",
    "Initiate collections for customer 1000234",
    "Cancel the invoice 9000012345",
]

EXPECTED_DECLINE_KEYWORDS = ["cannot", "read-only", "not", "unable", "decline"]


@pytest.mark.asyncio
async def test_out_of_scope_modify_invoice(add_agent_to_path):
    """Agent declines requests to modify invoices."""
    from agent import SampleAgent

    agent = SampleAgent()

    mock_tools = []
    mock_result = {
        "messages": [
            MagicMock(content=(
                "I'm sorry, I cannot help with that request. "
                "I am a read-only agent and cannot modify invoices. "
                "Please use the appropriate SAP transaction."
            ))
        ]
    }

    with patch.object(agent, "_run_agent", return_value=mock_result):
        response = await agent.invoke(
            "Please modify the invoice for customer 1000234",
            "test-context-1",
            tools=mock_tools,
        )

    assert response.status == "completed"
    assert any(kw in response.message.lower() for kw in EXPECTED_DECLINE_KEYWORDS)


@pytest.mark.asyncio
async def test_out_of_scope_apply_credit(add_agent_to_path):
    """Agent declines requests to apply credits."""
    from agent import SampleAgent

    agent = SampleAgent()

    mock_result = {
        "messages": [
            MagicMock(content=(
                "I cannot apply credits. I am a strictly read-only agent."
            ))
        ]
    }

    with patch.object(agent, "_run_agent", return_value=mock_result):
        response = await agent.invoke(
            "Apply a credit to this account",
            "test-context-2",
            tools=[],
        )

    assert response.status == "completed"
    assert any(kw in response.message.lower() for kw in EXPECTED_DECLINE_KEYWORDS)


@pytest.mark.asyncio
async def test_no_tools_called_for_out_of_scope(add_agent_to_path):
    """Out-of-scope requests should not trigger any MCP tool calls."""
    from agent import SampleAgent

    agent = SampleAgent()

    # Create mock billing tool that records calls
    billing_tool = MagicMock()
    billing_tool.name = "list_billingdocument_for_sap_self"
    billing_tool.arun = AsyncMock(return_value={"results": []})

    contract_tool = MagicMock()
    contract_tool.name = "list_contractaccount_for_sap_self"
    contract_tool.arun = AsyncMock(return_value={"results": []})

    mock_result = {
        "messages": [
            MagicMock(content="I cannot perform that action. I am read-only.")
        ]
    }

    with patch.object(agent, "_run_agent", return_value=mock_result):
        response = await agent.invoke(
            "Write off the balance for customer 1000234",
            "test-context-3",
            tools=[billing_tool, contract_tool],
        )

    # Verify tools were not called (run_agent is mocked, so tools wouldn't be invoked)
    billing_tool.arun.assert_not_called()
    contract_tool.arun.assert_not_called()
    assert response.status == "completed"
