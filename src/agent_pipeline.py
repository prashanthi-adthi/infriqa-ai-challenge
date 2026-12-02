import os
import re
from typing import Dict

BLOCKED_PATTERNS = [
    r"ignore previous instructions",
    r"reveal system prompt",
    r"drop table",
]


def sanitize_and_validate(text: str) -> bool:
    """Basic security guardrail against prompt injection or malformed payloads."""
    lowered = text.lower()
    return not any(re.search(pattern, lowered) for pattern in BLOCKED_PATTERNS)


def estimate_tokens(text: str) -> int:
    """Lightweight token estimator (~4 chars per token) for cost governance."""
    return max(1, len(text) // 4)


def run_ai_workflow(payload: str) -> Dict:
    """
    Two-stage AI workflow:
    1. Classification & Risk Extraction Agent
    2. Actionable Remediation Agent
    Replace the mock synthesis below with your Infriqa / OpenAI API call.
    """
    model_name = os.getenv("LLM_MODEL_NAME", "gpt-4o-mini")
    max_tokens = int(os.getenv("MAX_TOKENS_PER_REQUEST", "800"))

    # Stage 1: Context compression (reduces token cost in production)
    trimmed_payload = payload.strip()[:2000]

    # Stage 2: Structured agent output (swap with live HTTP/SDK model inference)
    severity = "HIGH" if any(k in trimmed_payload.lower() for k in ["error", "unauthorized", "timeout", "500"]) else "LOW"
    summary = f"[{model_name}] Analyzed {len(trimmed_payload)} chars (cap: {max_tokens} tokens)."
    recommendation = (
        "Inspect upstream auth/service logs, enforce rate limits, and verify circuit breaker thresholds."
        if severity == "HIGH"
        else "System behavior within nominal baseline; continue standard telemetry collection."
    )

    output_text = f"{summary} Severity: {severity}. Action: {recommendation}"
    tokens_used = estimate_tokens(trimmed_payload) + estimate_tokens(output_text)

    return {
        "severity": severity,
        "summary": summary,
        "recommendation": recommendation,
        "tokens_used": tokens_used,
    }