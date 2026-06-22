import streamlit as st
import streamlit.components.v1 as components

from diagram import make_relationship_diagram
from file_reader import read_uploaded_file
from neo4j_store import (
    clear_graph,
    get_exact_relationships,
    get_graph_context,
    save_triples,
    test_neo4j_connection,
)
from ollama_client import answer_from_graph_with_llm, extract_triples_with_llm, test_ollama
from rule_engine import answer_question_with_rules, extract_triples_with_rules


st.set_page_config(page_title="Company Knowledge Graph RAG", layout="wide")

st.title("Company Knowledge Graph RAG")

with st.sidebar:
    st.header("Connections")
    mode = st.radio(
        "Mode",
        ["Laptop-safe mode", "Tiny Ollama mode"],
        help="Laptop-safe mode does not run a local LLM.",
    )
    model = st.text_input("Tiny Ollama model", value="qwen2.5:0.5b")

    if st.button("Test Neo4j"):
        try:
            st.success(test_neo4j_connection())
        except Exception as error:
            st.error(f"Neo4j connection failed: {error}")

    if st.button("Test Ollama"):
        try:
            test_ollama(model)
            st.success("Connected to Ollama")
        except Exception as error:
            st.error(str(error))

    if st.button("Clear Neo4j Graph"):
        clear_graph()
        st.success("Neo4j graph cleared")


upload_tab, ask_tab = st.tabs(["Upload Company Files", "Ask Questions"])


with upload_tab:
    st.subheader("Upload files")
    uploaded_files = st.file_uploader(
        "Choose company files",
        type=["txt", "md", "pdf", "docx"],
        accept_multiple_files=True,
    )

    if st.button("Extract and Store in Neo4j"):
        if not uploaded_files:
            st.warning("Upload at least one file.")
        else:
            total_saved = 0

            for uploaded_file in uploaded_files:
                try:
                    text = read_uploaded_file(uploaded_file)

                    if not text.strip():
                        st.warning(f"No readable text found in {uploaded_file.name}")
                        continue

                    if mode == "Tiny Ollama mode":
                        triples = extract_triples_with_llm(text, uploaded_file.name, model)
                    else:
                        triples = extract_triples_with_rules(text)

                    saved_count = save_triples(triples, uploaded_file.name)
                    total_saved += saved_count

                    st.success(f"{uploaded_file.name}: saved {saved_count} relationships")

                    with st.expander(f"Extracted relationships from {uploaded_file.name}"):
                        st.dataframe(triples, width="stretch")

                except Exception as error:
                    st.error(f"{uploaded_file.name}: {error}")

            st.info(f"Total relationships saved: {total_saved}")

    st.markdown("Supported files: `.txt`, `.md`, `.pdf`, `.docx`")


with ask_tab:
    st.subheader("Ask questions from Neo4j")
    question = st.text_input("Question", placeholder="Example: Which engineers in London worked on Project Atlas?")

    if st.button("Ask"):
        if not question.strip():
            st.warning("Type a question first.")
        else:
            try:
                graph_context = get_graph_context()

                if not graph_context:
                    st.warning("Neo4j has no relationships yet. Upload files first.")
                else:
                    if mode == "Tiny Ollama mode":
                        result = answer_from_graph_with_llm(question, graph_context, model)
                    else:
                        result = answer_question_with_rules(question)

                    st.markdown("Answer")
                    st.info(result["answer"])

                    st.markdown("Supporting relationships")
                    if result["relationships"]:
                        st.dataframe(result["relationships"], width="stretch")
                    else:
                        st.write("No supporting relationships returned.")

                    exact_relationships = get_exact_relationships(result["relationships"])
                    st.markdown("Relationship diagram for this question")
                    components.html(make_relationship_diagram(exact_relationships), height=450, scrolling=False)

                    with st.expander("Graph facts sent to the LLM"):
                        st.text(graph_context)

            except Exception as error:
                st.error(str(error))
