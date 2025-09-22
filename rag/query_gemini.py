# rag/query_gemini.py
import os
import pickle
import faiss
from sentence_transformers import SentenceTransformer
from google import genai  # pip install google-genai
from dotenv import load_dotenv  # <--- tambahkan ini

# === Load .env ===
load_dotenv()

# === Konfigurasi ===
INDEX_DIR = "rag/index"
EMBED_MODEL = "sentence-transformers/all-MiniLM-L6-v2"

# === Load FAISS + Metadata ===
def load_index(ticker):
    index_path = os.path.join(INDEX_DIR, f"{ticker}.index")
    meta_path = os.path.join(INDEX_DIR, f"{ticker}_meta.pkl")

    if not os.path.exists(index_path) or not os.path.exists(meta_path):
        raise FileNotFoundError(f"Tidak ada index untuk {ticker}, jalankan pdf_ingest.py dulu.")

    index = faiss.read_index(index_path)
    with open(meta_path, "rb") as f:
        meta = pickle.load(f)
    return index, meta

# === Cari top-k dokumen ===
def search_chunks(query, index, meta, model, k=5):
    q_emb = model.encode([query], convert_to_numpy=True)
    D, I = index.search(q_emb, k)
    results = []
    for idx in I[0]:
        results.append(meta["chunks"][idx])
    return results

# === Query ke Gemini ===
def ask_gemini(prompt, context):
    client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])
    model = "gemini-2.5-flash"  # bisa disesuaikan
    full_prompt = f"""
Anda adalah analis saham. Gunakan konteks laporan keuangan berikut untuk menjawab pertanyaan.

Konteks:
{context}

Pertanyaan:
{prompt}
"""
    resp = client.models.generate_content(model=model, contents=full_prompt)
    return resp.text

# === CLI ===
if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--ticker", required=True, help="Kode saham, contoh: TLKM")
    parser.add_argument("--q", required=True, help="Pertanyaan user")
    args = parser.parse_args()

    # load
    model = SentenceTransformer(EMBED_MODEL)
    index, meta = load_index(args.ticker)

    # search
    chunks = search_chunks(args.q, index, meta, model)
    context = "\n\n".join(chunks)

    # ask gemini
    answer = ask_gemini(args.q, context)
    print("=== Jawaban Gemini ===")
    print(answer)
