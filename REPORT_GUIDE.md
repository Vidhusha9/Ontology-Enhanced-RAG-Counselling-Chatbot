# Report plan (max 25 pages). Write in your own words, with your own results.
1. Title: assignment title, name, registration number, module, date.
2. Abstract and objectives: problem, solution, the 7 objectives, main results.
3. Requirements and architecture: diagram: question > safety check > ontology > filtered retrieval > llama3.2 > answer.
4. Knowledge base and RAG: the 8 documents, cleaning (whitespace), 60-word chunks with 15 overlap, nomic-embed-text, ChromaDB, cosine, top 4, threshold. Screenshot E3, E4.
5. Ollama: why llama3.2:3b, temperature 0.2. E2: `ollama list` and `ollama ps` while answering.
6. Ontology: classes, relationships, properties, instances, diagram. E5.
7. Implementation: app.py, rag.py, onto.py, workflow. E1, E7.
8. Testing: table from results.csv, mean Precision@4, type accuracy, your 0-2 scores, with vs without ontology (E6), failures, E8.
9. Privacy and safety: no chat saved to disk by the app, fictional tests, referral rule. Limits: English keyword matching misses other wording and Sinhala/Tamil.
10. Conclusion and future work.
11. References (check each one yourself): Lewis et al. 2020, "Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks"; Gruber 1993, "A translation approach to portable ontology specifications"; docs for Ollama, ChromaDB, RDFLib, Streamlit. Links: GitHub repo, .ttl file, data folder, results.csv, README.
State that AI assistance was used, as your university policy requires.
