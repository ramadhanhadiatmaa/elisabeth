from sentence_transformers import SentenceTransformer
from pathlib import Path
import json, math
MODEL_NAME = "all-MiniLM-L6-v2"
model = SentenceTransformer(MODEL_NAME)
TXT_DIR = Path("data/txts")
EMB_DIR = Path("data/embeddings"); EMB_DIR.mkdir(parents=True, exist_ok=True)
BATCH=64

def chunk_text(text, max_chars=2500, overlap=300):
    chunks=[]
    i=0
    L=len(text)
    while i < L:
        chunk = text[i:i+max_chars]
        chunks.append(chunk)
        i += max_chars - overlap
    return chunks

for txt in TXT_DIR.rglob("*.txt"):
    text = txt.read_text(encoding="utf-8")
    # derive ticker & date: e.g. TLKM_2025Q2.txt
    parts = txt.stem.split("_")
    ticker = parts[0] if parts else "UNK"
    doc_date = "_".join(parts[1:]) if len(parts)>1 else "unknown"
    chunks = chunk_text(text)
    for i in range(0, len(chunks), BATCH):
        batch = chunks[i:i+BATCH]
        vecs = model.encode(batch, convert_to_numpy=True, normalize_embeddings=True)
        for j,vec in enumerate(vecs):
            emb_id = f"{ticker}_{doc_date}_{i+j}"
            meta = {"emb_id":emb_id, "ticker":ticker, "doc_date":doc_date, "chunk_idx":i+j}
            obj = {"meta":meta, "vector":vec.tolist(), "text": batch[j]}
            (EMB_DIR / f"{emb_id}.json").write_text(json.dumps(obj, ensure_ascii=False), encoding="utf-8")
    print("Embedded", txt.name, "->", len(chunks), "chunks")
