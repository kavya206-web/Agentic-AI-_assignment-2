
from content_analyst import ContentAnalyst
from quiz_creator import QuizCreator
from accuracy_reviewer import AccuracyReviewer
from rag_system import RAGSystem
from a2a_client import review_with_a2a


class AgentCoordinator:

    def __init__(self):
        self.content_analyst = ContentAnalyst()
        self.quiz_creator = QuizCreator()
        self.accuracy_reviewer = AccuracyReviewer()
        self.rag_system = RAGSystem()

    def process_document(self, text):

        # Step 1: Analyse content
        analysis = self.content_analyst.analyse_content(text)

        # Step 2: Generate quiz
        questions = self.quiz_creator.generate_quiz(text)

        # Step 3: Review answers
        reviewed_questions = self.accuracy_reviewer.review_answers(
            questions,
            text
        )

        # Step 4: Keep supported questions only
        supported_questions = [
            item for item in reviewed_questions
            if item["status"] == "Supported"
        ]

        questions = [
            {
                "question": item["question"],
                "answer": item["answer"]
            }
            for item in supported_questions
        ]

        # Step 5: Send content to separate A2A agent
        review_content = ""

        for item in questions:
            review_content += (
                "Question: " + item["question"] + "\n"
                + "Answer: " + item["answer"] + "\n\n"
            )

        try:
            a2a_response = review_with_a2a(review_content)

        except Exception as error:
            a2a_response = "A2A communication failed: " + str(error)

        # Step 6: Create RAG index
        self.rag_system.create_index(text)

        return {
            "analysis": analysis,
            "notes": analysis["important_points"],
            "questions": questions,
            "reviewed_questions": reviewed_questions,
            "a2a_response": a2a_response
        }

    def ask_question(self, question):
        return self.rag_system.retrieve(question)
