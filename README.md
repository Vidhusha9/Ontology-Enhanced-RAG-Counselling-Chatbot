# Ontology-enhanced RAG counselling chatbot (prototype)
Needs Python 3.10-3.12 and Ollama (https://ollama.com).

    ollama pull llama3.2:3b
    ollama pull nomic-embed-text
    python -m venv .venv
    .venv\Scripts\activate          (Linux/Mac: source .venv/bin/activate)
    pip install -r requirements.txt
    python src/ingest.py
    streamlit run src/app.py
    python tests/evaluate.py
