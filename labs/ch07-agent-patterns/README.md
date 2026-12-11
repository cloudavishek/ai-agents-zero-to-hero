# Lab CH07: The research sidekick, with citations

**Time:** 60 min · **Setup:** [Chapter 7](../../setup/README.md#chapter-7-agent-patterns) (nothing new) · **Model:** `qwen3:4b-instruct` or a free API

**[Keep running](../../setup/README.md#what-to-keep-running):** Ollama · gateway (if used)

*Tested on Windows. On macOS or Linux and something doesn't work? Email cloudavishek@gmail.com.*

```bash
cd labs/ch07-agent-patterns
```

The sidekick answers from the eight team notes in `notes/` and cites them. Five patterns, one function each: `route()`, `plan()`, `research()`, `write()`, `critique()`.

## 1. A simple question

```bash
python solution/sidekick.py "When does the nightly pipeline start?"
```

Expect the **simple** route: one search, one answer ending in `[airflow-schedule.md]`, and a line like `[N model calls used of 12]`.

## 2. A research question

```bash
python solution/sidekick.py
```

The default question needs several notes. Read the trace: route → plan (sub-questions) → workers → write → critique.

## 3. Fan out

The starter runs its workers one after another. Time it, make it parallel (TODO step 3 in `starter/sidekick.py`), time it again.

```bash
# macOS/Linux
time python starter/sidekick.py
```

```powershell
# Windows
Measure-Command { python starter/sidekick.py }
```

<details><summary>Answer</summary>

```python
with ThreadPoolExecutor(max_workers=3) as pool:          # fan-out: all at once
    return list(pool.map(worker, sub_questions))          # fan-in: wait for all
```

On a laptop model the gain can be small: one laptop does all the work either way. On a free API it's large.
</details>

## 4. Write the critic

The starter's `critique()` approves everything. Finish TODO step 4: code checks the citations, then a model reviews the answer. Test with a question the notes don't cover:

```bash
python starter/sidekick.py "What is our parking policy?"
```

The answer should say the notes don't cover it, not invent a policy.

<details><summary>Answer</summary>

```python
problems = check_citations(answer)
review = ask("You review answers. Check that the answer actually answers the question and "
             "that every sentence ends with a [citation]. List concrete problems; ok=true "
             "only if there are none.", f"Question: {question}\n\nAnswer: {answer}", Review)
review.problems = problems + review.problems
review.ok = review.ok and not problems
return review
```
</details>

## 5. Budget

In `starter/sidekick.py`, set `BUDGET = {"llm_calls": 0, "max": 4}` and run the default question.

Expect `RuntimeError: LLM call budget used up`. Is stopping the right behavior? Put it back to 12.

## 6. Security check

The notes are data (the prompts say so). No write tools. Every step is in the trace.

## Done when

- [ ] Every sentence in an answer ends with a real `[note.md]` citation
- [ ] Your critic catches a made-up citation
- [ ] You timed sequential vs parallel

## Troubleshooting

| Error | Fix |
| --- | --- |
| `RuntimeError: LLM call budget used up` | Expected in step 5; otherwise raise `BUDGET["max"]` |
| `ValidationError` from instructor | The small model returned bad JSON twice: run again, or use a bigger model |
| Citations to notes that don't exist | That's what step 4's critic is for |
