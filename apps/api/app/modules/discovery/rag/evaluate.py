import json
import sys
from datetime import date
from pathlib import Path

from app.modules.discovery.rag.ingest import clean_text
from app.modules.discovery.rag.retrieve import retrieve, status

QUESTIONS_FILE = Path(__file__).resolve().parent / "eval_questions.json"
README_FILE = Path(__file__).resolve().parent / "README.md"
START = "<!-- results start -->"
END = "<!-- results end -->"


def is_relevant(text, expected):
    lowered = clean_text(text).lower()
    for term in expected:
        if term.lower() in lowered:
            return True
    return False


def evaluate(questions=None, k=3, directory=None, folder=None):
    if questions is None:
        questions = json.loads(QUESTIONS_FILE.read_text(encoding="utf-8"))["questions"]
    rows = []
    hits = 0
    relevant_total = 0
    for item in questions:
        snippets = retrieve(item["question"], k, directory, folder)
        flags = [is_relevant(snippet.text, item["expected"]) for snippet in snippets]
        if any(flags):
            hits = hits + 1
        relevant_total = relevant_total + sum(flags)
        rows.append(
            {
                "id": item["id"],
                "language": item["language"],
                "question": item["question"],
                "relevantInTop": sum(flags),
                "sources": [snippet.source + " p." + str(snippet.page) for snippet in snippets],
            }
        )
    count = max(1, len(questions))
    return {
        "hitRate": round(hits / count, 2),
        "precision": round(relevant_total / (count * k), 2),
        "k": k,
        "rows": rows,
    }


def markdown(result, info):
    lines = [
        "Model: "
        + str(info.get("model"))
        + " · chunks: "
        + str(info.get("chunks"))
        + " · documents: "
        + ", ".join(info.get("documents", [])),
        "",
        "| Id | Lang | Question | Relevant in top " + str(result["k"]) + " | Sources |",
        "|---|---|---|---|---|",
    ]
    for row in result["rows"]:
        lines.append(
            "| "
            + row["id"]
            + " | "
            + row["language"]
            + " | "
            + row["question"]
            + " | "
            + str(row["relevantInTop"])
            + " | "
            + "; ".join(row["sources"])
            + " |"
        )
    lines.append("")
    lines.append(
        "Questions with at least one relevant result: "
        + str(int(result["hitRate"] * 100))
        + "% · precision@"
        + str(result["k"])
        + ": "
        + str(result["precision"])
    )
    return "\n".join(lines)


def write_results(text):
    readme = README_FILE.read_text(encoding="utf-8")
    before = readme.split(START)[0]
    after = readme.split(END)[1]
    README_FILE.write_text(before + START + "\n" + text + "\n" + END + after, encoding="utf-8")


if __name__ == "__main__":
    info = status()
    if not info.get("ready"):
        print("The index is empty. Put the governance PDFs in apps/api/data/docs and run again.", info)
        sys.exit(1)
    text = "Run: " + date.today().isoformat() + " · " + markdown(evaluate(), info)
    print(text)
    if "--write" in sys.argv:
        write_results(text)
        print("wrote", README_FILE)
