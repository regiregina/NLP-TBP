# QA System PKKMB — Fakultas Sains Data

Sistem tanya-jawab otomatis berbasis NLP untuk dokumen PKKMB.
Menggunakan pendekatan **Retrieval-based QA (RAG sederhana)**.

## Pipeline
```
PDF PKKMB → Chunking → Embedding → Similarity Search → Jawaban
```

## Cara Install
```bash
pip install pdfplumber

# Opsional (lebih akurat, butuh download ~500MB):
pip install sentence-transformers faiss-cpu
```

## Cara Pakai

### Mode Demo (tanpa PDF)
```bash
python qa_system.py
```

### Mode PDF
```bash
python qa_system.py dokumen_pkkmb.pdf
```

## Dua Mode Embedding

| Mode | Library | Akurasi | Catatan |
|------|---------|---------|---------|
| TF-IDF | built-in Python | Cukup baik | Otomatis dipakai kalau HuggingFace tidak bisa diakses |
| Neural | sentence-transformers + FAISS | Lebih baik | Paham makna semantik, support Bahasa Indonesia |

## Struktur Kode

```
qa_system.py
├── load_pdf()          — ekstrak teks dari PDF
├── chunk_text()        — bagi teks jadi potongan kecil
├── TFIDFRetriever      — retriever berbasis TF-IDF
├── NeuralRetriever     — retriever berbasis dense embedding
└── PKKMBQASystem       — wrapper utama (otomatis pilih mode)
```
