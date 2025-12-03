from typing import List

from app.models.schemas import DocumentSource


def build_prompt(question: str, sources: List[DocumentSource]) -> str:
    """Construct a simple prompt; replace with LangChain/LlamaIndex pipeline later."""
    context_lines = [
        f"- {src.title} ({src.section})" if src.section else f"- {src.title}"
        for src in sources
    ]
    context = "\n".join(context_lines) or "No context retrieved."
    return (
        "You are a fintech compliance assistant. Use the context to answer.\n"
        f"Context:\n{context}\n\nQuestion: {question}\nAnswer:"
    )
