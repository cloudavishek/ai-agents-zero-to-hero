# The sales table

`sales` holds one row per store, product and day. Columns: day, store, product, qty, amount.
Amounts are in INR and include GST. The table is loaded by the load_sales task.
History starts on 2024-01-01. Late files are loaded the next night; nobody edits rows by hand.
