from pathlib import Path
import tempfile

import gradio as gr

from rag_core import (
    NOT_FOUND,
    answer_question,
    build_chunks,
    extract_pdf_pages,
    format_sources,
    generate_practice_questions,
    summarize_document,
)


BASE_DIR = Path(__file__).resolve().parent
SAMPLE_DIR = BASE_DIR / "sample_documents"


def load_default_documents():
    pages = []
    names = []
    if SAMPLE_DIR.exists():
        for pdf_path in sorted(SAMPLE_DIR.glob("*.pdf")):
            names.append(pdf_path.name)
            pages.extend(extract_pdf_pages(pdf_path, pdf_path.name))
    return pages, names


def load_uploads(uploaded_files):
    if not uploaded_files:
        pages, names = load_default_documents()
        return pages, names

    pages = []
    names = []
    for uploaded in uploaded_files:
        name = Path(uploaded.name).name
        if not name.lower().endswith(".pdf"):
            continue
        try:
            pages.extend(extract_pdf_pages(uploaded, name))
            names.append(name)
        except Exception as error:
            raise gr.Error(f"Could not read {name}: {error}")
    if not pages:
        raise gr.Error("Upload at least one valid text-based PDF.")
    return pages, names


with gr.Blocks(title="AI Study & Knowledge Assistant") as demo:
    gr.Markdown(
        """
        # AI Study & Knowledge Assistant
        Upload at least three text-based PDFs or use the included course notes.
        Answers are retrieved only from the loaded document collection.
        """
    )

    pages_state = gr.State(load_default_documents()[0])
    names_state = gr.State(load_default_documents()[1])

    with gr.Row():
        upload = gr.File(
            file_types=[".pdf"],
            file_count="multiple",
            label="Upload text-based PDFs",
        )
        load_button = gr.Button("Load documents", variant="primary")

    loaded_status = gr.Markdown(
        f"Loaded sample documents: {', '.join(load_default_documents()[1])}"
    )

    def on_load(files):
        pages, names = load_uploads(files)
        chunks = build_chunks(pages)
        status = f"Loaded **{len(names)}** documents: " + ", ".join(names)
        return status, pages, names, chunks

    chunks_state = gr.State(build_chunks(load_default_documents()[0]))
    load_button.click(
        on_load,
        inputs=upload,
        outputs=[loaded_status, pages_state, names_state, chunks_state],
    )

    with gr.Tabs():
        with gr.Tab("Ask"):
            chatbot = gr.Chatbot(label="Chat")
            question = gr.Textbox(
                label="Question",
                placeholder="Ask about the supplied course documents...",
            )
            ask_button = gr.Button("Ask")

            def chat(question_text, history, chunks):
                if not question_text or not question_text.strip():
                    return history, ""

                answer, passages = answer_question(
                    chunks,
                    question_text,
                    top_k=4,
                )
                if answer == NOT_FOUND:
                    response = NOT_FOUND
                else:
                    response = (
                        f"{answer}\n\n"
                        f"**Sources**\n{format_sources(passages)}"
                    )
                history = history + [
                    {"role": "user", "content": question_text},
                    {"role": "assistant", "content": response},
                ]
                return history, ""

            ask_button.click(
                chat,
                inputs=[question, chatbot, chunks_state],
                outputs=[chatbot, question],
            )
            question.submit(
                chat,
                inputs=[question, chatbot, chunks_state],
                outputs=[chatbot, question],
            )

        with gr.Tab("Document tools"):
            document_name = gr.Dropdown(
                choices=load_default_documents()[1],
                label="Selected document",
            )

            def refresh_names(names):
                return gr.Dropdown.update(
                    choices=names,
                    value=names[0] if names else None,
                )

            load_button.click(
                refresh_names,
                inputs=names_state,
                outputs=document_name,
            )

            summary_button = gr.Button("Generate summary")
            summary_output = gr.Markdown(label="Summary")

            def summarize(chunks, name):
                if not name:
                    return "Select a document first."
                return summarize_document(chunks, name)

            summary_button.click(
                summarize,
                inputs=[chunks_state, document_name],
                outputs=summary_output,
            )

            practice_button = gr.Button("Generate five practice questions")
            practice_output = gr.Markdown(label="Practice questions")

            def practice(chunks, name):
                if not name:
                    return "Select a document first."
                questions = generate_practice_questions(chunks, name)
                if not questions:
                    return "No practice questions could be generated."
                return "\n".join(
                    f"{index}. {item}"
                    for index, item in enumerate(questions, start=1)
                )

            practice_button.click(
                practice,
                inputs=[chunks_state, document_name],
                outputs=practice_output,
            )


if __name__ == "__main__":
    demo.launch()
