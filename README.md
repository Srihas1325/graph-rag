# Company Knowledge Graph RAG

This is a free Streamlit + Neo4j project.

By default it runs in **Laptop-safe mode**, which does not load a local LLM. This is better for low-memory laptops.

It lets you:

- Upload company files: `.txt`, `.md`, `.pdf`, `.docx`
- Extract relationships from company files
- Store relationships in Neo4j
- Ask questions in English
- Show only the relationships used to answer that question
- Optionally use a tiny local Ollama model

## Setup

Install dependencies:

```bash
cd "/Users/srihasmanyam/Documents/graph rag"
source .venv/bin/activate
pip install -r requirements.txt
```

Create `.env`:

```bash
cp .env.example .env
```

Edit `.env` with your Neo4j password:

```env
NEO4J_URI=neo4j://127.0.0.1:7687
NEO4J_USERNAME=neo4j
NEO4J_PASSWORD=your_password
OLLAMA_URL=http://localhost:11434
OLLAMA_MODEL=qwen2.5:0.5b
```

## Recommended Mode

Use **Laptop-safe mode** in the Streamlit sidebar.

This avoids running large models and should not freeze your laptop.

## Optional Tiny Free LLM

Only use this if your laptop can handle it.

Try a very small model instead of an 8B model:

```bash
ollama run qwen2.5:0.5b
```

Then choose **Tiny Ollama mode** in the Streamlit sidebar and set:

```text
qwen2.5:0.5b
```

Do not use 8B models on your laptop if it freezes.

## Run App

```bash
streamlit run app.py
```

Open:

```text
http://localhost:8501
```

## How It Works

1. Uploaded files are converted to text.
2. The app extracts graph triples like:

```text
Maya Patel - WORKED_ON -> Project Atlas
Maya Patel - LOCATED_IN -> London
```

3. Neo4j stores those triples as nodes and relationships.
4. When you ask a question, the app fetches graph facts from Neo4j.
5. The app answers using Neo4j graph facts.
6. The app draws only the relationships used in that answer.
