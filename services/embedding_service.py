
import json
import boto3
import math

from config.bedrock_config import (
    AWS_REGION,
    EMBEDDING_MODEL_ID
)


def get_embedding_client():
    """
    Create AWS Bedrock client for embeddings.
    """

    return boto3.client(
        service_name="bedrock-runtime",
        region_name=AWS_REGION
    )


def generate_embedding(text):
    """
    Convert text into a numerical vector.
    """

    if not text or not text.strip():
        return None

    client = get_embedding_client()

    response = client.invoke_model(
        modelId=EMBEDDING_MODEL_ID,
        body=json.dumps({
            "inputText": text,
            "dimensions": 1024,
            "normalize": True
        }),
        contentType="application/json",
        accept="application/json"
    )

    result = json.loads(response["body"].read())

    return result["embedding"]


def generate_chunk_embeddings(chunks):
    """
    Generate embeddings for all document chunks.
    """

    embeddings = []

    for chunk in chunks:
        embedding = generate_embedding(chunk)

        if embedding is not None:
            embeddings.append(embedding)

    return embeddings


def cosine_similarity(vec_a, vec_b):
    """
    Calculate similarity between two embedding vectors.
    """

    dot_product = sum(a * b for a, b in zip(vec_a, vec_b))

    magnitude_a = math.sqrt(sum(a * a for a in vec_a))
    magnitude_b = math.sqrt(sum(b * b for b in vec_b))

    if magnitude_a == 0 or magnitude_b == 0:
        return 0.0

    return dot_product / (magnitude_a * magnitude_b)

def get_semantically_relevant_chunks(
    chunks,
    chunk_embeddings,
    question,
    max_chunks=5
):
    """
    Find the most relevant PDF chunks using semantic similarity.
    """

    question_embedding = generate_embedding(question)

    if question_embedding is None:
        return []

    scored_chunks = []

    for chunk, embedding in zip(chunks, chunk_embeddings):

        score = cosine_similarity(
            question_embedding,
            embedding
        )

        scored_chunks.append((score, chunk))

    scored_chunks.sort(
        key=lambda item: item[0],
        reverse=True
    )

    return [
        chunk for score, chunk in scored_chunks[:max_chunks]
    ]
