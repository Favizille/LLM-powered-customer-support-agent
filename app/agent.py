
# app/agent.py

import json

from app.llm import client, model
from app.tools import get_order_status


# 1. Describe the tools available to the LLM
tools = [
    {
        "type": "function",
        "function": {
            "name": "get_order_status",
            "description": (
                "Retrieve the current status of a customer's "
                "meal delivery or laundry order using its order ID."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "order_id": {
                        "type": "string",
                        "description": "The customer's order ID."
                    }
                },
                "required": ["order_id"],
                "additionalProperties": False
            },
            "strict": True
        }
    }
]


# 2. Map tool names to actual Python functions
available_functions = {
    "get_order_status": get_order_status
}


def run_agent(user_message: str) -> str:

    messages = [
        {
            "role": "system",
            "content": """
            You are a customer support assistant.

            Use get_order_status when a customer asks about
            a specific order and provides its order ID.

            Never invent order information.

            Only report information returned by the tool.
            If an order is not found, explain that clearly.

            Do not claim to have performed actions that
            your available tools cannot perform.
            """
        },
        {
            "role": "user",
            "content": user_message
        }
    ]

    # 3. Send the message and tool definitions to the LLM
    response = client.chat.completions.create(
        model=model,
        messages=messages,
        tools=tools,
        tool_choice="auto"
    )

    assistant_message = response.choices[0].message

    # 4. Check whether the LLM requested a tool
    if assistant_message.tool_calls:

        messages.append(assistant_message)

        for tool_call in assistant_message.tool_calls:

            function_name = tool_call.function.name

            arguments = json.loads(
                tool_call.function.arguments
            )

            # 5. Execute only functions registered in our allowlist
            function_to_call = available_functions.get(
                function_name
            )

            if function_to_call is None:
                result = {"success": False, "error": "Unknown tool."}
            else:
                result = function_to_call(**arguments)

            # 6. Send the tool result back to the LLM
            messages.append({
                "role": "tool",
                "tool_call_id": tool_call.id,
                "content": json.dumps(result)
            })

        # 7. Ask the LLM to generate a final response
        final_response = client.chat.completions.create(
            model=model,
            messages=messages
        )

        return (
            final_response.choices[0].message.content or ""
        )

    # No tool was requested
    return assistant_message.content or ""


if __name__ == "__main__":

    question =  "Hello, how can you help me?"

    answer = run_agent(question)

    print("\nCUSTOMER QUESTION:")
    print(question)

    print("\nASSISTANT RESPONSE:")
    print(answer)
