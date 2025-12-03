from typing import List, Tuple


def chunk_text(text: str, max_tokens: int = 800, overlap: int = 100) -> List[str]:
    """Simplistic chunker; replace with tokenizer-aware chunking."""
    words = text.split()
    chunks: List[str] = []
    step = max_tokens - overlap
    for i in range(0, len(words), step):
        chunk_words = words[i : i + max_tokens]
        chunks.append(" ".join(chunk_words))
    return chunks


def extract_text_from_pdf(_: bytes) -> Tuple[str, str]:
    # TODO: integrate with pypdf or textract; returning placeholder
    return "dummy_doc", "Sample text from PDF placeholder."
