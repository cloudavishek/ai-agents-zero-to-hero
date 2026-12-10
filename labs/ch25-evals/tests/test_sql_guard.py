"""Level 1: plain unit tests. No model, milliseconds, run on every commit."""
import pytest
from sql_guard import Rejected, check_sql


@pytest.mark.parametrize("sql", [
    "select * from stores",
    "with x as (select * from stores) select * from x",
    "select store, sum(revenue) from fct_daily_sales group by 1",
])
def test_allows_reads(sql):
    assert "LIMIT" in check_sql(sql).upper()


@pytest.mark.parametrize("sql,why", [
    ("delete from stores", "Only SELECT"),
    ("select * from stores; drop table stores", "one statement"),
    ("select email from customers", "not allowed"),
    ("select * from read_csv('/etc/passwd')", "Table functions"),
    ("copy stores to 'x.csv'", "Only SELECT"),
    ("with customers as (select * from customers) select * from customers", "may not hide"),
])
def test_blocks_the_bad_stuff(sql, why):
    with pytest.raises(Rejected, match=why):
        check_sql(sql)


def test_keeps_an_existing_limit():
    assert check_sql("select * from stores limit 5").upper().endswith("LIMIT 5")
