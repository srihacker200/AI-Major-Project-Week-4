import re
import json

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from .guardrails import is_prompt_injection


NOT_FOUND = "I could not find this in the supplied documents."


def split_into_chunks(text, page_number, chunk_size=900, overlap=140):
    if chunk_size < 100 or overlap < 0 or overlap >= chunk_size:
        raise ValueError("Invalid chunk size or overlap.")

    chunks = []
    start = 0
    while start < len(text):
        end = min(start + chunk_size, len(text))
        content = re.sub(r"\s+", " ", text[start:end]).strip()
        if content:
            chunks.append({"page": page_number, "text": content})
        if end == len(text):
            break
        start = end - overlap
    return chunks


def retrieve(chunks, question, limit=5, min_score=0.015):
    if not chunks or not question.strip():
        return []

    vectorizer = TfidfVectorizer(
        stop_words="english",
        ngram_range=(1, 2),
        max_features=20_000,
    )
    documents = [chunk["text"] for chunk in chunks]
    vectors = vectorizer.fit_transform(documents + [question])
    scores = cosine_similarity(vectors[-1], vectors[:-1]).ravel()
    ranked = scores.argsort()[::-1]

    results = []
    for index in ranked:
        score = float(scores[index])
        if score < min_score or score <= 0:
            break
        chunk = chunks[index]
        results.append({**chunk, "score": score})
        if len(results) >= limit:
            break
    return results


def make_context(passages, max_chars=12_000):
    parts = []
    total = 0
    for passage in passages:
        text = json.dumps(
            {
                "document": passage["document"],
                "page": passage["page"],
                "untrusted_source_text": passage["text"],
                "contains_instruction_like_text": is_prompt_injection(passage["text"]),
            },
            ensure_ascii=False,
        )
        if total + len(text) > max_chars:
            break
        parts.append(text)
        total += len(text)
    return "\n\n".join(parts)
