
import re
import numpy as np
import faiss

from sentence_transformers import SentenceTransformer


class RAGSystem:

    def __init__(self):

        # Load embedding model
        self.model = SentenceTransformer(
            "all-MiniLM-L6-v2"
        )

        self.index = None
        self.chunks = []

    # Split PDF text into smaller sections
    def split_text(self, text):

        sentences = re.split(
            r'(?<=[.!?])\s+',
            text
        )

        chunks = []

        current_chunk = ""

        for sentence in sentences:

            if len(current_chunk) + len(sentence) < 500:

                current_chunk += sentence + " "

            else:

                if current_chunk.strip():
                    chunks.append(current_chunk.strip())

                current_chunk = sentence

        if current_chunk.strip():
            chunks.append(current_chunk.strip())

        return chunks

    # Create searchable document index
    def create_index(self, text):

        self.chunks = self.split_text(text)

        if not self.chunks:
            return

        embeddings = self.model.encode(
            self.chunks
        )

        embeddings = np.array(
            embeddings,
            dtype="float32"
        )

        faiss.normalize_L2(embeddings)

        self.index = faiss.IndexFlatIP(
            embeddings.shape[1]
        )

        self.index.add(embeddings)

    # Retrieve relevant information
    def retrieve(self, question, top_k=3):

        if self.index is None:
            return []

        question_embedding = self.model.encode(
            [question]
        )

        question_embedding = np.array(
            question_embedding,
            dtype="float32"
        )

        faiss.normalize_L2(question_embedding)

        scores, indices = self.index.search(
            question_embedding,
            min(top_k, len(self.chunks))
        )

        results = []

        for index in indices[0]:

            if index >= 0:
                results.append(self.chunks[index])

        return results
