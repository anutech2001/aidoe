def build_context(chunks):
    sections = {
        "Regulatory Constraints": [],
        "Internal Policies": [],
        "Architecture Guidelines": [],
        "Business Context": []
    }

    for c in chunks:
        meta = c["metadata"]
        lvl = meta["authority_level"]
        doc_id = meta["document_id"]

        block = f"[{doc_id}]\n{c['text']}"

        if lvl == 5:
            sections["Regulatory Constraints"].append(block)
        elif lvl == 4:
            sections["Internal Policies"].append(block)
        elif lvl == 3:
            sections["Architecture Guidelines"].append(block)
        else:
            sections["Business Context"].append(block)

    context = ""
    for title, items in sections.items():
        if items:
            context += f"\n### {title}\n"
            context += "\n\n".join(items)

    return context.strip()
