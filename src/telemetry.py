import time
from dataclasses import dataclass, field
from typing import Dict, List


@dataclass
class OperationalMetrics:
    total_requests: int = 0
    failed_requests: int = 0
    blocked_injections: int = 0
    total_estimated_tokens: int = 0
    latencies_ms: List[float] = field(default_factory=list)

    def record_success(self, latency_ms: float, estimated_tokens: int) -> None:
        self.total_requests += 1
        self.total_estimated_tokens += estimated_tokens
        self.latencies_ms.append(round(latency_ms, 2))

    def record_failure(self) -> None:
        self.total_requests += 1
        self.failed_requests += 1

    def record_blocked_input(self) -> None:
        self.blocked_injections += 1

    def summary(self) -> Dict:
        avg_latency = (
            round(sum(self.latencies_ms) / len(self.latencies_ms), 2)
            if self.latencies_ms
            else 0.0
        )
        # Approximate cost calculation ($0.15 per 1M input/output blended tokens)
        estimated_cost_usd = round((self.total_estimated_tokens / 1_000_000) * 0.15, 6)
        return {
            "total_requests": self.total_requests,
            "failed_requests": self.failed_requests,
            "blocked_injections": self.blocked_injections,
            "avg_latency_ms": avg_latency,
            "total_estimated_tokens": self.total_estimated_tokens,
            "estimated_cost_usd": estimated_cost_usd,
        }


metrics_store = OperationalMetrics()