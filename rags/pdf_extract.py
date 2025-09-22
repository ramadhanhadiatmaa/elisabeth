import fitz
from pathlib import Path
PDF_DIR = Path("data/pdfs")
OUT_DIR = Path("data/txts"); OUT_DIR.mkdir(parents=True, exist_ok=True)

def extract(pdf_path):
    doc = fitz.open(pdf_path)
    texts=[]
    for page in doc:
        texts.append(page.get_text("text"))
    return "\n".join(texts)

for pdf in PDF_DIR.rglob("*.pdf"):
    txt = extract(pdf)
    out = OUT_DIR / (pdf.stem + ".txt")
    out.write_text(txt, encoding="utf-8")
    print("Extracted", out)
