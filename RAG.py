import os
import re
import numpy as np
from pathlib import Path
import PyPDF2
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from groq import Groq

# ======================================================
# 1. Helper Functions untuk Membaca dan Memecah Dokumen
# ======================================================

def load_pdf(pdf_path):
    text = ""
    try:
        with open(pdf_path, "rb") as f:
            reader = PyPDF2.PdfReader(f)
            for page in reader.pages:
                page_text = page.extract_text()
                if page_text:
                    text += page_text + "\n"
    except Exception as e:
        print(f"Error membaca {pdf_path}: {e}")
    return text


def load_all_pdfs(folder="."):
    docs = {}
    for pdf_file in Path(folder).glob("*.pdf"):
        docs[pdf_file.name] = load_pdf(pdf_file)
    return docs


def chunk_text(text, chunk_size=500, overlap=100):
    text = re.sub(r"\s+", " ", text)
    chunks = []
    start = 0
    while start < len(text):
        end = start + chunk_size
        chunk = text[start:end].strip()
        if chunk:
            chunks.append(chunk)
        start = end - overlap
    return chunks


# ======================================================
# 2. Vector Store Class
# ======================================================

class TFIDFVectorStore:
    def __init__(self):
        self.vectorizer = TfidfVectorizer(ngram_range=(1, 2), max_features=10000, sublinear_tf=True)
        self.matrix = None
        self.chunks = []
        self.sources = []

    def add_documents(self, docs):
        for source, text in docs.items():
            chunks = chunk_text(text)
            self.chunks.extend(chunks)
            self.sources.extend([source] * len(chunks))
        if self.chunks:
            self.matrix = self.vectorizer.fit_transform(self.chunks)

    def retrieve(self, query, top_k=5):
        if self.matrix is None or not self.chunks:
            return []
        query_vector = self.vectorizer.transform([query])
        scores = cosine_similarity(query_vector, self.matrix).flatten()
        indices = np.argsort(scores)[::-1][:top_k]

        results = []
        for idx in indices:
            if scores[idx] > 0:
                results.append({
                    "text": self.chunks[idx],
                    "source": self.sources[idx],
                })
        return results


# ======================================================
# 3. Main QA Class
# ======================================================

class PKKMB_QA:
    SYSTEM_PROMPT = (
        "Kamu adalah asisten informasi PKKMB FATISDA. "
        "Jawab hanya berdasarkan konteks yang diberikan. "
        "Jika informasi tidak ada di dalam konteks, katakan dengan jujur "
        "bahwa informasi tersebut tidak tersedia di dokumen."
    )

    def __init__(self, api_key=None, model="llama-3.3-70b-versatile"):
        self.client = Groq(api_key=api_key or os.getenv("GROQ_API_KEY"))
        self.model = model
        self.store = TFIDFVectorStore()
        self.history = []

    def load_documents(self, folder="."):
        docs = load_all_pdfs(folder)
        self.store.add_documents(docs)

    def ask(self, question, top_k=5):
        """
        KONTRAK OUTPUT (WAJIB DIJAGA):
        Fungsi ini HARUS SELALU mengembalikan tepat 2 nilai:
            (answer: str, sources: list[str])

        Setiap jalur eksekusi (sukses, retrieval kosong, error API,
        exception tak terduga) mengembalikan lewat satu titik keluar
        di akhir fungsi (`return answer, sources`) yang sudah divalidasi
        tipenya. Ini menghilangkan kemungkinan
        "too many/few values to unpack" di sisi app.py, karena tidak
        ada satupun return statement lain di tengah fungsi.
        """

        answer = "Maaf, terjadi kesalahan yang tidak diketahui."
        sources = []

        try:
            results = self.store.retrieve(question, top_k)

            if not results:
                answer = "Maaf, informasi tidak ditemukan di dokumen."
                sources = []
            else:
                context = "\n\n".join(r["text"] for r in results)
                unique_sources = sorted(set(str(r["source"]) for r in results))

                prompt = f"KONTEKS:\n{context}\n\nPERTANYAAN:\n{question}"

                messages = [{"role": "system", "content": self.SYSTEM_PROMPT}]
                messages.extend(self.history)
                messages.append({"role": "user", "content": prompt})

                response = self.client.chat.completions.create(
                    model=self.model,
                    messages=messages,
                    temperature=0.3,
                    max_tokens=1024,
                )

                answer = response.choices[0].message.content
                sources = unique_sources

                self.history.append({"role": "user", "content": question})
                self.history.append({"role": "assistant", "content": answer})

        except Exception as e:
            answer = f"Terjadi kesalahan pada sistem: {e}"
            sources = []

        # Jaminan terakhir sebelum keluar fungsi: paksa tipe data
        # sesuai kontrak (answer -> str, sources -> list[str]),
        # apa pun yang terjadi di atas.
        if not isinstance(answer, str):
            answer = str(answer)

        if not isinstance(sources, (list, tuple, set)):
            sources = [str(sources)] if sources else []

        sources = [str(s) for s in sources]

        return answer, sources

    def reset_history(self):
        self.history = []