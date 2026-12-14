import json
from unittest.mock import patch

import pytest
from ollama import ChatResponse, Message

from src.financial_assistant.llm import (
    ask,
    call_model,
    execute_tool,
    get_available_tools,
)


def test_get_available_tools():
    tools = get_available_tools(client_id=1)

    assert set(tools) == {
        "get_balance",
        "get_transactions",
        "get_cash_flows",
        "get_positions",
        "get_portfolio_value",
        "get_largest_transaction",
    }

    assert all(callable(tool) for tool in tools.values())


def test_call_model():
    messages = [{"role": "user", "content": "Quel est mon solde ?"}]
    tools = get_available_tools(client_id=1)

    with patch("src.financial_assistant.llm.ollama.chat") as mock_chat:
        response = call_model("qwen3:4b", messages, tools)

        mock_chat.assert_called_once_with(
            model="qwen3:4b",
            messages=messages,
            tools=list(tools.values()),
        )

        assert response == mock_chat.return_value


def test_execute_tool():
    def get_balance():
        return {"balance_cents": 150000}

    tools = {"get_balance": get_balance}

    tool_call = Message.ToolCall(function={"name": "get_balance", "arguments": {}})

    result = execute_tool(tool_call, tools)

    assert result["role"] == "tool"
    assert result["tool_name"] == "get_balance"
    assert json.loads(result["content"]) == {"balance_cents": 150000}


def test_execute_unknown_tool():
    tool_call = Message.ToolCall(function={"name": "delete_database", "arguments": {}})

    with pytest.raises(ValueError):
        execute_tool(tool_call, {})


def test_execute_tool_invalid_arguments():
    def get_balance():
        return {"balance_cents": 150000}

    tools = {"get_balance": get_balance}

    tool_call = Message.ToolCall(
        function={
            "name": "get_balance",
            "arguments": {"client_id": 2},
        }
    )

    with pytest.raises(TypeError):
        execute_tool(tool_call, tools)


def test_ask_direct_response():
    response = ChatResponse(
        message=Message(
            role="assistant",
            content="Bonjour, comment puis-je vous aider ?",
        )
    )

    with patch("src.financial_assistant.llm.call_model") as mock_model:
        mock_model.return_value = response

        result = ask("Bonjour", client_id=1)

        assert result == "Bonjour, comment puis-je vous aider ?"
        assert mock_model.call_count == 1


def test_ask_with_tool():
    first_response = ChatResponse(
        message=Message(
            role="assistant",
            tool_calls=[
                Message.ToolCall(
                    function={
                        "name": "get_balance",
                        "arguments": {},
                    }
                )
            ],
        )
    )

    final_response = ChatResponse(
        message=Message(
            role="assistant",
            content="Votre solde est de 1 500 euros.",
        )
    )

    with (
        patch("src.financial_assistant.llm.call_model") as mock_model,
        patch("src.financial_assistant.llm.execute_tool") as mock_tool,
    ):
        mock_model.side_effect = [first_response, final_response]

        mock_tool.return_value = {
            "role": "tool",
            "tool_name": "get_balance",
            "content": '{"balance_cents": 150000}',
        }

        result = ask("Quel est mon solde ?", client_id=1)

        assert result == "Votre solde est de 1 500 euros."
        assert mock_model.call_count == 2
        mock_tool.assert_called_once()


def test_ask_max_iterations():
    response = ChatResponse(
        message=Message(
            role="assistant",
            tool_calls=[
                Message.ToolCall(
                    function={
                        "name": "get_balance",
                        "arguments": {},
                    }
                )
            ],
        )
    )

    with (
        patch("src.financial_assistant.llm.call_model") as mock_model,
        patch("src.financial_assistant.llm.execute_tool") as mock_tool,
    ):
        mock_model.return_value = response

        mock_tool.return_value = {
            "role": "tool",
            "tool_name": "get_balance",
            "content": "{}",
        }

        with pytest.raises(RuntimeError):
            ask("Quel est mon solde ?", client_id=1, max_iterations=3)

        assert mock_model.call_count == 3
