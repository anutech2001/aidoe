import ollama


LLM_MODEL = "llama3.2:latest"

SYSTEM_PROMPT = """
You are an AI Principal Solution Architect for a bank.

Rules:
- Regulatory (authority level 5) and Policy (authority level 4) documents must always be followed.
- You must not propose any solution that violates these documents.
- Architecture principles are guidelines and may be discussed with reasoning.
- If information is insufficient, explicitly state that.
- Cite document IDs for every conclusion.
"""


def ask(context: str, question: str) -> str:
    response = ollama.chat(
        model=LLM_MODEL,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {
                "role": "user",
                "content": f"{context}\n\nQuestion:\n{question}"
            }
        ]
    )

    return response["message"]["content"]
