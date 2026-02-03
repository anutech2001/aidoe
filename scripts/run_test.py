from retrieve import retrieve
from context_builder import build_context
from ask_ai import ask


QUESTION = "Can customer data be sent to external credit scoring services?"
INTENT = "compliance"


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
