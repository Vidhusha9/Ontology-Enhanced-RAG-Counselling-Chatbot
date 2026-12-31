"""Run once, and again after changing files in data/."""
from pathlib import Path
import chromadb, ollama

ROOT = Path(__file__).parent.parent

def chunks(text, size=60, overlap=15):
    words = text.split()
    for i in range(0, len(words), size - overlap):
        yield " ".join(words[i:i + size])
        if i + size >= len(words):
            break

def main():
    client = chromadb.PersistentClient(path=str(ROOT / "index"))
    if "knowledge" in [getattr(c, "name", c) for c in client.list_collections()]:
        client.delete_collection("knowledge")
    col = client.create_collection("knowledge", metadata={"hnsw:space": "cosine"})
    for f in sorted((ROOT / "data").glob("*.txt")):
        for n, chunk in enumerate(chunks(" ".join(f.read_text(encoding="utf-8").split()))):
            emb = ollama.embeddings(model="nomic-embed-text", prompt="search_document: " + chunk)["embedding"]
            col.add(ids=[f"{f.stem}-{n}"], embeddings=[emb], documents=[chunk], metadatas=[{"file": f.name}])
            print("indexed", f.stem, n)
    print("Total chunks:", col.count())

if __name__ == "__main__":
    main()



