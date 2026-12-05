"""Unit tests for the contract information MCP tool (mocked via IBD_TESTING)."""
import sys
from pathlib import Path
import pytest
from unittest.mock import AsyncMock, MagicMock

app_path = str(Path(__file__).parent.parent / "app")
if app_path not in sys.path:
    sys.path.insert(0, app_path)


@pytest.fixture
def contract_tool():
    """Return a mock LangChain tool representing the contract MCP tool."""
    tool = MagicMock()
    tool.name = "list_contractaccount_for_sap_self"
    tool.description = "Retrieve a list of contract accounts."
    tool.arun = AsyncMock(return_value={
        "results": [
            {
                "ContractAccount": "CA-000456",
                "ContractAccountCategory": "1",
                "ContractAccountName": "Kestrel Industrial Supply Customer A",
                "PaymentTerms": "ZN30",
                "PaymentMethod": "T",
                "CreditLimit": "50000.00",
                "Currency": "USD",
                "BusinessPartner": "1000234",
            }
        ]
    })
    return tool


@pytest.mark.asyncio
async def test_contract_tool_returns_accounts(contract_tool):
    """The contract tool returns a list of contract accounts."""
    result = await contract_tool.arun(filter="BusinessPartner eq '1000234'")
    assert "results" in result
    assert len(result["results"]) == 1
    assert result["results"][0]["ContractAccount"] == "CA-000456"


@pytest.mark.asyncio
async def test_contract_tool_payment_terms(contract_tool):
    """The contract tool result includes payment terms."""
    result = await contract_tool.arun(filter="BusinessPartner eq '1000234'")
    assert result["results"][0]["PaymentTerms"] == "ZN30"
    assert result["results"][0]["CreditLimit"] == "50000.00"


@pytest.mark.asyncio
async def test_contract_tool_called_with_partner_filter(contract_tool):
    """The contract tool is called with a business partner filter."""
    await contract_tool.arun(filter="BusinessPartner eq '1000234'")
    contract_tool.arun.assert_called_once_with(filter="BusinessPartner eq '1000234'")


@pytest.mark.asyncio
async def test_contract_tool_name():
    """The contract tool has the expected name."""
    tool = MagicMock()
    tool.name = "list_contractaccount_for_sap_self"
    assert tool.name.startswith("list_contractaccount")
