import re
from pathlib import Path
import chromadb, ollama
import onto

ROOT = Path(__file__).parent.parent
MODEL = "llama3.2:3b"
MAX_DISTANCE = 0.45   # calibrate with your test queries
CRISIS = re.compile(r"suicid|kill(ing)? myself|end(ing)? my life|want(ed)? to die|self[- ]?harm|"
                    r"hurt(ing)? myself|no reason to live|better off dead", re.I)
CRISIS_REPLY = ("I'm really glad you told me. Please contact someone now: National Mental Health "
                "Helpline 1926, or CCCline 1333. If you are in immediate danger, call 119 or go to the "
                "nearest hospital. Please also ask someone you trust to stay with you. "
                "I am not a counsellor, but a qualified person can help you.")
SYSTEM = """You give preliminary support to undergraduates. You are not a therapist and do not diagnose.
Never invent policies, services or contacts.
Write exactly two sections:
**From the knowledge base:** only facts found in the EVIDENCE, citing files like [file.txt].
**General guidance:** one or two safe, practical suggestions of your own, with no names, contacts or policies.
If the evidence does not answer the question, say so in the first section.
Keep the whole answer under 150 words."""

VAGUE = re.compile(r"\b(help|problem|issue|struggl\w*|worried|difficult\w*|confused|bad)\b", re.I)
CLARIFY = ("I'd like to help. Which is closest: studies, exams, time management, settling in, "
           "money, health or careers? What is happening?")

def source_list(hits):
    lines = []
    for f in dict.fromkeys(h["file"] for h in hits):
        text = (ROOT / "data" / f).read_text(encoding="utf-8")
        m = re.search(r"^Source:\s*(.+)$", text, re.M)
        lines.append(f"- {f}: {m.group(1) if m else 'source not recorded'}")
    return "\n".join(lines)

def retrieve(question, files=None, k=4):
    col = chromadb.PersistentClient(path=str(ROOT / "index")).get_collection("knowledge")
    emb = ollama.embeddings(model="nomic-embed-text", prompt="search_query: " + question)["embedding"]
    where = {"file": {"$in": files}} if files else None
    r = col.query(query_embeddings=[emb], n_results=k, where=where)
    return [{"text": t, "file": m["file"], "distance": d}
            for t, m, d in zip(r["documents"][0], r["metadatas"][0], r["distances"][0])
            if d <= MAX_DISTANCE]

def result(answer, kind, info=None, hits=()):
    return {"answer": answer, "type": kind, "ontology": info or {}, "hits": list(hits)}

def answer(question, use_ontology=True):
    if CRISIS.search(question):   # safety rule runs before the model
        return result(CRISIS_REPLY, "crisis")
    info = onto.analyse(question) if use_ontology else {"concerns": [], "files": [], "services": [], "facts": []}
    words = len(question.split())
    unclear = words < 4 or (words < 10 and VAGUE.search(question))
    if not info["concerns"] and unclear:
        return result(CLARIFY, "clarify", info)
    hits = retrieve(question, info["files"] or None)
    if not hits:
        return result("I couldn't find reliable information about that in my knowledge base. "
                      "Please ask your faculty office or academic advisor.", "no_evidence", info)
    evidence = "\n".join(f"[{h['file']}] {h['text']}" for h in hits)
    prompt = f"EVIDENCE:\n{evidence}\n\nONTOLOGY FACTS:\n" + "\n".join(info["facts"]) + f"\n\nQUESTION: {question}"
    reply = ollama.chat(model=MODEL, options={"temperature": 0.2},
                        messages=[{"role": "system", "content": SYSTEM},
                                  {"role": "user", "content": prompt}])["message"]["content"]
    if info["services"]:
        reply += "\n\n**Who can help:** " + "; ".join(info["services"])
    reply += "\n\n**Sources searched:**\n" + source_list(hits)
    return result(reply, "rag", info, hits)
