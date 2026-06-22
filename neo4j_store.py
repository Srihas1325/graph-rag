import os
import re

from dotenv import load_dotenv
from neo4j import GraphDatabase


load_dotenv()

NEO4J_URI = os.getenv("NEO4J_URI")
NEO4J_USERNAME = os.getenv("NEO4J_USERNAME")
NEO4J_PASSWORD = os.getenv("NEO4J_PASSWORD")


def get_driver():
    return GraphDatabase.driver(NEO4J_URI, auth=(NEO4J_USERNAME, NEO4J_PASSWORD))


def run_query(query, parameters=None):
    driver = get_driver()
    with driver.session() as session:
        records = list(session.run(query, parameters or {}))
    driver.close()
    return records


def test_neo4j_connection():
    records = run_query("RETURN 'Connected to Neo4j' AS message")
    return records[0]["message"]


def clear_graph():
    run_query("MATCH (n) DETACH DELETE n")


def clean_relation_name(relation):
    relation = relation.upper().strip()
    relation = re.sub(r"[^A-Z0-9_]+", "_", relation)
    relation = re.sub(r"_+", "_", relation).strip("_")
    return relation or "RELATED_TO"


def save_triples(triples, file_name):
    saved_count = 0

    for triple in triples:
        source = triple.get("source")
        target = triple.get("target")
        relation = clean_relation_name(triple.get("relation", "RELATED_TO"))

        if not source or not target:
            continue

        query = f"""
        MERGE (source:Entity {{name: $source}})
        SET source.type = $source_type
        MERGE (target:Entity {{name: $target}})
        SET target.type = $target_type
        MERGE (source)-[relationship:{relation}]->(target)
        SET relationship.source_file = $file_name
        """
        run_query(
            query,
            {
                "source": source,
                "source_type": triple.get("source_type", "Entity"),
                "target": target,
                "target_type": triple.get("target_type", "Entity"),
                "file_name": file_name,
            },
        )
        saved_count += 1

    return saved_count


def get_graph_context(limit=500):
    query = """
    MATCH (source:Entity)-[relationship]->(target:Entity)
    RETURN
      source.name AS source,
      source.type AS source_type,
      type(relationship) AS relation,
      target.name AS target,
      target.type AS target_type,
      relationship.source_file AS source_file
    ORDER BY source.name
    LIMIT $limit
    """
    records = run_query(query, {"limit": limit})
    lines = []

    for record in records:
        lines.append(
            f"{record['source']} ({record['source_type']}) "
            f"-[{record['relation']}]-> "
            f"{record['target']} ({record['target_type']}) "
            f"source: {record['source_file']}"
        )

    return "\n".join(lines)


def get_exact_relationships(relationships):
    found = []

    for relationship in relationships:
        source = relationship.get("source")
        target = relationship.get("target")
        relation = clean_relation_name(relationship.get("relation", ""))

        if not source or not target or not relation:
            continue

        query = """
        MATCH (source:Entity {name: $source})-[relationship]->(target:Entity {name: $target})
        WHERE type(relationship) = $relation
        RETURN
          elementId(source) AS source_id,
          source.name AS source,
          source.type AS source_type,
          type(relationship) AS relation,
          elementId(target) AS target_id,
          target.name AS target,
          target.type AS target_type
        """
        records = run_query(query, {"source": source, "target": target, "relation": relation})

        for record in records:
            found.append(dict(record))

    return found

