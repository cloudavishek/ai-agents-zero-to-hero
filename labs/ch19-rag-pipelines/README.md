# Lab Ticket CH19: The index that never goes stale

**Time:** about 60 minutes · **Needs:** labs 11 and 15, your LLM `.env` (embeddings)

Keep the handbook's vector index fresh: stable chunk IDs, content hashes (only changed chunks are re-embedded), deletes, an embedding-model version on every chunk, and access metadata so search only returns what the asker may read.

```bash
cd labs/ch19-rag-pipelines/solution
python refresh_index.py          # first run embeds everything
python refresh_index.py          # second run: nothing to do
python refresh_index.py --ask "What's the on-call allowance?" --role everyone
python refresh_index.py --ask "What's the on-call allowance?" --role engineering
```

## Tasks

1. Run the commands above. Why does `everyone` not see the on-call pay?
2. Edit one line in `docs/learning-budget.md` and refresh: how many chunks were embedded?
3. Delete `docs/working-hours.md` (move it away) and refresh. Then put it back.
4. Finish `plan()` in `starter/refresh_index.py` (TODO) and repeat steps 2–3 with it.
5. Change `EMBED_MODEL` in `.env` (or the environment): everything is re-embedded. Why must it be?
6. Copy `dags/refresh_handbook_index.py` into your Airflow DAGs folder: it runs at 02:00 or whenever the `chai_chips/docs/handbook` asset updates.
7. **Security checklist:** add a document readable only by `finance`. Can anyone else retrieve it? What happens if `access.yml` forgets a file?

## Done when

Edits re-embed only what changed, deleted files vanish from search, and access filters hold.
