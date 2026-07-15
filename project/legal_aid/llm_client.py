"""
Groq LLM client — API key loaded exclusively from environment variables.
Never pass keys as arguments; set GROQ_API_KEY in your .env file.
"""

import os
import time
from groq import Groq, RateLimitError, APIConnectionError, APIStatusError

_DEFAULT_MODEL = "llama3-70b-8192"
_MAX_RETRIES = 3
_RETRY_DELAY = 5  # seconds


def _get_client() -> Groq:
    """Instantiate Groq client using the GROQ_API_KEY environment variable."""
    api_key = os.environ.get("GROQ_API_KEY")
    if not api_key:
        raise EnvironmentError(
            "GROQ_API_KEY is not set. "
            "Add it to your .env file or export it as an environment variable."
        )
    return Groq(api_key=api_key)


def chat_complete(
    system_prompt: str,
    user_content: str,
    model: str = _DEFAULT_MODEL,
    temperature: float = 0.2,
    max_tokens: int = 2048,
) -> tuple[str, int]:
    """
    Send a chat completion request to Groq.

    Returns:
        (response_text, total_tokens_used)
    """
    client = _get_client()
    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": user_content},
    ]

    for attempt in range(1, _MAX_RETRIES + 1):
        try:
            response = client.chat.completions.create(
                model=model,
                messages=messages,
                temperature=temperature,
                max_tokens=max_tokens,
            )
            text = response.choices[0].message.content or ""
            tokens = response.usage.total_tokens if response.usage else 0
            return text, tokens

        except RateLimitError:
            if attempt < _MAX_RETRIES:
                print(
                    f"  [LLM] Rate limit hit. Retrying in {_RETRY_DELAY}s "
                    f"(attempt {attempt}/{_MAX_RETRIES})…"
                )
                time.sleep(_RETRY_DELAY)
            else:
                raise

        except (APIConnectionError, APIStatusError) as exc:
            if attempt < _MAX_RETRIES:
                print(f"  [LLM] API error: {exc}. Retrying in {_RETRY_DELAY}s…")
                time.sleep(_RETRY_DELAY)
            else:
                raise
