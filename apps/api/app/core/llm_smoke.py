"""Manual live smoke test for the LLM gateway (WBS 1.2.2). One small call; costs a few cents at most.

    cd apps/api
    LLM_MODE=live uv run python -m app.core.llm_smoke

Never run in CI. Needs ANTHROPIC_API_KEY (or LLM_PROVIDER=ollama with a local model pulled).
"""

import sys

from pydantic import BaseModel

from app.core.config import get_settings
from app.core.db import create_all
from app.core.errors import AppError
from app.core.llm import complete_structured


class SmokeAnswer(BaseModel):
    capital_en: str
    capital_ar: str
    population_millions: float


def main() -> int:
    settings = get_settings()
    if settings.llm_mode != "live":
        print("LLM_MODE is not live (or ANTHROPIC_API_KEY is missing); nothing to smoke-test.")
        return 1
    create_all()
    try:
        result = complete_structured(
            SmokeAnswer,
            "Answer briefly and factually. Give the Arabic name in Arabic script.",
            module="platform",
            route="smoke",
            effort="low",
            user="What is the capital of Saudi Arabia, and roughly how many million people live there?",
            max_tokens=2000,
        )
    except AppError as exc:
        print(f"FAILED: {exc.code} {exc.message} {exc.details or ''}")
        return 1
    print(f"provider={result.provider} model={result.model} origin={result.origin}")
    print(f"output={result.output.model_dump()}")
    print(f"tokens in/out={result.input_tokens}/{result.output_tokens} cost=${result.cost_usd:.4f}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
