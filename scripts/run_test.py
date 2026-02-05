from retrieve import retrieve
from context_builder import build_context
from ask_ai import ask


# QUESTION = "Can customer data be sent to external credit scoring services?"
QUESTION = f"""Is it allowed to send customer data to external credit scoring services
when explicit customer consent is recorded and all regulatory
and internal security controls are applied?
"""
# INTENT = "compliance"
INTENT = "architecture"

def main():
    chunks = retrieve(QUESTION, INTENT)

    if not chunks:
        print("No relevant documents found.")
        return

    context = build_context(chunks)
    answer = ask(context, QUESTION)

    print("\n===== AI ANSWER =====\n")
    print(answer)


if __name__ == "__main__":
    main()
