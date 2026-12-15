"""Read the physical relationships, navigate feedback loops and bind release obligations."""

import json
from collections import deque
from pathlib import Path

from .integration import require

TOPICS = Path("data/bhsm_system.json")
MATRIX = Path("artifacts/BHSM_PHYSICAL_COMPLETENESS_MATRIX.json")
NOTES = Path("docs/BHSM_RESEARCH.md")
SNAPSHOT = Path("artifacts/systems/baseline.json")
CHECKS = {
    "action": ["action", "domain"], "event": ["event"],
    "envelope": ["family.modes"], "families": ["family.modes", "family.tree_ratios"],
    "fields": ["matter.hypercharge", "matter.anomaly_residuals"],
    "charged": ["family.kernel", "charged_comparison"], "magnetic": ["family.kernel.physical_F2"],
    "strong": ["matter.baryon_transition_control"], "capture": ["matter.material.capture_residual", "capture"],
    "neutral": ["capture.central_phase_changes_flavor", "capture.current_modes"],
    "atoms": ["matter.material"], "molecules": ["matter.material.hydrogen_molecule"],
    "thermal": ["cycle.expanding_cell"], "optics": ["gravity"],
    "cosmos": ["cycle.contrast", "cycle.uniform_offset"], "cycle": ["cycle.global_release_epoch"],
}


def route(index, start, end):
    """Shortest declared connection path. It confers no validity on any transfer."""
    if start not in index or end not in index:
        raise KeyError("unknown topic")
    pending = deque([[start]])
    seen = {start}
    while pending:
        path = pending.popleft()
        if path[-1] == end:
            return path
        for target in index[path[-1]]["outputs"]:
            if target not in seen:
                seen.add(target)
                pending.append(path + [target])
    return []


def validate(book, matrix):
    require(book["schema"] == 1 and book["milestone"], "unrecognized milestone")
    index = {t["id"]: t for t in book["topics"]}
    require(len(index) == len(book["topics"]) and set(CHECKS) <= index.keys(), "topic identities")
    for key, row in index.items():
        require(key.isascii() and key.isalpha() and key.islower(), "invalid topic key")
        require(all(isinstance(row.get(k), str) and row[k].strip()
                    for k in ("title", "question", "requires", "result", "next", "test")), key)
        require(row["status"] in {"definition", "conditional", "comparison", "proposal"}, key)
        edges = row["outputs"]
        require(edges and key not in edges and edges.keys() <= index.keys()
                and all(isinstance(x, str) and x.strip() for x in edges.values()), "bad link from " + key)
    require(all(route(index, "core", key) and route(index, key, "research") for key in index),
            "disconnected physical topic")
    obligations = {row["id"]: row["prediction_classification"] for row in matrix["records"]}
    require(matrix["validation_passed"] is True and len(obligations) == len(matrix["records"])
            and obligations.keys() == book["requirements"].keys(), "release coverage mismatch")
    for names in book["requirements"].values():
        require(names and set(names) <= index.keys() and len(set(names)) == len(names),
                "unresolved release topic")
    return index, obligations


def load(root):
    book, matrix = [json.loads((root / path).read_bytes()) for path in (TOPICS, MATRIX)]
    index, obligations = validate(book, matrix)
    return book, index, obligations, matrix["FULL_BHSM_COMPLETE"]


def detail(book, index, key):
    """A self-contained continuation record, with incoming and outgoing physical quantities."""
    return dict(index[key],
                receives={k: v["outputs"][key] for k, v in index.items() if key in v["outputs"]},
                related_requirements=[k for k, v in book["requirements"].items() if key in v],
                baseline_fields=CHECKS.get(key, []))


def document(book, index, obligations):
    def link(k):
        return "[" + index[k]["title"] + "](#" + k + ")"

    lines = [
        "# BHSM research questions", "",
        "[System overview](BHSM_SYSTEM.md) · [Continuation instructions](BHSM_CONTINUE.md)", "",
        "Each connection names what another calculation would need. A connection can carry a "
        "question, a hypothesis or a checked quantity. Following a link does not establish "
        "the physical transfer. The status applies to the result described in that entry.", "",
        "Generated from the [research record](../data/bhsm_system.json) by "
        + chr(96) + "python scripts/bhsm_system.py --write" + chr(96) + ".", "",
    ]
    keys = list(index)
    for i in range(0, len(keys), 5):
        lines.extend([" · ".join(link(k) for k in keys[i:i+5]), ""])
    for key in keys:
        t = detail(book, index, key)
        lines.extend([f'<a id="{key}"></a>', "", "## " + t["title"], "", "**" + t["question"] + "**", "",
                      "**Assumptions.** " + t["requires"], "",
                      "**" + t["status"].capitalize() + ".** " + t["result"], "",
                      "**Next calculation.** " + t["next"], "", "**Check.** " + t["test"], "",
                      "Receives from " + ", ".join(link(n) for n in t["receives"]) + ".", ""])
        for target, what in t["outputs"].items():
            lines.append("- To " + link(target) + " · " + what)
        lines.append("")
    lines.extend(["## Formal release requirements", "",
                  "These are cross-references to the [existing physical matrix]"
                  "(../artifacts/BHSM_PHYSICAL_COMPLETENESS_MATRIX.json). "
                  "A topic can support several requirements. The wider cosmology and philosophy "
                  "questions retain their own tests.", "",
                  "| Required result | Related research | Recorded classification |",
                  "|---|---|---|"])
    for key, value in obligations.items():
        labels = ", ".join(link(n) for n in book["requirements"][key])
        lines.append("| " + key.replace("_", " ").lower() + " | " + labels + " | "
                     + value.replace("_", " ").lower() + " |")
    return "\n".join(lines) + "\n"


def snapshot(book, index, obligations, complete, results):
    for fields in CHECKS.values():
        for field in fields:
            value = results
            for name in field.split("."):
                value = value[name]
    return {"milestone": book["milestone"], "topics": len(index),
            "connections": sum(len(v["outputs"]) for v in index.values()),
            "release_classifications": obligations, "FULL_BHSM_COMPLETE": complete,
            "scope": "Structural and conditional checks with a separate historical comparison",
            "results": results}
