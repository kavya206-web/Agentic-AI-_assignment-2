
import re


class AccuracyReviewer:

    def review_answers(self, questions, source_text):

        source_sentences = re.split(
            r'(?<=[.!?])\s+',
            source_text.lower()
        )

        reviewed_questions = []

        for item in questions:

            answer = item["answer"].strip().lower()

            # Check whether the complete answer
            # appears in the original source.
            supported = any(
                answer in sentence
                for sentence in source_sentences
            )

            status = "Supported" if supported else "Needs Review"

            reviewed_questions.append({
                "question": item["question"],
                "answer": item["answer"],
                "status": status
            })

        return reviewed_questions
