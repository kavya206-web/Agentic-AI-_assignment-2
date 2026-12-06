
import re


class ContentAnalyst:

    def analyse_content(self, text):

        paragraphs = text.split("\n")

        important_points = []

        for paragraph in paragraphs:

            paragraph = paragraph.strip()

            if len(paragraph) > 40:
                important_points.append(paragraph)

        return {
            "total_paragraphs": len(paragraphs),
            "important_points": important_points[:15]
        }
