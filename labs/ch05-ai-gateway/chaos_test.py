"""Send a few requests through the gateway and show which real model answered each.

Run it once with Ollama up, then stop Ollama and run it again:

    python chaos_test.py            # 5 requests
    python chaos_test.py 10
"""
import sys
import time

from llm import BASE_URL, MODEL, client

n = int(sys.argv[1]) if len(sys.argv) > 1 else 5
print(f"Sending {n} requests for '{MODEL}' to {BASE_URL}\n")
for i in range(1, n + 1):
    start = time.time()
    try:
        raw = client(timeout=180).chat.completions.with_raw_response.create(
            model=MODEL, temperature=0,
            messages=[{"role": "user", "content": f"Reply with just the number {i}."}],
        )
        r = raw.parse()
        served_by = raw.headers.get("x-litellm-model-api-base", "?")
        print(f"#{i}: answered by {r.model:<28} via {served_by:<32} {time.time() - start:5.1f}s  -> {r.choices[0].message.content.strip()[:20]}")
    except Exception as e:
        print(f"#{i}: FAILED after {time.time() - start:.1f}s: {type(e).__name__}: {str(e)[:80]}")
