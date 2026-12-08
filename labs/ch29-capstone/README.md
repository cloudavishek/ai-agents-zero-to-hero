# Lab Ticket CH29: Capstone, Yantra end to end

**Time:** an afternoon · **Needs:** every lab from 13 to 28 done at least once, your LLM `.env`

`run_capstone.py` runs the whole system in order (ingest → load → quality gate → dbt → index refresh → PII guardian → a real question → tests → evals → attacks → observability → API tests), stops the line at the first failure, and writes `.state/capstone_report.md`. Steps marked **(gate)** must pass before you ship.

```bash
cd labs/ch29-capstone
python run_capstone.py
python run_capstone.py --from dbt        # after fixing a failure, restart from that step
```

`dags/yantra_after_gold.py` is the same idea in Airflow: whenever Chapter 15's pipeline publishes the gold asset, it refreshes the index, rescans for PII, reruns evals and attacks, and only then says Yantra may serve today's data.

## Tasks

1. Run it end to end with your real model (not just once with a cloud API). Keep the report.
2. **Break it, on purpose, three ways**, and use what you've learnt to find and fix each:
   - rename `qty` to `quantity` in `ch13-data-toolkit/supplier_api.py` (Chapter 21's incident);
   - add a poisoned page to `ch19-rag-pipelines/docs/` (Chapter 26);
   - change `MAX_TRIES` to 1 in Chapter 20's agent (Chapter 25 should catch it).
3. Put `dags/yantra_after_gold.py` next to `six_am_pipeline.py` in Airflow and watch the asset trigger it.
4. Ship it: build the Chapter 28 image from the same commit and deploy it to kind.
5. Write a one-page design note for your team: what Yantra does, what it can't do, its guard rails, its release gates, and who is on call. Templates are in `labs/ch30-...` (Chapter 30's projects use the same shape).
6. **Security checklist:** go through every lab's checklist once more, for the whole system. What's the weakest link?

## Done when

Your report says READY TO SHIP with your own model, and you can explain every row of it.
