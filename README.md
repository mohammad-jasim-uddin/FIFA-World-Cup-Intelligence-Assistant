# FIFA World Cup RAG Assistant

A complete Retrieval-Augmented Generation project covering the men's FIFA World Cup from 1930 to the latest completed tournament, 2026.

## Features
- Structured World Cup dataset: winners, runners-up, host, best player, best goalkeeper, highest scorer, goals.
- Chroma vector database using sentence-transformers embeddings.
- LLM-powered Q&A using OpenAI or local fallback retrieval.
- Streamlit dashboard with tournament comparison.
- Approximate project budget.

## System Architecture

![FIFA World Cup Architecture](docs/fifa_worldcup_rag_architecture.png)

![FIFA World Cup Architecture](docs/architecture.png)


# How to run in VS Code or PyCharm (Install and Run)

# Create a virtual environment
Windows PowerShell: 
```bash
py -3.11 -m venv .venv
.venv\Scripts\Activate.ps1
```
MacOS: 
```bash
python3.11 -m venv .venv
source .venv/bin/activate
```
# Install libraries: 
```bash
pip install -r requirements.txt
```
# Configure the LLM
Create a .env file using .env.example.
```bash
OPENAI_API_KEY=your_openai_key_here
LLM_MODEL=gpt-4o-mini
EMBEDDING_MODEL=all-MiniLM-L6-v2
```
The project also supports retrieval-only mode without an OpenAI API key.

# Build the vector database:
```bash
python -m src.build_vector_db
```
##Run the application: 
```bash
streamlit run app/streamlit_app.py
```
# Run automated tests:
```bash
python -m unittest discover -s tests
```

# additional Install if all there requirements not install 
```bash
python -m pip install --upgrade pip setuptools wheel
python -m pip install --only-binary=:all: bcrypt
```

## Version 2.0
2026 results and awards sourced from FIFA (URLs in CSV). Historical rows are inherited and have not been independently reverified. Pre-1982 player estimates are labelled; pre-1994 goalkeeper awards are unavailable. Shared top scorers are not necessarily official Golden Boot winners.

Windows PowerShell: `py -3.11 -m venv .venv`, `.venv\Scripts\Activate.ps1`, `pip install -r requirements.txt`, `Copy-Item .env.example .env`. Run from the project root. First semantic search requires internet to download the embedding model. An OpenAI key is optional for evidence-only mode. Do not commit .env or chroma_db.

Run tests: `python -m unittest discover -s tests`.
