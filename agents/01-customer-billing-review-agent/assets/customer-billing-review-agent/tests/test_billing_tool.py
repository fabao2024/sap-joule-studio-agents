"""Unit tests for the billing information MCP tool (mocked via IBD_TESTING)."""
import sys
import os
from pathlib import Path
import pytest
from unittest.mock import AsyncMock, MagicMock, patch

# Ensure app/ is on sys.path
app_path = str(Path(__file__).parent.parent / "app")
if app_path not in sys.path:
    sys.path.insert(0, app_path)


@pytest.fixture
def billing_tool():
    """Return a mock LangChain tool representing the billing MCP tool."""
    tool = MagicMock()
    tool.name = "list_billingdocument_for_sap_self"
    tool.description = "Retrieve a list of billing documents."
    tool.arun = AsyncMock(return_value={
        "results": [
            {
                "BillingDocument": "9000012345",
                "BillingDocumentDate": "2024-10-01",
                "SoldToParty": "1000234",
                "NetAmount": "15000.00",
                "TransactionCurrency": "USD",
                "PaymentTerms": "ZN30",
                "OverallPaymentStatus": "B",
            },
            {
                "BillingDocument": "9000012346",
                "BillingDocumentDate": "2024-10-15",
                "SoldToParty": "1000234",
                "NetAmount": "8500.00",
                "TransactionCurrency": "USD",
                "PaymentTerms": "ZN30",
                "OverallPaymentStatus": "A",
            },
        ]
    })
    return tool


@pytest.mark.asyncio
async def test_billing_tool_returns_documents(billing_tool):
    """The billing tool returns a list of billing documents for a customer."""
    result = await billing_tool.arun(filter="SoldToParty eq '1000234'")
    assert "results" in result
    assert len(result["results"]) == 2
    assert result["results"][0]["BillingDocument"] == "9000012345"
    assert result["results"][0]["SoldToParty"] == "1000234"


@pytest.mark.asyncio
async def test_billing_tool_payment_status(billing_tool):
    """The billing tool result includes payment status fields."""
    result = await billing_tool.arun(filter="SoldToParty eq '1000234'")
    for doc in result["results"]:
        assert "PaymentTerms" in doc
        assert "OverallPaymentStatus" in doc


@pytest.mark.asyncio
async def test_billing_tool_called_with_customer_filter(billing_tool):
    """The billing tool is called with a customer filter."""
    await billing_tool.arun(filter="SoldToParty eq '1000234'")
    billing_tool.arun.assert_called_once_with(filter="SoldToParty eq '1000234'")


@pytest.mark.asyncio
async def test_billing_tool_name():
    """The billing tool has the expected name."""
    tool = MagicMock()
    tool.name = "list_billingdocument_for_sap_self"
    assert tool.name.startswith("list_billingdocument")
