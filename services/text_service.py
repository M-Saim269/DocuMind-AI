
def split_text_into_chunks(text, chunk_size=3000, overlap=300):
    """
    Divide large PDF text into smaller chunks.
    """

    if not text:
        return []

    chunks = []
    start = 0

    while start < len(text):

        end = start + chunk_size

        chunk = text[start:end]

        chunks.append(chunk)

        start += chunk_size - overlap

    return chunks
