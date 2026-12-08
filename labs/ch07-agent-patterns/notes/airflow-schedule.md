# Airflow schedule

The nightly sales pipeline starts at 02:00 IST. Tasks run in this order:
extract_orders (02:00), load_sales (02:05), build_dashboard (02:10).
The whole run normally finishes by 02:20. If load_sales fails, build_dashboard is skipped.
The schedule owner is Maya. Changes to the schedule need a pull request reviewed by one other engineer.
