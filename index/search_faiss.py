import faiss, numpy as np, json
from sentence_transformers import SentenceTransformer
from pathlib import Path

INDEX_PATH = "data/faiss.index"
IDMAP_PATH = "data/id_map.json"
EMB_DIR = Path("data/embeddings")
MODEL_NAME = "all-MiniLM-L6-v2"
model = SentenceTransformer(MODEL_NAME)
index = faiss.read_index(INDEX_PATH)
id_map = json.loads(Path(IDMAP_PATH).read_text(encoding="utf-8"))

def query_index(query, top_k=8):
    q_vec = model.encode([query], convert_to_numpy=True, normalize_embeddings=True)
    D,I = index.search(q_vec, top_k)
    results=[]
    for pos,score in zip(I[0].tolist(), D[0].tolist()):
        emb_id = id_map[pos]
        meta = json.loads((EMB_DIR / f"{emb_id}.json").read_text(encoding="utf-8"))["meta"]
        text = json.loads((EMB_DIR / f"{emb_id}.json").read_text(encoding="utf-8"))["text"]
        results.append({"emb_id":emb_id,"meta":meta,"text":text,"score":float(score)})
    return results

if __name__=="__main__":
    r = query_index("revenue growth TLKM", top_k=6)
    for e in r: print(e["emb_id"], e["score"])
