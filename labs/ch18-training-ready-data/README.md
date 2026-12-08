# Lab Ticket CH18: No peeking

**Time:** about 45 minutes · **Needs:** the Chapter 13 lake

Build a training set for "will this order be refunded?" twice: once with a leaky all-time feature, once with a point-in-time `ASOF JOIN`.

```bash
cd labs/ch18-training-ready-data
python build_training_set.py        # writes .state/training_set.parquet
```

## Tasks

1. Run it and compare `leaky_rate` with `point_in_time_rate`. Why are some point-in-time values NULL?
2. Add a feature: the store's order count on the previous day. Keep it point-in-time.
3. Add a check that fails if any feature's `feature_time` is after its order's `created_at`.
4. Optional: `pip install dvc`, `git init` (if needed), `dvc init`, `dvc add .state/training_set.parquet`.
5. **Security checklist:** does the training set contain anything personal? Should it?

## Done when

Your leak check passes and you can say exactly which data built the training set.
