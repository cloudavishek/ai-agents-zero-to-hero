"""Start the LiteLLM gateway with your .env loaded, on this laptop only.

    python labs/ch05-ai-gateway/start_gateway.py                       # the lab's config
    python labs/ch05-ai-gateway/start_gateway.py path/to/other.yaml    # e.g. the solution

Keep this terminal open: the gateway runs until you press Ctrl+C.
"""
import os
import subprocess
import sys
from pathlib import Path

from dotenv import find_dotenv, load_dotenv

load_dotenv(find_dotenv(usecwd=True))   # puts GROQ_API_KEY, LITELLM_MASTER_KEY... into the environment

config = sys.argv[1] if len(sys.argv) > 1 else str(Path(__file__).parent / "gateway" / "config.yaml")
if not os.getenv("LITELLM_MASTER_KEY"):
    sys.exit("LITELLM_MASTER_KEY is missing from .env. See setup/README.md, Chapter 5.")

print(f"Starting the gateway with {config}\nIt's ready when you see 'Uvicorn running on http://127.0.0.1:4000'.\n")
sys.exit(subprocess.call([
    sys.executable, "-m", "litellm.proxy.proxy_cli",
    "--config", config,
    "--host", "127.0.0.1",   # this laptop only: never expose a gateway with your keys to the network
    "--port", "4000",
]))
