import os, time
from dotenv import load_dotenv
from openai import OpenAI, RateLimitError, APITimeoutError
from pydantic import BaseModel, ValidationError

load_dotenv()
client = OpenAI(api_key=os.getenv("GROQ_API_KEY"),
                base_url="https://api.groq.com/openai/v1")
MODEL = "openai/gpt-oss-120b"
MAX_FIX_ATTEMPTS = 2
MAX_TRANSPORT_TRIES = 3


class InvalidOutput(Exception):
    def __init__(self, raw, error, usage):
        self.raw, self.error, self.usage = raw, error, usage


class LLMUnavailable(Exception):
    pass


def call_once(messages, schema: type[BaseModel]):
    """ONE call + ONE validation. Raises InvalidOutput."""
    resp = client.chat.completions.create(
        model=MODEL, messages=messages, temperature=0.2,
        max_tokens=2500, timeout=30.0,
        response_format={"type": "json_object"},
    )
    raw = resp.choices[0].message.content or ""
    usage = (resp.usage.prompt_tokens, resp.usage.completion_tokens)
    try:
        return schema.model_validate_json(raw), usage
    except ValidationError as e:
        raise InvalidOutput(raw, str(e), usage)


def _with_backoff(messages, schema):
    for attempt in range(MAX_TRANSPORT_TRIES):
        try:
            return call_once(messages, schema)
        except (RateLimitError, APITimeoutError) as e:
            if attempt == MAX_TRANSPORT_TRIES - 1:
                raise LLMUnavailable(type(e).__name__)
            time.sleep(2 ** attempt)


def run_with_retry(messages, schema):
    """ALL retry policy. Never raises."""
    messages = list(messages)
    pt = ct = 0
    last_raw = ""
    for fix in range(MAX_FIX_ATTEMPTS + 1):
        try:
            obj, (p, c) = _with_backoff(messages, schema)
            return {"status": "ok", "data": obj, "fix_attempts": fix,
                    "prompt_tokens": pt + p, "completion_tokens": ct + c}
        except LLMUnavailable as e:
            return {"status": "manual_review", "reason": "llm_unavailable",
                    "detail": str(e), "fix_attempts": fix,
                    "prompt_tokens": pt, "completion_tokens": ct}
        except InvalidOutput as e:
            pt += e.usage[0]; ct += e.usage[1]
            last_raw = e.raw
            messages += [
                {"role": "assistant", "content": e.raw},
                {"role": "user", "content": f"Invalid JSON:\n{e.error}\nReturn corrected JSON only."},
            ]
    return {"status": "manual_review", "reason": "invalid_output",
            "last_output": last_raw, "fix_attempts": MAX_FIX_ATTEMPTS,
            "prompt_tokens": pt, "completion_tokens": ct}