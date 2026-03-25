def chunk_text(text: str, chunk_size: int = 500, overlap: int = 50) -> list:
    """
    Split text into chunks of ~chunk_size characters.

    Improvements over the original:
    - Splits on word boundaries (no mid-word cuts)
    - Adds overlap between chunks so context isn't lost at boundaries
    - Skips empty or whitespace-only chunks
    """
    words  = text.split()
    chunks = []

    current_chunk = []
    current_len   = 0

    for word in words:
        word_len = len(word) + 1  # +1 for the space

        if current_len + word_len > chunk_size and current_chunk:
            chunk_text_str = " ".join(current_chunk).strip()
            if chunk_text_str:
                chunks.append(chunk_text_str)

            # Overlap: keep last N characters worth of words
            overlap_words = []
            overlap_len   = 0
            for w in reversed(current_chunk):
                overlap_len += len(w) + 1
                if overlap_len >= overlap:
                    break
                overlap_words.insert(0, w)

            current_chunk = overlap_words
            current_len   = sum(len(w) + 1 for w in current_chunk)

        current_chunk.append(word)
        current_len += word_len

    # Flush remaining words
    if current_chunk:
        chunk_text_str = " ".join(current_chunk).strip()
        if chunk_text_str:
            chunks.append(chunk_text_str)

    return chunks