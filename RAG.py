import os
import re
import numpy as np
from pathlib import Path
import PyPDF2

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from groq import Groq


def load_pdf(pdf_path):
    text = ""

    with open(pdf_path, "rb") as f:
        reader = PyPDF2.PdfReader(f)

        for page in reader.pages:
            page_text = page.extract_text()

            if page_text:
                text += page_text + "\n"

    return text


def load_all_pdfs(folder="."):
    docs = {}

    for pdf_file in Path(folder).glob("*.pdf"):
        print(f"Loading {pdf_file.name}")
        docs[pdf_file.name] = load_pdf(pdf_file)

    return docs


def chunk_text(text, chunk_size=500, overlap=100):

    text = re.sub(r"\s+", " ", text)

    chunks = []

    start = 0

    while start < len(text):

        end = start + chunk_size

        chunks.append(text[start:end])

        start = end - overlap

    return chunks


class TFIDFVectorStore:

    def __init__(self):

        self.vectorizer = TfidfVectorizer(
            ngram_range=(1, 2),
            max_features=10000,
            sublinear_tf=True
        )

        self.matrix = None
        self.chunks = []
        self.sources = []

    def add_documents(self, docs):

        for source, text in docs.items():

            chunks = chunk_text(text)

            self.chunks.extend(chunks)

            self.sources.extend(
                [source] * len(chunks)
            )

        self.matrix = self.vectorizer.fit_transform(
            self.chunks
        )

    def retrieve(self, query, top_k=5):

        query_vector = self.vectorizer.transform(
            [query]
        )

        scores = cosine_similarity(
            query_vector,
            self.matrix
        ).flatten()

        indices = np.argsort(scores)[::-1][:top_k]

        results = []

        for idx in indices:

            if scores[idx] <= 0:
                continue

            results.append({
                "text": self.chunks[idx],
                "source": self.sources[idx],
                "score": float(scores[idx])
            })

        return results


class PKKMB_QA:

    SYSTEM_PROMPT = """
Kamu adalah asisten informasi PKKMB FATISDA.

Jawab hanya berdasarkan konteks yang diberikan.

Jika informasi tidak tersedia di konteks,
katakan bahwa informasi tidak ditemukan.
"""

    def __init__(
        self,
        api_key=None,
        model="llama-3.3-70b-versatile"
    ):

        api_key = api_key or os.getenv(
            "GROQ_API_KEY"
        )

        if not api_key:
            raise ValueError(
                "GROQ_API_KEY belum diisi."
            )

        self.client = Groq(
            api_key=api_key
        )

        self.model = model

        self.store = TFIDFVectorStore()

        self.history = []

    def load_documents(self, folder="."):

        docs = load_all_pdfs(folder)

        self.store.add_documents(docs)

    def ask(self, question, top_k=5):

        results = self.store.retrieve(
            question,
            top_k
        )

        if not results:
            return (
                "Maaf, saya tidak menemukan "
                "informasi pada dokumen."
            )

        context = "\n\n".join(
            r["text"]
            for r in results
        )

        prompt = f"""
KONTEKS:

{context}

PERTANYAAN:
{question}
"""

        messages = [
            {
                "role": "system",
                "content": self.SYSTEM_PROMPT
            }
        ]

        messages.extend(self.history)

        messages.append({
            "role": "user",
            "content": prompt
        })

        response = self.client.chat.completions.create(
            model=self.model,
            messages=messages,
            temperature=0.3,
            max_tokens=1024
        )

        answer = response.choices[0].message.content

        self.history.append({
            "role": "user",
            "content": question
        })

        self.history.append({
            "role": "assistant",
            "content": answer
        })

        return answer

    def reset_history(self):
        self.history = []