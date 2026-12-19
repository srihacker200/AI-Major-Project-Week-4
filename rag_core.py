import re
from dataclasses import dataclass
from io import BytesIO
from pathlib import Path

from pypdf import PdfReader
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


NOT_FOUND = "I could not find this in the supplied documents."


@dataclass
class Passage:
    document: str
    page: int
    text: str
    score: float = 0.0


def clean_text(text):
    return re.sub(r"\s+", " ", text).strip()


def extract_pdf(pdf_source, document_name):
    if isinstance(pdf_source, (bytes, bytearray)):
        pdf_source = BytesIO(pdf_source)
    elif isinstance(pdf_source, (str, Path)):
        with open(pdf_source, "rb") as file:
            pdf_source = BytesIO(file.read())

    reader = PdfReader(pdf_source)
    pages = []
    for page_number, page in enumerate(reader.pages, start=1):
        text = clean_text(page.extract_text() or "")
        if text:
            pages.append(
                {
                    "document": document_name,
                    "page": page_number,
                    "text": text,
                }
            )
    return pages


def extract_pdf_pages(pdf_source, document_name):
    """Compatibility name used by the application and evaluation script."""
    return extract_pdf(pdf_source, document_name)


def build_chunks(pages, target_chars=700, overlap_chars=120):
    chunks = []
    overlap_chars = min(overlap_chars, target_chars // 2)

    for page in pages:
        text = page["text"]
        start = 0
        while start < len(text):
            end = min(start + target_chars, len(text))
            chunk = clean_text(text[start:end])
            if chunk:
                chunks.append(
                    {
                        "document": page["document"],
                        "page": page["page"],
                        "text": chunk,
                    }
                )
            if end == len(text):
                break
            start = end - overlap_chars

    return chunks


def retrieve(chunks, question, top_k=4):
    if not chunks:
        return []

    documents = [chunk["text"] for chunk in chunks]
    vectorizer = TfidfVectorizer(
        stop_words="english",
        ngram_range=(1, 2),
    )
    matrix = vectorizer.fit_transform(documents + [question])
    scores = cosine_similarity(matrix[-1], matrix[:-1]).flatten()
    positions = scores.argsort()[::-1]

    results = []
    for position in positions[:top_k]:
        score = float(scores[position])
        if score <= 0:
            continue
        chunk = chunks[position]
        results.append(
            Passage(
                document=chunk["document"],
                page=chunk["page"],
                text=chunk["text"],
                score=score,
            )
        )
    return results


def format_sources(passages):
    if not passages:
        return "No sources."
    return "\n".join(
        f"- {passage.document}, page {passage.page}"
        for passage in passages
    )


def answer_question(chunks, question, top_k=4):
    if not question.strip():
        return NOT_FOUND, []

    passages = retrieve(chunks, question, top_k=top_k)
    if not passages:
        return NOT_FOUND, []

    combined = " ".join(passage.text.lower() for passage in passages)
    terms = {
        re.sub(r"[^a-z0-9]", "", word.lower())
        for word in question.split()
        if len(re.sub(r"[^a-z0-9]", "", word.lower())) >= 5
    }
    terms.discard("")

    if terms:
        matched = sum(
            1
            for term in terms
            if term in combined
        )
        required_matches = 1 if len(terms) == 1 else 2
        if matched < required_matches:
            return NOT_FOUND, passages

    answer = "\n\n".join(
        f"{passage.text}"
        for passage in passages
    )
    return answer, passages


def summarize_document(chunks, document_name, max_passages=5):
    selected = [
        chunk for chunk in chunks
        if chunk["document"] == document_name
    ]
    if not selected:
        return f"No text was found in {document_name}."

    selected.sort(key=lambda chunk: chunk["page"])
    distinct = []
    seen = set()
    for chunk in selected:
        sentence = chunk["text"].split(". ")
        for candidate in sentence:
            candidate = clean_text(candidate)
            if candidate and candidate not in seen:
                seen.add(candidate)
                distinct.append(candidate)
            if len(distinct) >= max_passages:
                break
        if len(distinct) >= max_passages:
            break

    summary = ". ".join(distinct)
    if summary and not summary.endswith("."):
        summary += "."
    return summary


def generate_practice_questions(chunks, document_name):
    selected = [
        chunk for chunk in chunks
        if chunk["document"] == document_name
    ]
    if not selected:
        return []

    sentences = []
    for chunk in sorted(selected, key=lambda item: item["page"]):
        for sentence in chunk["text"].split(". "):
            sentence = clean_text(sentence)
            if len(sentence.split()) >= 7:
                sentences.append(sentence)

    questions = []
    for sentence in sentences:
        words = sentence.split()
        if len(words) < 7:
            continue
        topic = " ".join(words[: min(8, len(words))])
        question = f"What does the document explain about {topic.rstrip('.')}?"
        if question not in questions:
            questions.append(question)
        if len(questions) == 5:
            break

    return questions
