import os
import json
import time
import logging
from agents.budget import active_deadline

from dotenv import load_dotenv
from litellm import completion as _completion


def completion(**kwargs):
    response = _completion(**kwargs)
    usage = getattr(response, "usage", None)
    if usage is not None:
        print(f"[tokens] model={kwargs.get('model')} input={getattr(usage, 'prompt_tokens', 0)} output={getattr(usage, 'completion_tokens', 0)}", flush=True)
    return response

load_dotenv()

MODEL = os.getenv(
    "LLM_MODEL",
    "gemini/gemini-3.5-flash-lite"
)


class LLMUnavailableError(RuntimeError):
    pass


def _temporary(error):
    status = getattr(error, "status_code", None)
    return status in (408, 429, 500, 502, 503, 504) or type(error).__name__ in {
        "Timeout", "TimeoutError", "APITimeoutError", "APIConnectionError",
        "ServiceUnavailableError", "RateLimitError", "InternalServerError"
    }


def call_llm(
    system_prompt: str,
    user_prompt: str,
    json_mode: bool = True
):

    if not os.getenv("GEMINI_API_KEY"):
        raise RuntimeError("GEMINI_API_KEY is missing")

    kwargs = {
        "model": MODEL,
        "messages": [
            {
                "role": "system",
                "content": system_prompt
            },
            {
                "role": "user",
                "content": user_prompt
            }
        ],
        "timeout": 30,
        "num_retries": 0
    }

    if json_mode:
        kwargs["response_format"] = {
            "type": "json_object"
        }

    fallback = os.getenv("LLM_FALLBACK_MODEL", "gemini/gemini-2.5-flash-lite").strip()
    if fallback == MODEL:
        fallback = ""
    deadline = min(time.monotonic() + 30, active_deadline.get())
    models = [MODEL, MODEL, fallback] if fallback else [MODEL, MODEL]
    last_error = None
    for index, model in enumerate(models):
        remaining = deadline - time.monotonic()
        if remaining < 1:
            break
        # Reserve time for the backup; skip the primary retry if time is short.
        if fallback and index == 1 and remaining < 12:
            continue
        reserve = 10 if fallback and index < 2 and remaining > 12 else 0
        if fallback and index == 0 and remaining <= 12:
            continue
        try:
            response = completion(**{**kwargs, "model": model,
                                      "timeout": min(30, remaining - reserve)})
            break
        except Exception as error:
            if not _temporary(error):
                raise
            last_error = error
            logging.getLogger(__name__).warning("Temporary LLM failure: %s (%s)", model, type(error).__name__)
            if index == 0 and deadline - time.monotonic() > 13:
                time.sleep(0.5)
    else:
        raise LLMUnavailableError("AI research service temporarily unavailable") from last_error
    if 'response' not in locals():
        raise LLMUnavailableError("AI research service temporarily unavailable") from last_error

    content = response.choices[0].message.content

    if not content:
        raise RuntimeError("Empty LLM response")

    if json_mode:
        return json.loads(content)

    return content
