-- T-SQL from the old system
CREATE PROCEDURE usp_daily_sales AS
BEGIN
  SELECT CONVERT(date, created_at) AS order_day, store,
         SUM(CASE WHEN status = 'paid' THEN amount ELSE 0 END) AS revenue
  INTO #daily FROM dbo.orders GROUP BY CONVERT(date, created_at), store;
  SELECT TOP 100 * FROM #daily ORDER BY order_day DESC;
END
