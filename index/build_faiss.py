import faiss, numpy as np, json
from pathlib import Path
EMB_DIR = Path("data/embeddings")
INDEX_PATH = Path("data/faiss.index")
IDMAP_PATH = Path("data/id_map.json")
D = 384  # dim for all-MiniLM-L6-v2

files = sorted(list(EMB_DIR.glob("*.json")))
if not files:
    print("No embeddings found"); raise SystemExit

vecs = []
ids = []
for f in files:
    d = json.loads(f.read_text(encoding="utf-8"))
    vecs.append(d["vector"])
    ids.append(d["meta"]["emb_id"])

mat = np.vstack(vecs).astype('float32')
index = faiss.IndexFlatIP(D)   # use inner-product on normalized vectors ~ cosine
index.add(mat)
faiss.write_index(index, str(INDEX_PATH))
IDMAP_PATH.write_text(json.dumps(ids), encoding="utf-8")
print("Index built:", INDEX_PATH, "vectors:", len(ids))
