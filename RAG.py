import os
import re
import numpy as np
from pathlib import Path
import fitz
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from groq import Groq

# 1. Helper Functions untuk Membaca dan Memecah Dokumen

def load_pdf(pdf_path):
    text = ""

    try:
        doc = fitz.open(pdf_path)

        for page in doc:
            text += page.get_text("text") + "\n"

        doc.close()

    except Exception as e:
        print(f"Error membaca {pdf_path}: {e}")

    return text


def load_all_pdfs(folder="."):
    docs = {}
    for pdf_file in Path(folder).glob("*.pdf"):
        docs[pdf_file.name] = load_pdf(pdf_file)
    return docs


def chunk_text(text, chunk_size=1000, overlap=200):

    text = text.replace("\r", "")
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{2,}", "\n", text)

    chunks = []

    start = 0

    while start < len(text):

        end = start + chunk_size

        chunk = text[start:end].strip()

        if chunk:
            chunks.append(chunk)

        start = end - overlap

    return chunks


# 2. Vector Store Class

class TFIDFVectorStore:
    def __init__(self):
        self.vectorizer = TfidfVectorizer(lowercase=True, ngram_range=(1,2), max_features=15000, sublinear_tf=True)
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
                    "score": float(scores[idx])
                })
        return results


# 3. Main QA Class

class PKKMB_QA:
    SYSTEM_PROMPT = """
    Kamu adalah asisten informasi PKKMB FATISDA.

    Jawab HANYA berdasarkan informasi pada KONTEKS.

    Aturan:
    1. Jangan menggunakan pengetahuan di luar konteks.
    2. Jika jawaban ada pada konteks, gunakan kalimat dari dokumen semirip mungkin.
    3. Jangan memparafrase jika tidak diperlukan.
    4. Jangan menambahkan opini atau penjelasan sendiri.
    5. Jika jawaban berupa daftar, tampilkan dalam bentuk poin.
    6. Jika informasi tidak ditemukan pada konteks, jawab tepat:

    "Maaf, informasi tersebut tidak ditemukan pada dokumen."

    Jawaban harus ringkas, faktual, dan mengikuti isi dokumen.
    """

    def __init__(self, api_key=None, model="llama-3.3-70b-versatile"):
        self.client = Groq(api_key=api_key or os.getenv("GROQ_API_KEY"))
        self.model = model
        self.store = TFIDFVectorStore()
        self.history = []

    def load_documents(self, folder="."):
        docs = load_all_pdfs(folder)
        self.store.add_documents(docs)

    def ask(self, question, top_k=3, use_history=True):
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
            
            print("\n==============================")
            print("PERTANYAAN :", question)

            for i, r in enumerate(results):
                print(f"\nChunk {i+1}")
                print("Source :", r["source"])
                print("Score  :", round(r["score"],4))
                print(r["text"][:300])

            print("==============================\n")

            if not results:
                answer = "Maaf, informasi tidak ditemukan di dokumen."
                sources = []
            else:
                context = "\n\n".join(r["text"] for r in results)
                unique_sources = sorted(set(str(r["source"]) for r in results))

                prompt = f"""
                Berikut adalah potongan dokumen resmi.

                {context}

                Berdasarkan dokumen di atas,
                jawablah pertanyaan berikut.

                Gunakan kalimat dari dokumen semirip mungkin.
                Jangan menambahkan informasi di luar dokumen.

                Pertanyaan:
                {question}
                """

                messages = [
                    {"role": "system", "content": self.SYSTEM_PROMPT}
                ]

                if use_history:
                    messages.extend(self.history)

                messages.append({
                    "role": "user",
                    "content": prompt
                })

                response = self.client.chat.completions.create(
                    model=self.model,
                    messages=messages,
                    temperature=0,
                    max_tokens=300,
                )

                answer = response.choices[0].message.content
                sources = unique_sources

                if use_history:
                    self.history.append({"role": "user", "content": question})
                    self.history.append({"role": "assistant", "content": answer})
        except Exception as e:
            answer = f"Terjadi kesalahan pada sistem: {e}"
            sources = []

        if not isinstance(answer, str):
            answer = str(answer)

        if not isinstance(sources, (list, tuple, set)):
            sources = [str(sources)] if sources else []

        sources = [str(s) for s in sources]

        return answer, sources

    def reset_history(self):
        self.history = []