"""Call the Chat Completions API and estimate the token cost of each reply."""

import json
import os
from dataclasses import dataclass
from decimal import Decimal
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import Request, urlopen


MODEL = "gpt-6-luna"
API_URL = "https://api.openai.com/v1/chat/completions"
ENV_FILE = Path(__file__).with_name(".env")
SYSTEM_MESSAGE = "Answer in English. Keep all factual claims accurate."
INPUT_RATE = Decimal("0.10")
CACHED_INPUT_RATE = Decimal("0.01")
OUTPUT_RATE = Decimal("0.50")
TOKENS_PER_MILLION = 1_000_000


class ComparisonError(Exception):
    """An error that can be shown safely in the GUI."""


@dataclass(frozen=True)
class Completion:
    text: str
    input_tokens: int
    output_tokens: int
    cached_tokens: int = 0
    truncated: bool = False

    @property
    def total_tokens(self):
        return self.input_tokens + self.output_tokens

    @property
    def estimated_cost(self):
        uncached = self.input_tokens - self.cached_tokens
        return (
            uncached * INPUT_RATE
            + self.cached_tokens * CACHED_INPUT_RATE
            + self.output_tokens * OUTPUT_RATE
        ) / TOKENS_PER_MILLION


def make_prompts(topic):
    return (
        f"Explain this topic in three sentences: {topic}.",
        f"Explain this topic to a first-year college student in three sentences. "
        f"Use one everyday example and keep technical terms in English. Topic: {topic}.",
    )


def load_api_key():
    key = os.getenv("OPENAI_API_KEY", "").strip()
    if key:
        return key
    if ENV_FILE.is_file():
        try:
            for line in ENV_FILE.read_text(encoding="utf-8-sig").splitlines():
                name, separator, value = line.partition("=")
                if separator and name.strip() == "OPENAI_API_KEY":
                    key = value.strip().strip("\"'")
                    break
        except (OSError, UnicodeError):
            raise ComparisonError("Could not read .env. Save it as a UTF-8 text file.") from None
    if not key or key == "PASTE_KEY_HERE":
        raise ComparisonError("Set OPENAI_API_KEY in .env, then compare again.")
    return key


def complete(prompt, api_key):
    payload = {
        "model": MODEL,
        "messages": [
            {"role": "system", "content": SYSTEM_MESSAGE},
            {"role": "user", "content": prompt},
        ],
        "reasoning_effort": "none",
        "max_completion_tokens": 300,
    }
    request = Request(
        API_URL,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urlopen(request, timeout=25) as response:
            data = json.load(response)
    except HTTPError as error:
        error.close()
        messages = {
            401: "The API key was rejected. Check the OpenAI key in .env.",
            403: "This key does not have access to the requested model.",
            404: "The model is unavailable for this key. Check access with your instructor.",
            429: "The API limit or quota was reached. Try again later or check with your instructor.",
        }
        raise ComparisonError(messages.get(error.code, f"OpenAI returned HTTP {error.code}.")) from None
    except OSError:
        raise ComparisonError("Could not reach OpenAI. Check your connection and try again.") from None
    except ValueError:
        raise ComparisonError("OpenAI returned a response that could not be read.") from None

    try:
        choice = data["choices"][0]
        text = choice["message"]["content"]
        usage = data["usage"]
        input_tokens = usage["prompt_tokens"]
        output_tokens = usage["completion_tokens"]
        cached_tokens = (usage.get("prompt_tokens_details") or {}).get("cached_tokens") or 0
        if not isinstance(text, str) or not text.strip():
            raise ValueError
        if not 0 <= cached_tokens <= input_tokens or output_tokens < 0:
            raise ValueError
    except (KeyError, IndexError, TypeError, AttributeError, ValueError):
        raise ComparisonError("The response is missing reply text or token counts.") from None

    return Completion(text.strip(), input_tokens, output_tokens, cached_tokens,
                      choice.get("finish_reason") == "length")
