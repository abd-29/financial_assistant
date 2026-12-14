import inspect
import json
from collections.abc import Callable
from typing import Any

import ollama
from ollama import ChatResponse, Message

from .tools import PortfolioTools


def get_available_tools(client_id: int) -> dict[str, Callable[..., Any]]:
    tools = PortfolioTools(client_id=client_id)

    return {
        "get_balance": tools.get_balance,
        "get_transactions": tools.get_transactions,
        "get_cash_flows": tools.get_cash_flows,
        "get_positions": tools.get_positions,
        "get_portfolio_value": tools.get_portfolio_value,
        "get_largest_transaction": tools.get_largest_transaction,
    }


def call_model(
    model: str, messages: list, available_tools: dict[str, Callable[..., Any]]
) -> ChatResponse:
    return ollama.chat(model=model, messages=messages, tools=list(available_tools.values()))


def execute_tool(
    tool_call: Message.ToolCall, available_tools: dict[str, Callable[..., Any]]
) -> dict[str, str]:
    name = tool_call.function.name
    arguments = tool_call.function.arguments

    if name not in available_tools:
        raise ValueError(f"{name} is not available")

    function = available_tools[name]
    inspect.signature(function).bind(**arguments)

    result = function(**arguments)

    return {
        "role": "tool",
        "tool_name": name,
        "content": json.dumps(result, ensure_ascii=False),
    }


def ask(question: str, client_id: int, model: str = "qwen3:4b", max_iterations: int = 5) -> str:
    available_tools = get_available_tools(client_id)

    messages: list[dict[str, str] | Message] = [
        {
            "role": "system",
            "content": (
                "Tu es un assistant financier. "
                "Utilise les outils pour obtenir les données du client. "
                "Les montants sont exprimés en centimes d'euros. "
                "Convertis-les en euros dans tes réponses. "
                "N'invente aucune donnée."
            ),
        },
        {"role": "user", "content": question},
    ]

    for _ in range(max_iterations):
        response = call_model(model, messages, available_tools)

        messages.append(response.message)

        if not response.message.tool_calls:
            if response.message.content is None:
                raise RuntimeError("Le modèle n'a retourné aucune réponse.")

            return response.message.content

        for tool_call in response.message.tool_calls:
            result = execute_tool(tool_call, available_tools)
            messages.append(result)

    raise RuntimeError("Nombre maximal d'itérations atteint.")
