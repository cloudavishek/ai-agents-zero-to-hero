import sys
from pathlib import Path

LABS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(LABS / "ch20-text-to-sql" / "solution"))   # the agent under test
sys.path.insert(0, str(LABS / "ch20-text-to-sql"))


def pytest_configure(config):
    config.addinivalue_line("markers", "llm: needs a real model (slow, costs tokens); skipped in CI")
