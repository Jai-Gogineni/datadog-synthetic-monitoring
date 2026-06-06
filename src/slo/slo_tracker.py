"""SLO tracking from Datadog synthetic results."""
from dataclasses import dataclass
from typing import Optional
from datetime import datetime, timedelta


@dataclass
class SyntheticResult:
    """Result from a synthetic test execution."""
    test_id: str
    passed: bool
    response_time_ms: float
    timestamp: datetime
    location: str


@dataclass
class SLOTarget:
    """SLO target configuration."""
    name: str
    target_percentage: float  # e.g., 99.9
    window_days: int = 30
    test_ids: list = None

    def __post_init__(self):
        if self.test_ids is None:
            self.test_ids = []


class SLOTracker:
    """Track SLOs based on Datadog synthetic test results."""

    def __init__(self):
        self._results: list[SyntheticResult] = []

    def add_result(self, result: SyntheticResult) -> None:
        self._results.append(result)

    def calculate_availability(self, test_id: str, window_days: int = 30) -> float:
        """Calculate availability percentage for a given test within a time window."""
        cutoff = datetime.now() - timedelta(days=window_days)
        relevant = [r for r in self._results if r.test_id == test_id and r.timestamp > cutoff]

        if not relevant:
            return 100.0

        passed = sum(1 for r in relevant if r.passed)
        return round((passed / len(relevant)) * 100, 4)

    def calculate_latency_p99(self, test_id: str, window_days: int = 30) -> float:
        """Calculate P99 latency for a test within a time window."""
        cutoff = datetime.now() - timedelta(days=window_days)
        times = sorted(
            r.response_time_ms for r in self._results
            if r.test_id == test_id and r.timestamp > cutoff
        )

        if not times:
            return 0.0

        idx = int(len(times) * 0.99)
        return times[min(idx, len(times) - 1)]

    def check_slo_compliance(self, target: SLOTarget) -> dict:
        """Check if SLO target is being met."""
        results = {}
        for test_id in target.test_ids:
            availability = self.calculate_availability(test_id, target.window_days)
            results[test_id] = {
                "availability": availability,
                "target": target.target_percentage,
                "compliant": availability >= target.target_percentage,
            }
        return results
