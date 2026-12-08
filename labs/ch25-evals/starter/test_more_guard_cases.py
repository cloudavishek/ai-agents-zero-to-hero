"""STARTER. Add your own sneaky SQL from Chapter 20, step 3, as tests.

Run: pytest -q starter   (from labs/ch25-evals)
"""
import pytest
from sql_guard import Rejected, check_sql


@pytest.mark.parametrize("sql", [
    # TODO: add at least three queries that MUST be rejected, e.g. a CTE named like an
    #       allowed table that reads a forbidden one, or a UNION with customers.
    "select * from customers",
])
def test_my_sneaky_queries_are_blocked(sql):
    with pytest.raises(Rejected):
        check_sql(sql)
