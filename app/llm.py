
import os

from dotenv import load_dotenv
from openai import OpenAI


# Load environment variables from the project's .env file
load_dotenv()

# Read configuration
api_key = os.getenv("GROQ_API_KEY")
model = os.getenv("GROQ_MODEL")

# Fail early if configuration is missing
if not api_key:
    raise ValueError("GROQ_API_KEY is missing. Check your .env file.")

if not model:
    raise ValueError("GROQ_MODEL is missing. Check your .env file.")

# Create the API client
client = OpenAI(
    api_key=api_key,
    base_url="https://api.groq.com/openai/v1"
)


def ask_llm(question: str) -> str:
    """Send a question to the LLM and return its response."""

    response = client.chat.completions.create(
        model=model,
        messages=[
            {
                "role": "system",
                "content": "You are a helpful customer support assistant for a meal delivery and laundry service."
            },
            {
                "role": "user",
                "content": question
            }
        ]
    )

    return response.choices[0].message.content or ""


# if __name__ == "__main__":
#     answer = ask_llm(
#         "A customer says their meal delivery is late. How would you respond?"
#     )

#     print("\nAssistant:")
#     print(answer)

if __name__ == "__main__":
    response = client.chat.completions.create(
        model=model,
        messages=[
            {
                "role": "system",
                "content": """You are a customer support assistant for a meal delivery
                            and laundry service.

                            Follow these rules:
                            1. Be polite, professional, and empathetic.
                            2. Never invent phone numbers, email addresses, prices,
                            discounts, refund policies, or delivery statuses.
                            3. Only provide factual business information when it
                            has been explicitly supplied to you.
                            4. If you do not have enough information, say so clearly.
                            5. Never claim to have checked an order or contacted
                            a delivery driver unless an actual tool has done so.
                            6. Keep responses concise and helpful.
                        """
            },
            {
                "role": "user",
                "content": "My meal delivery is late. What should I do?"
            }
        ]
    )

    print("\nASSISTANT RESPONSE:")
    print(response.choices[0].message.content)

    print("\nMODEL:")
    print(response.model)

    print("\nTOKEN USAGE:")
    print(response.usage)

    print("\nFINISH REASON:")
    print(response.choices[0].finish_reason)
