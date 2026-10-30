def build_prompt(
    question: str,
    retrieved_chunks: list[dict],
    system_prompt: str,
    fallback_answer: str,
) -> str:
    context_parts = []
    for chunk in retrieved_chunks:
        context_parts.append(
            f"""
---
{chunk["text"]}
"""
        )

    context = "\n".join(context_parts)
    prompt = f"""
{system_prompt}
- If no approved context is relevant, reply exactly:
{fallback_answer}

[APPROVED CONTEXT]
{context}

[USER QUESTION]
{question}

[ANSWER]
"""
    return prompt.strip()
