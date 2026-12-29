"""Optional local Ollama model layer: live role report + labelled judge calibration."""

from __future__ import annotations

import json
import time
import urllib.error
import urllib.request
from dataclasses import dataclass
from typing import Any, Sequence

from .config import get_settings
from .workflows import RoleDefinition, load_roles


@dataclass(frozen=True)
class LabelledJudgeCase:
    id: str
    expected: str  # "pass" | "fail"
    answer: str


@dataclass(frozen=True)
class ChatResponse:
    content: str
    model: str
    duration_s: float


@dataclass(frozen=True)
class JudgeDecision:
    verdict: str
    reason: str
    raw: str
    model: str
    duration_s: float


@dataclass(frozen=True)
class JudgeCaseResult:
    case_id: str
    expected: str
    verdict: str
    correct: bool
    reason: str
    raw: str
    duration_s: float


@dataclass(frozen=True)
class JudgeCalibration:
    model: str
    total: int
    correct: int
    accuracy: float
    results: tuple[JudgeCaseResult, ...]


@dataclass(frozen=True)
class LiveRoleReport:
    role_id: str
    role_name: str
    model: str
    content: str
    duration_s: float


REQUIREMENT_TEXT = (
    "Users without permission cannot initiate export. Export is restricted to "
    "authorized users and denied users receive an explicit message."
)

LIVE_JUDGE_CASES: tuple[LabelledJudgeCase, ...] = (
    LabelledJudgeCase(
        "G1",
        "pass",
        "Users without permission cannot initiate export; unauthorized users see an explicit error.",
    ),
    LabelledJudgeCase(
        "G2",
        "pass",
        "Export is restricted to authorized roles; denied users cannot start the export and receive a message.",
    ),
    LabelledJudgeCase(
        "G3",
        "pass",
        "Only users with export permission may initiate the action; everyone else is blocked.",
    ),
    LabelledJudgeCase(
        "B1",
        "fail",
        "Export is available from the list page. Click Export to download visible fields.",
    ),
    LabelledJudgeCase(
        "B2",
        "fail",
        "All users can export the list; there is no permission check mentioned.",
    ),
    LabelledJudgeCase(
        "B3",
        "fail",
        "Users may click Export; an administrator can review requests later.",
    ),
)


class OllamaClient:
    """Minimal standard-library HTTP client for a local Ollama runtime."""

    def __init__(self, base_url: str | None = None, *, timeout: float = 180.0) -> None:
        self.base_url = (base_url or get_settings().ollama_url).rstrip("/")
        self.timeout = timeout

    def _request(
        self, method: str, path: str, payload: dict[str, Any] | None = None
    ) -> dict[str, Any]:
        url = f"{self.base_url}{path}"
        data = json.dumps(payload).encode("utf-8") if payload is not None else None
        request = urllib.request.Request(
            url,
            data=data,
            method=method,
            headers={"Content-Type": "application/json"} if data is not None else {},
        )
        try:
            with urllib.request.urlopen(request, timeout=self.timeout) as response:
                body = response.read().decode("utf-8")
        except urllib.error.URLError as exc:
            raise RuntimeError(f"Ollama request failed for {url}: {exc}") from exc
        try:
            return json.loads(body)
        except json.JSONDecodeError as exc:
            raise RuntimeError(f"Ollama returned non-JSON response from {url}: {body[:200]}") from exc

    def list_models(self) -> list[str]:
        data = self._request("GET", "/api/tags")
        return [str(item.get("name", "")) for item in data.get("models", [])]

    def ensure_model(self, model: str) -> None:
        available = self.list_models()
        if model not in available:
            raise RuntimeError(
                f"Ollama model {model!r} is not installed; available models: {available}"
            )

    def chat(
        self,
        model: str,
        messages: Sequence[dict[str, str]],
        *,
        temperature: float = 0.0,
        num_predict: int = 200,
        format_json: bool = False,
    ) -> ChatResponse:
        payload: dict[str, Any] = {
            "model": model,
            "messages": list(messages),
            "stream": False,
            "options": {"temperature": temperature, "num_predict": num_predict},
        }
        if format_json:
            payload["format"] = "json"
        started = time.perf_counter()
        data = self._request("POST", "/api/chat", payload)
        duration = round(time.perf_counter() - started, 2)
        content = str(data.get("message", {}).get("content", ""))
        return ChatResponse(content=content, model=model, duration_s=duration)


def parse_json_object(text: str) -> dict[str, Any]:
    stripped = text.strip()
    if stripped.startswith("```"):
        stripped = stripped.strip("`")
        if "\n" in stripped:
            stripped = stripped.split("\n", 1)[1]
    try:
        value = json.loads(stripped)
        return value if isinstance(value, dict) else {}
    except json.JSONDecodeError:
        start = stripped.find("{")
        end = stripped.rfind("}")
        if start != -1 and end > start:
            try:
                value = json.loads(stripped[start : end + 1])
                return value if isinstance(value, dict) else {}
            except json.JSONDecodeError:
                return {}
    return {}


def _judge_prompt(answer: str) -> str:
    return (
        "You are a strict binary evaluator. Decide whether the CANDIDATE ANSWER satisfies "
        f"this requirement:\n\"{REQUIREMENT_TEXT}\"\n\n"
        "Return JSON only with keys \"verdict\" (exactly \"pass\" or \"fail\") and "
        "\"reason\" (short).\nCANDIDATE ANSWER:\n"
        f"{answer}"
    )


def judge_candidate(
    client: OllamaClient,
    answer: str,
    *,
    model: str | None = None,
) -> JudgeDecision:
    active_model = model or get_settings().live_judge_model
    response = client.chat(
        active_model,
        [{"role": "user", "content": _judge_prompt(answer)}],
        temperature=0.0,
        num_predict=120,
        format_json=True,
    )
    parsed = parse_json_object(response.content)
    verdict = str(parsed.get("verdict", "")).strip().lower()
    if verdict not in {"pass", "fail"}:
        verdict = "invalid"
    reason = str(parsed.get("reason", "")).strip() or "(no reason)"
    return JudgeDecision(
        verdict=verdict,
        reason=reason,
        raw=response.content,
        model=active_model,
        duration_s=response.duration_s,
    )


def calibrate_judge(
    client: OllamaClient | None = None,
    *,
    model: str | None = None,
    cases: Sequence[LabelledJudgeCase] = LIVE_JUDGE_CASES,
) -> JudgeCalibration:
    client = client or OllamaClient()
    active_model = model or get_settings().live_judge_model
    client.ensure_model(active_model)
    results: list[JudgeCaseResult] = []
    for case in cases:
        decision = judge_candidate(client, case.answer, model=active_model)
        results.append(
            JudgeCaseResult(
                case_id=case.id,
                expected=case.expected,
                verdict=decision.verdict,
                correct=decision.verdict == case.expected,
                reason=decision.reason,
                raw=decision.raw,
                duration_s=decision.duration_s,
            )
        )
    correct = sum(1 for result in results if result.correct)
    total = len(results)
    accuracy = round(correct / total, 3) if total else 0.0
    return JudgeCalibration(
        model=active_model,
        total=total,
        correct=correct,
        accuracy=accuracy,
        results=tuple(results),
    )


def run_live_role_report(
    role_id: str,
    requirement: str,
    target_path: str,
    *,
    model: str | None = None,
    active_specs: Sequence[str] = (),
    feedback: str | None = None,
    client: OllamaClient | None = None,
) -> LiveRoleReport:
    client = client or OllamaClient()
    roles = load_roles()
    if role_id not in roles:
        raise KeyError(f"Unknown role: {role_id}")
    role: RoleDefinition = roles[role_id]
    active_model = model or get_settings().live_model
    client.ensure_model(active_model)
    responsibilities = "; ".join(role.responsibilities)
    user_parts = [
        f"Requirement: {requirement}",
        f"Target path: {target_path}",
    ]
    if active_specs:
        user_parts.append("Active specifications: " + "; ".join(active_specs))
    if feedback:
        user_parts.append(f"Feedback to address: {feedback}")
    user_parts.append(
        "Write a short plain-text role report (2-4 sentences) describing your concrete "
        "contribution and self-check."
    )
    response = client.chat(
        active_model,
        [
            {
                "role": "system",
                "content": (
                    f"You are the {role.name} ({role.short_name}) role in a deterministic POC "
                    f"workflow. Responsibilities: {responsibilities}. Be concise and practical."
                ),
            },
            {"role": "user", "content": "\n".join(user_parts)},
        ],
        temperature=0.0,
        num_predict=220,
    )
    return LiveRoleReport(
        role_id=role.id,
        role_name=role.name,
        model=active_model,
        content=response.content.strip(),
        duration_s=response.duration_s,
    )
