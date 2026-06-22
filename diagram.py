import math


def make_relationship_diagram(relationships):
    if not relationships:
        return "<p>No supporting relationships to draw for this question.</p>"

    nodes = {}
    edges = []

    for item in relationships:
        nodes[item["source_id"]] = {
            "id": item["source_id"],
            "name": item["source"],
            "type": item["source_type"],
        }
        nodes[item["target_id"]] = {
            "id": item["target_id"],
            "name": item["target"],
            "type": item["target_type"],
        }
        edges.append(
            {
                "source": item["source_id"],
                "target": item["target_id"],
                "relation": item["relation"],
            }
        )

    node_list = list(nodes.values())
    width = 900
    height = 420
    center_x = width / 2
    center_y = height / 2
    radius = 145

    colors = {
        "Person": "#F2D16B",
        "Project": "#55DDE0",
        "Department": "#9AD2CB",
        "Office": "#B8E986",
        "Skill": "#C8B6FF",
        "Tool": "#FFB4A2",
        "Team": "#A0C4FF",
    }

    positions = {}
    for index, node in enumerate(node_list):
        angle = (2 * math.pi * index) / len(node_list)
        positions[node["id"]] = {
            "x": center_x + radius * math.cos(angle),
            "y": center_y + radius * math.sin(angle),
        }

    svg = [
        f'<svg viewBox="0 0 {width} {height}" width="100%" height="{height}" xmlns="http://www.w3.org/2000/svg">',
        '<rect width="100%" height="100%" fill="#121417" rx="8" />',
        "<defs>",
        '<marker id="arrow" markerWidth="10" markerHeight="10" refX="8" refY="3" orient="auto">',
        '<path d="M0,0 L0,6 L9,3 z" fill="#B8B8B8" />',
        "</marker>",
        "</defs>",
    ]

    for edge in edges:
        source = positions[edge["source"]]
        target = positions[edge["target"]]
        mid_x = (source["x"] + target["x"]) / 2
        mid_y = (source["y"] + target["y"]) / 2
        svg.append(
            f'<line x1="{source["x"]}" y1="{source["y"]}" x2="{target["x"]}" y2="{target["y"]}" '
            'stroke="#B8B8B8" stroke-width="2" marker-end="url(#arrow)" />'
        )
        svg.append(
            f'<text x="{mid_x}" y="{mid_y - 8}" fill="#FFFFFF" font-size="12" text-anchor="middle">'
            f'{edge["relation"]}</text>'
        )

    for node in node_list:
        position = positions[node["id"]]
        color = colors.get(node["type"], "#E8E8E8")
        svg.append(
            f'<circle cx="{position["x"]}" cy="{position["y"]}" r="34" fill="{color}" stroke="#222" stroke-width="2" />'
        )
        svg.append(
            f'<text x="{position["x"]}" y="{position["y"] + 5}" fill="#111" font-size="11" text-anchor="middle">'
            f'{node["type"]}</text>'
        )
        svg.append(
            f'<text x="{position["x"]}" y="{position["y"] + 55}" fill="#FFFFFF" font-size="13" text-anchor="middle">'
            f'{node["name"]}</text>'
        )

    svg.append("</svg>")
    return "\n".join(svg)

