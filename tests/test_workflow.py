"""Sanity checks so a broken workflow export never gets committed."""

import json
from pathlib import Path

WF = json.loads(Path("workflows/internship_search.json").read_text())
NAMES = {n["name"] for n in WF["nodes"]}


def test_every_connection_points_to_a_real_node():
    for source, outputs in WF["connections"].items():
        assert source in NAMES
        for branch in outputs["main"]:
            for target in branch:
                assert target["node"] in NAMES


def test_every_node_is_reachable_from_the_trigger():
    reached, frontier = set(), ["Every 12 Hours"]
    while frontier:
        node = frontier.pop()
        reached.add(node)
        for branch in WF["connections"].get(node, {}).get("main", []):
            frontier += [t["node"] for t in branch if t["node"] not in reached]
    assert reached == NAMES


def test_no_real_secrets_committed():
    text = Path("workflows/internship_search.json").read_text()
    assert "YOUR_GOOGLE_SHEET_ID" in text and "YOUR_EMAIL@example.com" in text
