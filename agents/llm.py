import os
import json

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

    response = completion(**kwargs)

    content = response.choices[0].message.content

    if not content:
        raise RuntimeError("Empty LLM response")

    if json_mode:
        return json.loads(content)

    return content