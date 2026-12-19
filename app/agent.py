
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

def validate_tool_arguments(
    function_name: str,
    arguments: dict
) -> tuple[bool, str]:

    if function_name not in available_functions:
        return False, "Unknown tool."

    if not isinstance(arguments, dict):
        return False, "Tool arguments must be a JSON object."

    if function_name == "get_order_status":

        if set(arguments.keys()) != {"order_id"}:
            return False, "Invalid tool arguments."

        order_id = arguments["order_id"]

        if not isinstance(order_id, str):
            return False, "Order ID must be a string."

        if not order_id.strip():
            return False, "Order ID cannot be empty."

        if len(order_id) > 32:
            return False, "Order ID is too long."

    return True, ""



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

    # 1. Send the message and tool definitions to the LLM
    response = client.chat.completions.create(
        model=model,
        messages=messages,
        tools=tools,
        tool_choice="auto"
    )

    assistant_message = response.choices[0].message

    # 2. Check whether the LLM requested a tool
    if assistant_message.tool_calls:

        messages.append(assistant_message)

        for tool_call in assistant_message.tool_calls:

            function_name = tool_call.function.name

            try:
                arguments = json.loads(
                    tool_call.function.arguments
                )

                # 3. Validate the tool arguments
                is_valid, error = validate_tool_arguments(
                    function_name,
                    arguments
                )

                if not is_valid:
                    result = {
                        "success": False,
                        "error": error
                    }

                else:
                    # 4. Execute the validated tool
                    function_to_call = available_functions[function_name]
                    result = function_to_call(**arguments)

            except json.JSONDecodeError:
                result = {
                    "success": False,
                    "error": "Invalid JSON arguments."
                }

            except Exception:
                result = {
                    "success": False,
                    "error": "Tool execution failed."
                }

            # 5. Send the tool result back to the LLM
            messages.append({
                "role": "tool",
                "tool_call_id": tool_call.id,
                "content": json.dumps(result)
            })

        # 6. Ask the LLM to generate a final response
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

    questions = [
        "Where is my order 1042?",
        "Where is my order 9999?",
        "Hello, how can you help me?"
    ]

    for question in questions:

        print("\nCUSTOMER QUESTION:")
        print(question)

        answer = run_agent(question)

        print("\nASSISTANT RESPONSE:")
        print(answer)
