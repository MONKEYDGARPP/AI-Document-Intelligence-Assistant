
from flask import Flask, render_template, request, jsonify
from werkzeug.utils import secure_filename

from pathlib import Path

from backend.document_loader import extract_pdf_text
from backend.text_splitter import clean_text, split_text_into_chunks
from backend.embeddings import generate_embeddings
from backend.vector_store import create_vector_store, save_vector_store
from backend import rag_pipeline

app = Flask(__name__)

# Frontend folder configuration
app.template_folder = "frontend/templates"
app.static_folder = "frontend/static"

# Upload configuration
UPLOAD_FOLDER = Path("uploads")
UPLOAD_FOLDER.mkdir(exist_ok=True)

app.config["MAX_CONTENT_LENGTH"] = 10 * 1024 * 1024

ALLOWED_EXTENSIONS = {"pdf"}


def allowed_file(filename):
    return (
        "." in filename
        and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS
    )


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/upload", methods=["POST"])
def upload_document():

    if "file" not in request.files:
        return jsonify({"error": "No file was uploaded."}), 400

    file = request.files["file"]

    if file.filename == "":
        return jsonify({"error": "Please select a PDF."}), 400

    if not allowed_file(file.filename):
        return jsonify({"error": "Only PDF files are supported."}), 400

    filename = secure_filename(file.filename)
    pdf_path = UPLOAD_FOLDER / filename

    try:
        file.save(pdf_path)

        # Extract PDF text
        pages = extract_pdf_text(pdf_path)

        # Clean and split the document
        all_chunks = []

        for page in pages:
            cleaned_text = clean_text(page["text"])

            chunks = split_text_into_chunks(
                cleaned_text,
                chunk_size=80,
                overlap=15,
                page_number=page["page_number"]
            )

            all_chunks.extend(chunks)

        if not all_chunks:
            return jsonify({"error": "No readable text was found."}), 400

        # Generate embeddings
        chunk_texts = [chunk["text"] for chunk in all_chunks]

        embeddings = generate_embeddings(
            chunk_texts,
            rag_pipeline.embedding_model
        )

        # Build and save the FAISS database
        new_index = create_vector_store(all_chunks, embeddings)

        save_vector_store(new_index, all_chunks)

        # Update the active RAG database
        rag_pipeline.update_vector_store(new_index, all_chunks)

        return jsonify({
            "message": "PDF uploaded and processed successfully.",
            "filename": filename,
            "pages": len(pages),
            "chunks": len(all_chunks)
        })

    except Exception as error:
        app.logger.exception("Document processing failed")
        return jsonify({"error": str(error)}), 500


@app.route("/ask", methods=["POST"])
def ask_question():

    data = request.get_json(silent=True) or {}

    question = data.get("question", "").strip()

    if not question:
        return jsonify({"error": "Please enter a question."}), 400

    try:
        result = rag_pipeline.answer_question(question)

        return jsonify(result)

    except Exception as error:
        app.logger.exception("Question processing failed")
        return jsonify({"error": str(error)}), 500


@app.errorhandler(413)
def file_too_large(error):
    return jsonify({"error": "PDF must be 10 MB or smaller."}), 413


if __name__ == "__main__":
    app.run(debug=True, port=5000)
