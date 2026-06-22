import re

from neo4j_store import run_query


def extract_triples_with_rules(text):
    triples = []

    person_pattern = r"([A-Z][A-Za-z]+(?: [A-Z][A-Za-z]+)+) is a[n]? ([^.\n]+?) in ([^.\n]+?)\."
    location_pattern = r"([A-Z][A-Za-z]+(?: [A-Z][A-Za-z]+)+) is located in ([^.\n]+?)\."
    project_pattern = r"([A-Z][A-Za-z]+(?: [A-Z][A-Za-z]+)+) worked on (Project [^.\n]+?)\."
    skill_pattern = r"([A-Z][A-Za-z]+(?: [A-Z][A-Za-z]+)+) uses ([^.\n]+?)\."
    owner_pattern = r"(Project [^.\n]+?) is owned by ([^.\n]+?)\."

    for person, role, department in re.findall(person_pattern, text):
        triples.append(make_triple(person, "Person", "HAS_ROLE", role, "Role"))
        triples.append(make_triple(person, "Person", "MEMBER_OF", department, "Department"))

    for person, office in re.findall(location_pattern, text):
        triples.append(make_triple(person, "Person", "LOCATED_IN", office, "Office"))

    for person, project in re.findall(project_pattern, text):
        triples.append(make_triple(person, "Person", "WORKED_ON", project, "Project"))

    for person, skill in re.findall(skill_pattern, text):
        triples.append(make_triple(person, "Person", "USES_SKILL", skill, "Skill"))

    for project, department in re.findall(owner_pattern, text):
        triples.append(make_triple(project, "Project", "OWNED_BY", department, "Department"))

    return triples


def make_triple(source, source_type, relation, target, target_type):
    return {
        "source": source.strip(),
        "source_type": source_type,
        "relation": relation,
        "target": target.strip(),
        "target_type": target_type,
    }


def answer_question_with_rules(question):
    question_lower = question.lower()
    filters = detect_filters(question_lower)

    if not filters:
        return {
            "answer": "I could not understand the question. Mention a role, office, project, department, or skill.",
            "relationships": [],
            "rows": [],
        }

    records = query_people(filters)
    rows = [dict(record) for record in records]

    if not rows:
        return {
            "answer": "I could not find this in the uploaded documents.",
            "relationships": [],
            "rows": [],
        }

    names = [row["person"] for row in rows]
    answer = ", ".join(names)
    relationships = build_supporting_relationships(rows, filters)

    return {
        "answer": answer,
        "relationships": relationships,
        "rows": rows,
    }


def detect_filters(question_lower):
    filters = {}

    office = find_entity_in_question(question_lower, "Office")
    project = find_entity_in_question(question_lower, "Project")
    department = find_entity_in_question(question_lower, "Department")
    skill = find_entity_in_question(question_lower, "Skill")

    if office:
        filters["office"] = office
    if project:
        filters["project"] = project
    if department:
        filters["department"] = department
    if skill:
        filters["skill"] = skill

    role = detect_role(question_lower)
    if role:
        filters["role"] = role

    return filters


def find_entity_in_question(question_lower, entity_type):
    query = """
    MATCH (entity:Entity)
    WHERE entity.type = $entity_type
    RETURN entity.name AS name
    ORDER BY size(entity.name) DESC
    """
    records = run_query(query, {"entity_type": entity_type})

    for record in records:
        name = record["name"]
        if name and name.lower() in question_lower:
            return name

    return None


def detect_role(question_lower):
    known_roles = ["Senior Engineer", "Machine Learning Engineer", "Data Scientist", "Engineer"]

    for role in known_roles:
        if role.lower() in question_lower:
            return role

    return None


def query_people(filters):
    cypher = "MATCH (person:Entity {type: 'Person'})\n"
    parameters = {}

    if "office" in filters:
        cypher += "MATCH (person)-[:LOCATED_IN]->(:Entity {name: $office, type: 'Office'})\n"
        parameters["office"] = filters["office"]

    if "project" in filters:
        cypher += "MATCH (person)-[:WORKED_ON]->(:Entity {name: $project, type: 'Project'})\n"
        parameters["project"] = filters["project"]

    if "department" in filters:
        cypher += "MATCH (person)-[:MEMBER_OF]->(:Entity {name: $department, type: 'Department'})\n"
        parameters["department"] = filters["department"]

    if "skill" in filters:
        cypher += "MATCH (person)-[:USES_SKILL]->(:Entity {name: $skill, type: 'Skill'})\n"
        parameters["skill"] = filters["skill"]

    if "role" in filters:
        cypher += "MATCH (person)-[:HAS_ROLE]->(role:Entity {type: 'Role'})\n"
        cypher += "WHERE toLower(role.name) CONTAINS toLower($role)\n"
        parameters["role"] = filters["role"]

    cypher += "RETURN DISTINCT person.name AS person ORDER BY person.name"
    return run_query(cypher, parameters)


def build_supporting_relationships(rows, filters):
    relationships = []

    for row in rows:
        person = row["person"]

        if "office" in filters:
            relationships.append({"source": person, "relation": "LOCATED_IN", "target": filters["office"]})

        if "project" in filters:
            relationships.append({"source": person, "relation": "WORKED_ON", "target": filters["project"]})

        if "department" in filters:
            relationships.append({"source": person, "relation": "MEMBER_OF", "target": filters["department"]})

        if "skill" in filters:
            relationships.append({"source": person, "relation": "USES_SKILL", "target": filters["skill"]})

        if "role" in filters:
            relationships.append({"source": person, "relation": "HAS_ROLE", "target": filters["role"]})

    return relationships

