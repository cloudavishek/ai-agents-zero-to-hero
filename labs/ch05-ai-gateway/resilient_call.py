"""Client-side safety nets: a timeout, and retries with exponential backoff.

Even with a gateway, your own code should never wait forever or hammer a
struggling server. Point LLM_BASE_URL at a stopped server to watch it work:

    python resilient_call.py
"""
import time

from openai import APIConnectionError, APIStatusError, APITimeoutError, RateLimitError
from tenacity import (retry, retry_if_exception, stop_after_attempt,
                      wait_random_exponential)

from llm import MODEL, client


def worth_retrying(e: BaseException) -> bool:
    """Retry 'try again later' errors. Never retry 'you did it wrong' errors."""
    if isinstance(e, (APITimeoutError, APIConnectionError, RateLimitError)):
        return True
    return isinstance(e, APIStatusError) and e.status_code >= 500


@retry(
    retry=retry_if_exception(worth_retrying),
    wait=wait_random_exponential(multiplier=1, max=20),   # ~1s, 2s, 4s... plus jitter, capped at 20s
    stop=stop_after_attempt(4),                           # 1 try + 3 retries, then give up
    before_sleep=lambda s: print(f"  attempt {s.attempt_number} failed "
                                 f"({type(s.outcome.exception()).__name__}); waiting...", flush=True),
    reraise=True,
)
def ask(question: str) -> str:
    r = client(timeout=60).chat.completions.create(       # never wait more than 60s per try
        model=MODEL, temperature=0,
        messages=[{"role": "user", "content": question}],
    )
    return r.choices[0].message.content


if __name__ == "__main__":
    start = time.time()
    try:
        print(ask("In one sentence: why do retries need a random delay (jitter)?"))
    except Exception as e:
        print(f"Gave up after {time.time() - start:.0f}s: {type(e).__name__}. Time to page a human.")
