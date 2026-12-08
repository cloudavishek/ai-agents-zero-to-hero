"""SOLUTION. The research sidekick: answers questions from the team's notes, with citations.

It is built from five patterns, each a small plain-Python function:
  route()        ROUTING              simple question, or one that needs research?
  plan()         ORCHESTRATOR         break a research question into sub-questions
  research()     WORKERS + FAN-OUT    each sub-question searched and answered in parallel
  write()        CHAINING             findings -> one cited answer
  critique()     EVALUATOR-OPTIMIZER  a second pass checks the draft; one revision allowed

    python sidekick.py "When does the nightly pipeline start?"
    python sidekick.py "What happens when a supplier adds a column, and who must approve the fix?"
"""
import re
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Literal

import instructor
from pydantic import BaseModel, Field

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from llm import MODEL, client   # noqa: E402

NOTES = {p.name: p.read_text() for p in sorted((HERE.parent / "notes").glob("*.md"))}
BUDGET = {"llm_calls": 0, "max": 12}          # a step budget, counted in model calls
structured = instructor.from_openai(client(), mode=instructor.Mode.JSON)


def ask(system: str, user: str, model_cls=None):
    """Every model call goes through here, so the budget is enforced in one place."""
    BUDGET["llm_calls"] += 1
    if BUDGET["llm_calls"] > BUDGET["max"]:
        raise RuntimeError("LLM call budget used up")
    messages = [{"role": "system", "content": system}, {"role": "user", "content": user}]
    if model_cls:
        return structured.chat.completions.create(model=MODEL, response_model=model_cls,
                                                  max_retries=1, temperature=0, messages=messages)
    return client().chat.completions.create(model=MODEL, messages=messages,
                                            temperature=0).choices[0].message.content.strip()


# --- A plain-Python tool: keyword search over the notes -----------------------
STOP = {"the", "and", "what", "when", "who", "does", "how", "for", "with", "that", "this",
        "are", "must", "from", "which", "have", "has", "into", "our", "why", "there"}


def search_notes(query: str, k: int = 3) -> list[str]:
    words = {w for w in re.findall(r"[a-z_]{3,}", query.lower())} - STOP
    scored = sorted(NOTES, key=lambda n: -sum(NOTES[n].lower().count(w) for w in words))
    return [n for n in scored[:k] if any(w in NOTES[n].lower() for w in words)]


def excerpts(names: list[str]) -> str:
    return "\n\n".join(f"[{n}]\n{NOTES[n]}" for n in names)


# --- Pattern 1: routing --------------------------------------------------------
class Route(BaseModel):
    route: Literal["simple", "research"] = Field(
        description="simple = one fact from one note; research = several facts or notes")


def route(question: str) -> str:
    return ask("You route questions for a research assistant. Choose 'simple' if one fact from "
               "one note answers it, otherwise 'research'.", question, Route).route


# --- Pattern 2: orchestrator ---------------------------------------------------
class Plan(BaseModel):
    sub_questions: list[str] = Field(min_length=1, max_length=3)


def plan(question: str) -> list[str]:
    return ask("You plan research. Split the question into at most 3 short sub-questions "
               "that can each be answered from team notes.", question, Plan).sub_questions


# --- Pattern 3: workers, run in parallel ----------------------------------------
FINDING_RULES = ("Answer the question using ONLY the notes below. After every sentence, cite "
                 "the note it came from in square brackets, like [on-call-policy.md]. "
                 "If the notes don't say, reply exactly: NOT IN NOTES.")


def worker(sub_question: str) -> tuple[str, str]:
    found = search_notes(sub_question)
    if not found:
        return sub_question, "NOT IN NOTES."
    return sub_question, ask(FINDING_RULES, f"Question: {sub_question}\n\nNotes:\n{excerpts(found)}")


def research(sub_questions: list[str]) -> list[tuple[str, str]]:
    with ThreadPoolExecutor(max_workers=3) as pool:          # fan-out: all at once
        return list(pool.map(worker, sub_questions))          # fan-in: wait for all


# --- Pattern 4: chaining (findings -> answer) -----------------------------------
def write(question: str, findings: list[tuple[str, str]], feedback: str = "") -> str:
    notes = "\n\n".join(f"Sub-question: {q}\nFinding: {a}" for q, a in findings)
    extra = f"\n\nFix these problems from the reviewer: {feedback}" if feedback else ""
    return ask("Write a short answer (max 5 sentences) to the question from the findings. "
               "Keep every [citation] exactly as given. Never add facts that are not in the "
               "findings." + extra, f"Question: {question}\n\n{notes}")


# --- Pattern 5: evaluator-optimizer (draft and critique) ------------------------
class Review(BaseModel):
    ok: bool
    problems: list[str] = Field(default_factory=list)


def check_citations(answer: str) -> list[str]:
    """The non-LLM half of the review: code checks what code can check."""
    problems = []
    for cited in set(re.findall(r"\[([^\]]+)\]", answer)):
        if cited not in NOTES:
            problems.append(f"cites [{cited}], which is not a real note")
    if "[" not in answer and "NOT IN NOTES" not in answer:
        problems.append("has no citations at all")
    return problems


def critique(question: str, answer: str) -> Review:
    problems = check_citations(answer)
    review = ask("You review answers. Check that the answer actually answers the question and "
                 "that every sentence ends with a [citation]. List concrete problems; ok=true "
                 "only if there are none.", f"Question: {question}\n\nAnswer: {answer}", Review)
    review.problems = problems + review.problems
    review.ok = review.ok and not problems
    return review


# --- The sidekick: the patterns wired together ----------------------------------
def sidekick(question: str) -> str:
    kind = route(question)
    print(f"route    -> {kind}")
    if kind == "simple":
        findings = [worker(question)]
    else:
        subs = plan(question)
        print("plan     -> " + " | ".join(subs))
        findings = research(subs)
    for q, a in findings:
        print(f"finding  -> {q}\n            {a[:140]}")
    answer = write(question, findings)
    for round_ in (1, 2):
        review = critique(question, answer)
        print(f"review {round_} -> ok={review.ok} {review.problems}")
        if review.ok or round_ == 2:
            break
        answer = write(question, findings, feedback="; ".join(review.problems))
    return answer


if __name__ == "__main__":
    q = " ".join(sys.argv[1:]) or "What happens when a supplier adds a column, and who must approve the fix?"
    print(f"(brain: {MODEL})\nQ: {q}\n")
    final = sidekick(q)
    print(f"\nAnswer:\n{final}\n\n[{BUDGET['llm_calls']} model calls used of {BUDGET['max']}]")
