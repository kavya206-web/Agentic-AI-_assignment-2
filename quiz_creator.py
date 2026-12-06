
import re


class QuizCreator:

    def generate_quiz(self, text):

        sentences = re.split(r'(?<=[.!?])\s+', text)

        questions = []

        for sentence in sentences:

            sentence = sentence.strip()

            if len(sentence) > 40:

                words = sentence.split()

                if len(words) > 5:

                    questions.append({
                        "question": "Explain the following concept: " + sentence,
                        "answer": sentence
                    })

            if len(questions) == 5:
                break

        return questions
