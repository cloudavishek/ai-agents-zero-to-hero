# Lab CH19: The index that never goes stale

**Time:** 60 min · **Setup:** [Chapter 19](../../setup/README.md#chapter-19-self-refreshing-rag) (nothing new) · **Model:** `nomic-embed-text` (and your chat model for `--ask`)

**[Keep running](../../setup/README.md#what-to-keep-running):** Ollama · gateway (if used) · Airflow for step 7 only

*Tested on Windows. On macOS or Linux and something doesn't work? Email cloudavishek@gmail.com.*

Keeps the handbook index fresh: stable chunk IDs, content hashes (only changed chunks are re-embedded), deletes, the embedding model on every chunk, and access rules (`access.yml`).

```bash
cd labs/ch19-rag-pipelines/solution
```

## 1. Build, then refresh

```bash
python refresh_index.py
python refresh_index.py
```

Expect:

```text
index: 23 chunks wanted | embedded 23 | deleted 0 | unchanged 0
index: 23 chunks wanted | embedded 0 | deleted 0 | unchanged 23
```

The second run costs nothing.

## 2. Access rules

```bash
python refresh_index.py --ask "What's the on-call allowance?" --role everyone
python refresh_index.py --ask "What's the on-call allowance?" --role engineering
```

`engineering` gets `[on-call#pay]`; `everyone` never sees it. Why?

<details><summary>Answer</summary>

`access.yml` gives `on-call.md` to `engineering` only. Every chunk stores its roles, and the search filters on them **inside** Qdrant, so the model never even sees chunks the asker can't read.
</details>

## 3. Edit one line

In `../docs/learning-budget.md`, change `40,000 INR` to `45,000 INR`. Refresh:

```bash
python refresh_index.py
```

Expect `embedded 1 | deleted 0 | unchanged 22`. Put the line back.

## 4. Delete a file

Move `../docs/working-hours.md` out of the folder (e.g. to your desktop). Refresh: expect `deleted 2`. Move it back and refresh again.

## 5. Write the planner

Finish `plan()` in `../starter/refresh_index.py` (TODO 1–3). Then repeat steps 1, 3 and 4 with `python ../starter/refresh_index.py`. Same numbers.

<details><summary>Answer</summary>

```python
model_changed = any(p.get("embed_model") != EMBED_MODEL for p in have.values())
to_embed = [pid for pid, c in want.items()
            if model_changed or pid not in have or have[pid]["content_hash"] != c["content_hash"]]
to_delete = [pid for pid in have if pid not in want]
return to_embed, to_delete, model_changed
```
</details>

## 6. Change the embedding model

```bash
ollama pull all-minilm
```

Add `EMBED_MODEL=all-minilm` to `.env` and refresh: all 23 chunks are re-embedded. Why must they be? Remove the line and refresh again.

<details><summary>Answer</summary>

Vectors from different models live in different "spaces". A question embedded by one model can't be compared with chunks embedded by another, so search would quietly return nonsense.
</details>

## 7. Run it from Airflow

Copy `../dags/refresh_handbook_index.py` into `labs/ch15-airflow/dags/`. It runs at 02:00, **or** whenever the asset `chai_chips/docs/handbook` is updated.

## 8. Security check

Add a document readable only by `finance` (`access.yml` + a new `.md`). Can `everyone` retrieve it? What happens to a file that `access.yml` forgets?

## Done when

- [ ] Edits re-embed only what changed
- [ ] Deleted files vanish from search
- [ ] Access rules hold

## Troubleshooting

| Error | Fix |
| --- | --- |
| `model "nomic-embed-text" not found` | `ollama pull nomic-embed-text` |
| `Storage folder ... is already accessed by another instance` | Another script has the index open: close it |
| `NotImplementedError: finish plan()` | Step 5 isn't finished |
| `everyone` sees on-call pay | Check `access.yml`, then refresh: roles are stored at refresh time |
