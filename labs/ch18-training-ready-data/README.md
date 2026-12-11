# Lab CH18: No peeking

**Time:** 45 min · **Setup:** [Chapter 18](../../setup/README.md#chapter-18-training-ready-data) (nothing new) · **Model:** none

**[Keep running](../../setup/README.md#what-to-keep-running):** nothing

*Tested on Windows. On macOS or Linux and something doesn't work? Email cloudavishek@gmail.com.*

Needs the Chapter 13 lake. You build a training set for "will this order be refunded?" twice: once with a leaky feature, once point-in-time.

```bash
cd labs/ch18-training-ready-data
```

## 1. Build it

```bash
python build_training_set.py
```

Expect:

```text
│ O-00165  │ Indiranagar │ 2026-12-01 07:06:00 │      0.022 │               NULL │
...
Point-in-time rows using a feature from the future: 0 (must be 0)
Orders with no history yet (first day): 165. Honest: a model can't know yet.
Wrote .../.state/training_set.parquet
```

Why is `point_in_time_rate` NULL for the first orders?

<details><summary>Answer</summary>

On 1 December nothing is known yet: the first day's refund rate only exists at the end of that day. The leaky rate (0.022) uses the whole week, including days that hadn't happened.
</details>

## 2. Add a feature

Add the store's **order count on the previous day**, point-in-time.

<details><summary>Answer</summary>

In `store_features`, add a column:

```sql
       AVG(CASE WHEN status = 'refunded' THEN 1.0 ELSE 0.0 END)         AS refund_rate_day,
       COUNT(*)                                                         AS orders_day
```

In `point_in_time`, select it:

```sql
SELECT o.order_id, o.store, o.created_at, f.refund_rate_day AS store_refund_rate,
       f.orders_day AS store_orders_prev_day, f.feature_time, ...
```

The same `ASOF` join picks the latest day known before each order. First 2 December row: `Indiranagar | 65`.
</details>

## 3. Make the leak check stop the build

Today the script prints the number of rows using a feature from the future. Make it **stop** instead, before writing the file, if that number isn't 0.

<details><summary>Answer</summary>

After the `print(f"Point-in-time rows using a feature from the future: ...")` line:

```python
if future:
    raise SystemExit("LEAK: a feature is newer than its order. Training set not written.")
```
</details>

## 4. Optional: version the data

```bash
pip install dvc
dvc init --subdir
dvc add .state/training_set.parquet
```

DVC stores a small `.dvc` file you commit to git; the data itself stays out of git.

## 5. Security check

Does the training set contain anything personal? Should it?

## Done when

- [ ] Your leak check passes (and would stop a leak)
- [ ] You can say exactly which data built the training set

## Troubleshooting

| Error | Fix |
| --- | --- |
| `No files found that match the pattern` | Build the Chapter 13 lake first |
| `dvc: command not found` | `pip install dvc`, in `.venv` |
