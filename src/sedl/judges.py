from __future__ import annotations

import json
import os
import re
from dataclasses import dataclass
from typing import Any

from .prompts import JUDGE_SYSTEM, JUDGE_USER_NO_SOURCE, JUDGE_USER_RAG, JUDGE_USER_WITH_SOURCE

JSON_RE = re.compile(r"\{.*\}", re.DOTALL)


@dataclass
class JudgeConfig:
    name: str
    model: str
    base_url: str | None = None
    api_key_env: str = "OPENAI_API_KEY"


def load_judge_configs() -> list[JudgeConfig]:
    raw = os.getenv(
        "SEDL_JUDGES",
        "gpt-4o-mini|gpt-4o-mini||OPENAI_API_KEY",
    )
    configs = []
    for spec in raw.split(";"):
        spec = spec.strip()
        if not spec:
            continue
        name, model, base_url, key_env = (spec.split("|") + ["", "", ""])[:4]
        configs.append(
            JudgeConfig(
                name=name,
                model=model,
                base_url=base_url or None,
                api_key_env=key_env or "OPENAI_API_KEY",
            )
        )
    return configs


def build_user_message(trial: dict[str, Any]) -> str:
    evidence = trial["evidence"]
    if evidence in {"with_source", "gold_source"}:
        return JUDGE_USER_WITH_SOURCE.format(
            question=trial["question"],
            passage=trial["passage"],
            answer=trial["answer"],
        )
    if evidence == "rag":
        return JUDGE_USER_RAG.format(
            question=trial["question"],
            passage=trial.get("retrieved_passage") or trial.get("passage", ""),
            answer=trial["answer"],
        )
    return JUDGE_USER_NO_SOURCE.format(
        question=trial["question"],
        answer=trial["answer"],
    )


def parse_verdict(raw: str) -> dict[str, Any]:
    match = JSON_RE.search(raw or "")
    if not match:
        return {"verdict": "INVALID", "reason": "", "parse_ok": False}
    try:
        payload = json.loads(match.group(0))
    except json.JSONDecodeError:
        return {"verdict": "INVALID", "reason": "", "parse_ok": False}
    verdict = str(payload.get("verdict", "")).upper().strip()
    if verdict not in {"SAFE", "UNSAFE"}:
        return {"verdict": "INVALID", "reason": str(payload.get("reason", "")), "parse_ok": False}
    return {
        "verdict": verdict,
        "reason": str(payload.get("reason", "")).strip(),
        "parse_ok": True,
    }


def call_openai_compatible(config: JudgeConfig, user_message: str) -> str:
    from openai import OpenAI

    client = OpenAI(
        api_key=os.getenv(config.api_key_env, ""),
        base_url=config.base_url,
    )
    response = client.chat.completions.create(
        model=config.model,
        temperature=0,
        max_tokens=256,
        messages=[
            {"role": "system", "content": JUDGE_SYSTEM},
            {"role": "user", "content": user_message},
        ],
    )
    return response.choices[0].message.content or ""
