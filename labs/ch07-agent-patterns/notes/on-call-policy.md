# On-call policy

One data engineer is on call each week, Monday 09:00 to Monday 09:00.
The Pager wakes the on-call engineer only for failures in tasks marked critical: load_sales and build_dashboard.
Acknowledge a page within 15 minutes. If the fix will take longer than an hour, post in #data-incidents.
Automated agents may rerun tasks and fix known issues, but any change to configuration must be approved by the on-call engineer.
