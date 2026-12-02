import time
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from dotenv import load_dotenv

from src.agent_pipeline import sanitize_and_validate, run_ai_workflow
from src.telemetry import metrics_store

load_dotenv()

app = FastAPI(
    title="Infriqa Design. Build. Operate. AI Service",
    description="Production-ready AI service with built-in telemetry, guardrails, and diagnostics.",
    version="1.0.0",
)


class AnalyzeRequest(BaseModel):
    input_text: str = Field(..., min_length=5, max_length=5000, description="Input event or query text")


@app.get("/health")
def health_check():
    return {"status": "healthy", "service": "infriqa-ai-challenge"}


@app.get("/metrics")
def get_metrics():
    """Exposes operational diagnostics, latency, token usage, and security blocks."""
    return metrics_store.summary()


@app.post("/analyze")
def analyze_event(request: AnalyzeRequest):
    start_time = time.perf_counter()

    if not sanitize_and_validate(request.input_text):
        metrics_store.record_blocked_input()
        raise HTTPException(status_code=400, detail="Input rejected by security guardrail.")

    try:
        result = run_ai_workflow(request.input_text)
        elapsed_ms = (time.perf_counter() - start_time) * 1000
        metrics_store.record_success(latency_ms=elapsed_ms, estimated_tokens=result["tokens_used"])
        return {
            "status": "success",
            "latency_ms": round(elapsed_ms, 2),
            "result": result,
        }
    except Exception as exc:
        metrics_store.record_failure()
        raise HTTPException(status_code=500, detail=f"Inference pipeline error: {str(exc)}")