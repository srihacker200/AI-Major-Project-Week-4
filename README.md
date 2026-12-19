# AI Study and Knowledge Assistant

A local Week 4 major project that answers questions from at least three course
documents using retrieval-augmented extraction, without requiring a paid API.

## Features

- Load and index text-based PDF documents
- Ask questions in a Gradio chat interface
- Return document names, page numbers, and supporting passages
- Generate a summary of a selected document
- Generate five practice questions from retrieved document material
- Maintain separate chat history per uploaded collection
- Decline unsupported questions
- Include a 20-question evaluation with answer correctness, source accuracy,
  response time, and unsupported-question handling

## Run locally

```bash
python -m venv .venv
.venv\Scripts\activate
python -m pip install -r requirements.txt
python app.py
```

Open the local URL printed by Gradio.

## Sample documents

The `sample_documents` directory contains three text-based PDFs:

- `foundations_of_ai.pdf`
- `machine_learning_basics.pdf`
- `data_science_workflow.pdf`

## Evaluation

Run:

```bash
python evaluate_assistant.py
```

This writes `assignment4_evaluation.csv` and
`assignment4_evaluation_summary.md`.

## 2-3 minute demonstration outline

1. Start the app and show the three loaded sample documents.
2. Ask a direct question and show the answer, document name, and page number.
3. Ask a question that combines concepts from multiple passages.
4. Ask an absent question and demonstrate the not-found fallback.
5. Upload another text-based PDF and repeat one question.
6. Generate a document summary.
7. Generate five practice questions.
8. Open the CSV and summarize the 20-question evaluation results.

## Demonstration video

[Watch the 2-3 minute demo](demo/AI_Study_Knowledge_Assistant_Demo.webm)
