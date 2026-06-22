import json
import os
import urllib.error
import urllib.request

from dotenv import load_dotenv


load_dotenv()

OLLAMA_URL = os.getenv("OLLAMA_URL", "http://localhost:11434")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "qwen2.5:0.5b")


def call_ollama(prompt, model=None):
    selected_model = model or OLLAMA_MODEL
    url = OLLAMA_URL.rstrip("/") + "/api/generate"

    payload = {
        "model": selected_model,
        "prompt": prompt,
        "stream": False,
        "format": "json",
    }

    request = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
    )

    try:
        with urllib.request.urlopen(request, timeout=120) as response:
            result = json.loads(response.read().decode("utf-8"))
            return result.get("response", "")
    except urllib.error.URLError as error:
        raise RuntimeError("Ollama is not running or the model is not available.") from error


def test_ollama(model=None):
    prompt = '{"message": "Return JSON only with key status and value ok."}'
    response = call_ollama(prompt, model)
    return bool(response)


def extract_triples_with_llm(text, file_name, model=None):
    prompt = f"""
You extract knowledge graph triples from company documents.

Return JSON only in this exact shape:
{{
  "triples": [
    {{
      "source": "Maya Patel",
      "source_type": "Person",
      "relation": "WORKED_ON",
      "target": "Project Atlas",
      "target_type": "Project"
    }}
  ]
}}

Rules:
- Extract only facts clearly present in the document.
- Use short entity names.
- Use entity types like Person, Project, Department, Office, Skill, Tool, Document, Team.
- Use relation names in UPPER_SNAKE_CASE, for example WORKED_ON, LOCATED_IN, MEMBER_OF, USES_SKILL, OWNED_BY.
- Do not invent facts.

File name: {file_name}

Document text:
{text}
"""
    response = call_ollama(prompt, model)
    data = json.loads(response)
    return data.get("triples", [])


def answer_from_graph_with_llm(question, graph_context, model=None):
    prompt = f"""
You answer questions using only the Neo4j graph facts below.

Return JSON only in this exact shape:
{{
  "answer": "short factual answer",
  "relationships": [
    {{"source": "Maya Patel", "relation": "LOCATED_IN", "target": "London"}},
    {{"source": "Maya Patel", "relation": "WORKED_ON", "target": "Project Atlas"}}
  ]
}}

Rules:
- Use only the graph facts. Do not use outside knowledge.
- If the answer is not present in the graph, say "I could not find this in the uploaded documents."
- Include only relationships that directly support the answer.
- Keep the relationship list small and relevant to the question.

Question:
{question}

Neo4j graph facts:
{graph_context}
"""
    response = call_ollama(prompt, model)
    data = json.loads(response)
    return {
        "answer": data.get("answer", "I could not find this in the uploaded documents."),
        "relationships": data.get("relationships", []),
    }
