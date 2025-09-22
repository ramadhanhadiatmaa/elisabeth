# ingest/pdf_ingest.py
import os
import argparse
import glob
import faiss
import pickle
from PyPDF2 import PdfReader
from sentence_transformers import SentenceTransformer

# === Konfigurasi ===
DATA_DIR = "data/pdfs"
INDEX_DIR = "rag/index"
EMBED_MODEL = "sentence-transformers/all-MiniLM-L6-v2"

# === Fungsi untuk ekstrak teks dari PDF ===
def extract_text_from_pdf(pdf_path):
    reader = PdfReader(pdf_path)
    text = []
    for page in reader.pages:
        content = page.extract_text()
        if content:
            text.append(content)
    return "\n".join(text)

# === Fungsi untuk split teks jadi chunk kecil ===
def chunk_text(text, chunk_size=500, overlap=50):
    words = text.split()
    chunks = []
    i = 0
    while i < len(words):
        chunk = words[i:i+chunk_size]
        chunks.append(" ".join(chunk))
        i += chunk_size - overlap
    return chunks

# === Main pipeline untuk satu ticker ===
def ingest_pdfs_for_ticker(ticker):
    pdf_folder = os.path.join(DATA_DIR, ticker)
    if not os.path.exists(pdf_folder):
        raise FileNotFoundError(f"Tidak ada folder PDF untuk {ticker}: {pdf_folder}")

    pdf_files = glob.glob(os.path.join(pdf_folder, "*.pdf"))
    if not pdf_files:
        raise FileNotFoundError(f"Tidak ada file PDF ditemukan di {pdf_folder}")

    print(f"📄 Memproses {len(pdf_files)} PDF untuk {ticker}...")

    # Load model embedding
    model = SentenceTransformer(EMBED_MODEL)

    all_chunks = []
    sources = []
    for pdf_file in pdf_files:
        text = extract_text_from_pdf(pdf_file)
        chunks = chunk_text(text)
        all_chunks.extend(chunks)
        sources.extend([pdf_file] * len(chunks))

    print(f"➡️ Total chunks: {len(all_chunks)}")

    # Buat embedding
    embeddings = model.encode(all_chunks, convert_to_numpy=True)

    # Buat FAISS index
    dim = embeddings.shape[1]
    index = faiss.IndexFlatL2(dim)
    index.add(embeddings)

    # Simpan index + metadata
    os.makedirs(INDEX_DIR, exist_ok=True)
    faiss.write_index(index, os.path.join(INDEX_DIR, f"{ticker}.index"))

    with open(os.path.join(INDEX_DIR, f"{ticker}_meta.pkl"), "wb") as f:
        pickle.dump({"chunks": all_chunks, "sources": sources}, f)

    print(f"✅ Index untuk {ticker} berhasil disimpan di {INDEX_DIR}/")

# === CLI ===
if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--ticker", required=True, help="Kode saham, contoh: TLKM")
    args = parser.parse_args()

    ingest_pdfs_for_ticker(args.ticker)
