"""Command line demo.

Usage:
  python3 src/cli.py "no MFA on remote access, evidence missing"
  python3 src/cli.py            (interactive, type quit to exit)
"""
import sys

from assistant import answer
from evaluate import load


def respond(retriever, question):
    out = answer(question, retriever.search(question, k=5))
    print(out["answer"])
    if out["citations"]:
        print("Citations:", ", ".join(out["citations"]))


def main():
    _, retriever = load()
    if len(sys.argv) > 1:
        respond(retriever, " ".join(sys.argv[1:]))
        return
    print("Security and Compliance Assistant. Public control summaries only.")
    print("Describe a finding or ask a question. Type quit to exit.")
    while True:
        q = input("\nFinding or question: ").strip()
        if q.lower() in ("quit", "exit", ""):
            break
        respond(retriever, q)


if __name__ == "__main__":
    main()
