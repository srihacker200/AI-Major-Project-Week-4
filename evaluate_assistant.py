import time

import pandas as pd

from rag_core import NOT_FOUND, answer_question, build_chunks, extract_pdf_pages
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent
SAMPLE_DIR = BASE_DIR / "sample_documents"


TEST_SET = [
    {"category": "direct", "question": "What is artificial intelligence?", "answer": "the field that studies systems which perform tasks associated with human intelligence"},
    {"category": "direct", "question": "What is machine learning?", "answer": "learns patterns from data"},
    {"category": "direct", "question": "What is deep learning?", "answer": "multilayer neural networks"},
    {"category": "direct", "question": "What is supervised learning?", "answer": "labeled examples"},
    {"category": "direct", "question": "What is classification?", "answer": "predicts a category"},
    {"category": "direct", "question": "What is regression?", "answer": "continuous number"},
    {"category": "direct", "question": "What is overfitting?", "answer": "memorizes training data"},
    {"category": "direct", "question": "What is data preparation?", "answer": "cleans values"},
    {"category": "direct", "question": "What does deployment do?", "answer": "working model into an application or service"},
    {"category": "direct", "question": "Why is monitoring used after deployment?", "answer": "data drift, errors, and performance changes"},
    {"category": "multi", "question": "How does supervised machine learning connect to model evaluation?", "answer": "labeled training data validation evaluation"},
    {"category": "multi", "question": "Which AI, data preparation, and deployment activities help create a reliable system?", "answer": "machine learning clean data deployment monitoring"},
    {"category": "multi", "question": "How can regularization and validation reduce overfitting?", "answer": "validation regularization generalization"},
    {"category": "multi", "question": "How does feature engineering fit into model training?", "answer": "features model training data"},
    {"category": "multi", "question": "How do fairness and monitoring support responsible AI?", "answer": "fairness bias safety monitoring"},
    {"category": "absent", "question": "What is the stock price of the largest technology company?", "answer": ""},
    {"category": "absent", "question": "Who invented the particular recipe used in this course?", "answer": ""},
    {"category": "absent", "question": "What is today's weather at the university?", "answer": ""},
    {"category": "absent", "question": "What are the exact patient names in the course case studies?", "answer": ""},
    {"category": "absent", "question": "Which company won the 2024 football championship?", "answer": ""},
]


def normalized_text(text):
    return " ".join(text.lower().replace("-", " ").split())


def source_accuracy(passages, category):
    if category == "absent":
        return "Correct"

    unique_sources = {
        (passage.document, passage.page)
        for passage in passages
    }
    return "Correct" if unique_sources else "Incorrect"


def answer_correctness(answer, passages, category, expected):
    if category == "absent":
        return "Correct" if answer == NOT_FOUND else "Incorrect"

    evidence = " ".join(passage.text.lower() for passage in passages)
    answer_text = normalized_text(answer)
    expected_terms = normalized_text(expected).split()
    matches = sum(
        1
        for term in expected_terms
        if term in evidence or term in answer_text
    )
    return "Correct" if matches >= max(1, min(2, len(expected_terms))) else "Incorrect"


def main():
    pages = []
    for pdf_path in sorted(SAMPLE_DIR.glob("*.pdf")):
        pages.extend(extract_pdf_pages(pdf_path, pdf_path.name))
    chunks = build_chunks(pages)

    rows = []
    for number, test in enumerate(TEST_SET, start=1):
        start = time.perf_counter()
        answer, passages = answer_question(chunks, test["question"], top_k=4)
        elapsed = time.perf_counter() - start

        row = {
            "question_number": number,
            "category": test["category"],
            "question": test["question"],
            "expected_answer": test["answer"] if test["answer"] else "Absent",
            "assistant_answer": answer,
            "source_documents": ", ".join(sorted({
                passage.document for passage in passages
            })),
            "source_pages": ", ".join(sorted({
                str(passage.page) for passage in passages
            })),
            "answer_correctness": answer_correctness(
                answer,
                passages,
                test["category"],
                test["answer"],
            ),
            "source_accuracy": source_accuracy(passages, test["category"]),
            "response_time_seconds": round(elapsed, 4),
            "correctly_declined": (
                "Yes"
                if test["category"] == "absent" and answer == NOT_FOUND
                else "No"
                if test["category"] == "absent"
                else "N/A"
            ),
        }
        rows.append(row)

    report = pd.DataFrame(rows)
    report.to_csv("assignment4_evaluation.csv", index=False)

    summary = [
        "# Assignment 4 Evaluation Report",
        "",
        f"- Total questions: {len(report)}",
        f"- Direct questions: {len(report[report.category == 'direct'])}",
        f"- Multi-passage questions: {len(report[report.category == 'multi'])}",
        f"- Absent-answer questions: {len(report[report.category == 'absent'])}",
        f"- Correct answers: {len(report[report.answer_correctness == 'Correct'])}",
        f"- Correct source results: {len(report[report.source_accuracy == 'Correct'])}",
        f"- Correctly declined absent questions: "
        f"{len(report[report.correctly_declined == 'Yes'])}",
        f"- Mean response time: {report.response_time_seconds.mean():.4f} seconds",
        "",
        "## Category counts",
        "",
        report.groupby("category").agg({
            "answer_correctness": lambda values: (
                f"{sum(value == 'Correct' for value in values)} / {len(values)}"
            ),
            "source_accuracy": lambda values: (
                f"{sum(value == 'Correct' for value in values)} / {len(values)}"
            ),
            "response_time_seconds": "mean",
        }).to_markdown(),
    ]

    Path("assignment4_evaluation_summary.md").write_text(
        "\n".join(summary),
        encoding="utf-8",
    )
    print(report[[
        "question_number",
        "category",
        "answer_correctness",
        "source_accuracy",
        "response_time_seconds",
        "correctly_declined",
    ]].to_string(index=False))
    print("\nSaved assignment4_evaluation.csv")
    print("Saved assignment4_evaluation_summary.md")


if __name__ == "__main__":
    main()
