"""Never Guess — ContextCon starter slice (built 2026-12-18, before concept approval).

Three small agents share one memory. Every answer carries its evidence,
or the system abstains and hands off to a human instead of guessing.

The SharedMemory class is the seam where the Meko Context Engine plugs in
later: agents only read/write records through it, never talk directly.
Local in-memory store for now, so the demo runs anywhere with no keys.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from datetime import datetime, timezone


def now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


@dataclass
class Record:
    kind: str            # question | evidence | verdict
    agent: str
    payload: dict
    at: str = field(default_factory=now)


class SharedMemory:
    """One shared record all agents work through. Swap for Meko later."""

    def __init__(self) -> None:
        self.records: list[Record] = []

    def write(self, kind: str, agent: str, payload: dict) -> Record:
        rec = Record(kind, agent, payload)
        self.records.append(rec)
        return rec

    def read(self, kind: str) -> list[Record]:
        return [r for r in self.records if r.kind == kind]

    def trace(self) -> list[dict]:
        return [{"kind": r.kind, "agent": r.agent, "at": r.at, **r.payload}
                for r in self.records]


@dataclass
class Document:
    doc_id: str
    title: str
    text: str


STOP = {"the", "a", "an", "is", "are", "what", "how", "many", "much",
        "does", "do", "for", "of", "to", "in", "on", "and", "or",
        "within", "after", "before", "each", "can", "get", "s"}


def keywords(text: str) -> set[str]:
    return {w for w in re.findall(r"[a-z0-9]+", text.lower()) if w not in STOP}


class IntakeAgent:
    def run(self, memory: SharedMemory, question: str, asked_by: str = "user"):
        return memory.write("question", "intake",
                            {"question": question, "asked_by": asked_by})


class EvidenceAgent:
    """Finds source passages. Writes what it found — or that it found nothing."""

    def __init__(self, documents: list[Document]):
        self.documents = documents

    def run(self, memory: SharedMemory):
        question = memory.read("question")[-1].payload["question"]
        q_words = keywords(question)
        hits = []
        for doc in self.documents:
            for sentence in re.split(r"(?<=[.!?])\s+", doc.text):
                overlap = q_words & keywords(sentence)
                if len(overlap) >= 2:
                    hits.append({"doc_id": doc.doc_id, "title": doc.title,
                                 "passage": sentence.strip(),
                                 "matched": sorted(overlap)})
        doc_words = set()
        for doc in self.documents:
            doc_words |= keywords(doc.text)
        unmatched = sorted(q_words - doc_words)
        return memory.write("evidence", "evidence",
                            {"hits": hits, "unmatched_terms": unmatched})


class ReviewerAgent:
    """The never-guess rule: answer only with a citation, flag conflicts,
    abstain when there is no evidence."""

    def run(self, memory: SharedMemory) -> dict:
        evidence = memory.read("evidence")[-1].payload
        hits = evidence["hits"]
        unmatched = evidence.get("unmatched_terms", [])
        if unmatched:
            # A key term in the question appears in no source (e.g. "sick"
            # days when only "paid leave" is documented): answering from a
            # near-miss passage would be a guess, so abstain.
            verdict = {"status": "abstain",
                       "answer": None,
                       "reason": (f"No source mentions: {', '.join(unmatched)}. "
                                  "Handing off to a human instead of guessing."),
                       "citations": []}
        elif not hits:
            verdict = {"status": "abstain",
                       "answer": None,
                       "reason": "No source passage found. Handing off to a human instead of guessing.",
                       "citations": []}
        else:
            # Conflict = two passages giving different numbers for the same thing.
            numbers = {}
            for h in hits:
                for n in re.findall(r"\d+", h["passage"]):
                    numbers.setdefault(n, []).append(h["doc_id"])
            if len(numbers) > 1:
                verdict = {"status": "conflict",
                           "answer": None,
                           "reason": f"Sources disagree ({', '.join(sorted(numbers))}). Flagging instead of picking one silently.",
                           "citations": hits}
            else:
                best = max(hits, key=lambda h: len(h["matched"]))
                verdict = {"status": "answered",
                           "answer": best["passage"],
                           "reason": "Answer taken directly from the cited passage.",
                           "citations": [best]}
        memory.write("verdict", "reviewer", verdict)
        return verdict


def ask(question: str, documents: list[Document]) -> dict:
    memory = SharedMemory()
    IntakeAgent().run(memory, question)
    EvidenceAgent(documents).run(memory)
    verdict = ReviewerAgent().run(memory)
    return {**verdict, "trace": memory.trace()}


DEMO_DOCS = [
    Document("policy-v2", "Refund Policy v2",
             "Customers can request a refund within 30 days of purchase. "
             "Refunds are issued to the original payment method."),
    Document("support-faq", "Support FAQ",
             "Our refund window is 14 days from the purchase date. "
             "Shipping is free on orders over 50 dollars."),
    Document("handbook", "Employee Handbook",
             "Employees get 20 days of paid leave each year. "
             "The office is closed on public holidays."),
]

DEMO_QUESTIONS = [
    "How many days of paid leave do employees get?",       # answered, with citation
    "Within how many days can customers request a refund?",  # conflict: 30 vs 14
    "What is the CEO's home address?",                      # abstain: no evidence
]


if __name__ == "__main__":
    for q in DEMO_QUESTIONS:
        result = ask(q, DEMO_DOCS)
        print(f"\nQ: {q}")
        print(f"   status : {result['status']}")
        print(f"   answer : {result['answer']}")
        print(f"   reason : {result['reason']}")
        for c in result["citations"]:
            print(f"   source : [{c['doc_id']}] {c['passage']}")
