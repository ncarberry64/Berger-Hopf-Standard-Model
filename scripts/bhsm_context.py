"""Find passages for a discussion or prepare a portable BHSM reading packet."""
import argparse
import json
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from research.bhsm_context.corpus import search


# Keep the selection deliberate. Do not copy private folders or working transcripts.
READING = (
    "BHSM_WORKING_CONTEXT", "BHSM_FLOW_RECALL", "BHSM_SYSTEM", "BHSM_NIGHTCRAWLER",
    "BHSM_HANDEDNESS", "BHSM_BERGER_HOPF", "BHSM_LEPTON_ENVIRONMENT", "BHSM_SHAPE_RESPONSE",
    "BHSM_EXPERIMENTS", "BHSM_ELECTRON_INTEGRATION", "electron_profile", "electron_observer",
    "BHSM_SIXTH_BALANCE", "sixth_balance", "overlap_budget",
    "BHSM_PARENT_FRAME", "parent_frame",
    "BHSM_FIFTH_RETURN", "fifth_return",
    "BHSM_FOURTH_MEAN", "fourth_mean",
    "BHSM_EVEN_RESPONSE", "even_response",
    "BHSM_FINITE_INDUCTION", "finite_induction",
    "BHSM_INDUCTION_PASSAGE", "induction_passage", "induction_leg",
    "BHSM_HARMONIC_CONTACT", "harmonic_relations",
    "BHSM_THREE_MODE", "triad_response", "triad_optical", "triad_stability",
    "BHSM_REPLACEMENT_WORK", "replacement_balance", "replacement_optical", "replacement_cut",
    "BHSM_MOVING_ASSOCIATION", "association_rest", "association_slip", "association_knot",
    "association_exchange",
    "BHSM_RECIPROCAL_FLOW", "contact_history", "contact_balance", "contact_release",
    "BHSM_MOVING_SUPPORT", "moving_momentum", "moving_flux",
    "electron_sky", "electron_knot", "electron_exchange",
)


def questions():
    file = ROOT/"research/bhsm_context/questions.jsonl"
    for line in file.read_text(encoding="utf8").splitlines():
        row = json.loads(line)
        p = ROOT/row["source"]
        if p.resolve().parent != ROOT/"docs" or p.suffix != ".md" or not p.is_file():
            raise ValueError(row["source"])
        yield row


def packet(revision):
    """Render selected project sources and short concept checks for chats without repo access."""
    parts = ["# Norman P. Carberry's BHSM | Research partner reading packet",
             f"Checkout at {revision}. Check for subsequent corrections before resuming a calculation.",
             "The following material is a selection from the Berger–Hopf Standard Model project. "
             "It includes summaries of Norman's books and working research. The full manuscripts, "
             "raw numerical states and other linked files remain in their original locations. "
             "Paths are repository references. Distinguish the author's ideas, conditional models "
             "and empirical results. The question answers are editorial summaries.",
             "## Reading order"]
    parts.append("\n".join(f"{i}. docs/{name}.md" for i, name in enumerate(READING, 1)))
    for name in READING:
        p = ROOT/"docs"/(name+".md")
        if p.is_symlink():
            raise ValueError(name)
        parts.extend(["---", f"Source file · docs/{p.name}", p.read_text(encoding="utf8").strip()])
    parts.extend(["---", "## Discussion questions and source references"])
    for row in questions():
        parts.extend(["### "+row["question"], row["answer"], "Source · "+row["source"]])
    return "\n\n".join(parts)+"\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("query", nargs="?")
    parser.add_argument("--packet", type=Path, help="write a new Markdown file")
    args = parser.parse_args()
    if bool(args.query) == bool(args.packet):
        parser.error("Supply a question or a destination for --packet")
    if args.packet:
        revision = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip()
        dirty = subprocess.check_output(["git", "status", "--porcelain", "--", "docs", "research/bhsm_context"],
                                        cwd=ROOT, text=True)
        data = packet(revision+(" with working changes" if dirty else ""))
        with args.packet.open("x", encoding="utf8", newline="\n") as f:
            f.write(data)
        print(args.packet.resolve())
        return
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf8")
    for item in search(args.query, limit=5):
        print(item["path"], "·", item["heading"])
        print(item["text"], end="\n\n")


if __name__ == "__main__":
    main()
