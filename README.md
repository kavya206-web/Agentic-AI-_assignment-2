

# Study Material and Quiz Generator

## Project Overview
An AI-based study assistant that generates study notes and quiz questions from uploaded PDF course materials.

## Features
- PDF Upload and Text Extraction
- Content Analyst Agent
- Quiz Creator Agent
- Accuracy Reviewer Agent
- Retrieval-Augmented Generation (RAG)
- FAISS-based document retrieval
- A2A communication with a separate reviewer agent
- Teacher Approval System
- JSON storage of approved content
- n8n workflow integration

## Technologies Used
- Python
- Flask
- PyPDF
- Sentence Transformers
- FAISS
- A2A SDK
- n8n
- HTML and CSS
- GitHub Codespaces

## System Workflow

1. Upload course material as a PDF.
2. Extract text from the PDF.
3. Content Analyst identifies important points.
4. Quiz Creator generates questions and answers.
5. Accuracy Reviewer checks answers against source text.
6. Unsupported answers are excluded from the final quiz.
7. RAG retrieves relevant document sections.
8. A separate A2A agent receives content for review.
9. Teacher reviews and approves generated content.
10. Approved notes and questions are stored as JSON.

## Project Structure

```text
Agentic-AI-_assignment-2/
│
├── app.py
├── content_analyst.py
├── quiz_creator.py
├── accuracy_reviewer.py
├── rag_system.py
├── agent_coordinator.py
├── a2a_reviewer.py
├── a2a_client.py
├── approval.py
├── test_a2a_client.py
├── uploads/
└── approvals/
```

## How to Run

Install dependencies:

```bash
pip install flask pypdf sentence-transformers faiss-cpu
pip install "a2a-sdk[http-server]" uvicorn httpx
```

Start the A2A reviewer:

```bash
uvicorn a2a_reviewer:app --host 0.0.0.0 --port 9000
```

Start the Flask application:

```bash
python app.py
```

Open the application on port 8001.

Run n8n separately:

```bash
npx n8n
```

Open n8n on port 5678.

## Approval Storage

Teacher-approved notes and quiz questions are stored as JSON files inside the `approvals/` folder.

## Note

The current accuracy reviewer uses source-text matching. The separate A2A agent currently acknowledges received content; independent factual verification is not yet implemented.
