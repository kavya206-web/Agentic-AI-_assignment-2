
from flask import Flask, request, jsonify
from werkzeug.utils import secure_filename
from pypdf import PdfReader
from agent_coordinator import AgentCoordinator
from approval import save_approval

import os
import uuid
import html

app = Flask(__name__)

UPLOAD_FOLDER = "uploads"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER
app.config["MAX_CONTENT_LENGTH"] = 10 * 1024 * 1024

coordinator = AgentCoordinator()

latest_results = None


def extract_pdf_text(file_path):

    reader = PdfReader(file_path)
    text = ""

    for page in reader.pages:
        text += page.extract_text() or ""

    return text


@app.route("/", methods=["GET", "POST"])
def home():

    global latest_results

    analysis_html = ""
    notes_html = ""
    questions_html = ""
    review_html = ""
    a2a_html = ""
    rag_html = ""
    approval_message = ""

    if request.method == "POST" and request.form.get("action") == "approve":

        if latest_results is not None:

            file_path = save_approval(
                latest_results["notes"],
                latest_results["questions"]
            )

            approval_message = (
                "Teacher approval saved successfully! File: "
                + file_path
            )

        else:
            approval_message = "Please upload a PDF first."

    elif request.method == "POST" and "pdf_file" in request.files:

        file = request.files["pdf_file"]

        if file and file.filename.lower().endswith(".pdf"):

            filename = secure_filename(file.filename)
            unique_name = str(uuid.uuid4()) + "_" + filename

            file_path = os.path.join(
                app.config["UPLOAD_FOLDER"],
                unique_name
            )

            file.save(file_path)

            extracted_text = extract_pdf_text(file_path)

            if extracted_text.strip():

                latest_results = coordinator.process_document(
                    extracted_text
                )

            else:
                approval_message = "No readable text found in this PDF."

        else:
            approval_message = "Please upload a valid PDF file."

    elif request.method == "POST" and request.form.get("question"):

        question = request.form.get("question").strip()

        if question:

            answers = coordinator.ask_question(question)

            rag_html = "".join(
                "<li>" + html.escape(str(answer)) + "</li>"
                for answer in answers
            )

            if not rag_html:
                rag_html = "No relevant information found. Please upload a PDF first."

    if latest_results is not None:

        analysis_html = html.escape(
            str(latest_results["analysis"])
        )

        notes_html = "".join(
            "<li>" + html.escape(str(note)) + "</li>"
            for note in latest_results["notes"]
        )

        questions_html = "".join(
            "<li><b>" + html.escape(item["question"])
            + "</b><br>Answer: "
            + html.escape(item["answer"])
            + "</li><br>"
            for item in latest_results["questions"]
        )

        review_html = "".join(
            "<li><b>" + html.escape(item["question"])
            + "</b><br>Answer: "
            + html.escape(item["answer"])
            + "<br>Status: "
            + html.escape(item["status"])
            + "</li><br>"
            for item in latest_results["reviewed_questions"]
        )

        a2a_html = html.escape(
            str(latest_results.get("a2a_response", "No response"))
        )

        approval_section = """
        <h2>Teacher Approval</h2>
        <p>Review the generated notes and questions above.</p>

        <form method="POST">
            <input type="hidden" name="action" value="approve">
            <button type="submit">Approve Generated Content</button>
        </form>
        """

    else:
        approval_section = ""

    return """
    <!DOCTYPE html>
    <html>
    <head>
        <title>Study Material and Quiz Generator</title>
        <style>
            body {
                font-family: Arial;
                margin: 40px;
                background: #f4f4f4;
            }

            .container {
                background: white;
                padding: 25px;
                border-radius: 10px;
            }

            h1, h2 {
                color: #333;
            }

            button {
                padding: 10px 20px;
                background: #2563eb;
                color: white;
                border: none;
                border-radius: 5px;
                cursor: pointer;
            }

            input {
                padding: 8px;
                margin: 5px;
            }

            pre {
                white-space: pre-wrap;
                overflow-wrap: anywhere;
            }
        </style>
    </head>

    <body>
    <div class="container">

        <h1>Study Material and Quiz Generator</h1>

        <h2>Upload Study Material</h2>

        <form method="POST" enctype="multipart/form-data">
            <input type="file" name="pdf_file" accept=".pdf" required>
            <button type="submit">Generate</button>
        </form>

        <hr>

        <h2>Content Analyst Results</h2>
        <pre>""" + analysis_html + """</pre>

        <h2>Generated Study Notes</h2>
        <ul>""" + notes_html + """</ul>

        <h2>Quiz Creator Results</h2>
        <ul>""" + questions_html + """</ul>

        <h2>Accuracy Reviewer Results</h2>
        <ul>""" + review_html + """</ul>

        <h2>A2A Reviewer Agent Response</h2>
        <pre>""" + a2a_html + """</pre>

        <hr>

        """ + approval_section + """

        <p>""" + html.escape(approval_message) + """</p>

        <hr>

        <h2>Ask Questions from PDF (RAG)</h2>

        <form method="POST">
            <input type="text" name="question"
                   placeholder="Ask something from your PDF" required>
            <button type="submit">Ask</button>
        </form>

        <ul>""" + rag_html + """</ul>

    </div>
    </body>
    </html>
    """


# n8n API endpoint
@app.route("/api/process", methods=["POST"])
def api_process():

    global latest_results

    data = request.get_json()

    if not data or not data.get("text"):
        return jsonify({
            "error": "No study material received"
        }), 400

    text = data["text"]

    latest_results = coordinator.process_document(text)

    return jsonify({
        "analysis": latest_results["analysis"],
        "notes": latest_results["notes"],
        "questions": latest_results["questions"],
        "reviewed_questions": latest_results["reviewed_questions"],
        "a2a_response": latest_results["a2a_response"]
    })


if __name__ == "__main__":

    app.run(
        host="0.0.0.0",
        port=8001,
        debug=True
    )
