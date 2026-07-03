import json
import pandas as pd
from rouge_score import rouge_scorer
from RAG import PKKMB_QA

# Load Ground Truth

with open("ground_truth.json", "r", encoding="utf-8") as f:
    ground_truth = json.load(f)

# Inisialisasi Chatbot

qa = PKKMB_QA()
qa.load_documents(".")

scorer = rouge_scorer.RougeScorer(
    ["rougeL"],
    use_stemmer=True
)

results = []

retrieval_hit = 0
rouge_total = 0

# Evaluasi

for i, item in enumerate(ground_truth, start=1):

    query = item["query"]
    gold_answer = item["answer"]
    gold_source = item["source"]

    # Retrieval Top-3
    
    retrieved = qa.store.retrieve(query, top_k=3)

    retrieved_sources = list(
        dict.fromkeys(
            [r["source"] for r in retrieved]
        )
    )

    hit = gold_source in retrieved_sources

    if hit:
        retrieval_hit += 1

    # Jawaban Chatbot
    
    prediction, sources = qa.ask(query, use_history=False)

    if prediction.startswith("Terjadi kesalahan"):
        print("API Error. Evaluasi dihentikan.")
        break

    rouge = scorer.score(
        gold_answer,
        prediction
    )["rougeL"].fmeasure

    rouge_total += rouge

    results.append({
        "No": i,
        "Query": query,
        "Ground Truth Source": gold_source,
        "Retrieved Sources": ", ".join(retrieved_sources),
        "Recall@3": 1 if hit else 0,
        "ROUGE-L": round(rouge,4),
        "Ground Truth": gold_answer,
        "Prediction": prediction
    })

# Hitung rata-rata

total = len(results)

avg_recall = retrieval_hit / total
avg_rouge = rouge_total / total

# Simpan CSV

df = pd.DataFrame(results)

df.to_csv(
    "evaluation_result.csv",
    index=False,
    encoding="utf-8-sig"
)

# Simpan Ringkasan

with open(
    "evaluation_summary.txt",
    "w",
    encoding="utf-8"
) as f:

    f.write("=====================================\n")
    f.write("EVALUASI RAG PKKMB FATISDA\n")
    f.write("=====================================\n\n")

    f.write(f"Jumlah Query           : {total}\n")
    f.write(f"Retrieval Recall@3     : {avg_recall:.2%}\n")
    f.write(f"Average ROUGE-L        : {avg_rouge:.2%}\n\n")

    f.write("Keterangan:\n")
    f.write("- Recall@3 mengukur apakah dokumen sumber yang benar berhasil ditemukan pada Top-3 retrieval.\n")
    f.write("- ROUGE-L mengukur kemiripan jawaban chatbot terhadap ground truth.\n")

print("\n=====================================")
print("Evaluasi selesai")
print("=====================================")
print("evaluation_result.csv berhasil dibuat")
print("evaluation_summary.txt berhasil dibuat")