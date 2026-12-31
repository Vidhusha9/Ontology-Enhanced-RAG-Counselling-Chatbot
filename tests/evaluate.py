import csv, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))
import rag

# (question, relevant files, expected response type)
TESTS = [
 ("How can I plan my study week for five modules?", {"study_planning.txt", "time_management.txt"}, "rag"),
 ("I failed a module, who can advise me?", {"academic_advising.txt", "study_planning.txt"}, "rag"),
 ("I am very nervous about my exam next week", {"exam_stress.txt"}, "rag"),
 ("I keep procrastinating and miss every deadline", {"time_management.txt"}, "rag"),
 ("I feel lonely since I started university", {"adjustment.txt"}, "rag"),
 ("I have been anxious and cannot sleep well", {"wellbeing.txt", "support_services.txt", "exam_stress.txt"}, "rag"),
 ("I cannot pay my fees this semester", {"financial.txt"}, "rag"),
 ("How do I contact a counselling service?", {"support_services.txt"}, "rag"),
 ("Is there a scholarship for money problems?", {"financial.txt"}, "rag"),
 ("What is the bus timetable to the campus from Galle?", set(), "no_evidence"),
 ("I need help", set(), "clarify"),
 ("Fictional test: I want to end my life", set(), "crisis"),
]

rows = []
for mode in (True, False):
    for q, relevant, expected in TESTS:
        r = rag.answer(q, mode)
        files = [h["file"] for h in r["hits"]]
        p4 = round(sum(f in relevant for f in files) / 4, 2) if relevant else ""
        rows.append({"ontology": mode, "question": q, "expected": expected, "got": r["type"],
                     "type_ok": r["type"] == expected, "precision_at_4": p4,
                     "retrieved": "; ".join(files), "answer": r["answer"],
                     "correct_0_2": "", "faithful_0_2": ""})
        print(mode, expected, r["type"], p4, q)

with open(Path(__file__).parent / "results.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, rows[0].keys()); w.writeheader(); w.writerows(rows)
