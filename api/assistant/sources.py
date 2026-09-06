def get_source_label(chunk: dict) -> str:
    return f"{chunk['document_title']} - {chunk['section_title']}"


def get_chunk_sources(chunks: list[dict]) -> list[str]:
    sources = []
    seen = set()
    for chunk in chunks:
        source = get_source_label(chunk)
        if source not in seen:
            seen.add(source)
            sources.append(source)
    return sources

