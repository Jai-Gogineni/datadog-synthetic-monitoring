"""Correlate synthetic test failures with incidents."""
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from typing import Optional


@dataclass
class SyntheticFailure:
    """A synthetic test failure event."""
    test_id: str
    test_name: str
    timestamp: datetime
    location: str
    error_message: str


@dataclass
class Incident:
    """An incident record."""
    id: str
    title: str
    severity: str
    started_at: datetime
    resolved_at: Optional[datetime] = None
    services: list = field(default_factory=list)


class IncidentCorrelator:
    """Correlate synthetic failures with known incidents."""

    def __init__(self, correlation_window_minutes: int = 15):
        self.correlation_window = timedelta(minutes=correlation_window_minutes)
        self._incidents: list[Incident] = []
        self._failures: list[SyntheticFailure] = []

    def add_incident(self, incident: Incident) -> None:
        self._incidents.append(incident)

    def add_failure(self, failure: SyntheticFailure) -> None:
        self._failures.append(failure)

    def correlate(self, failure: SyntheticFailure) -> list[Incident]:
        """Find incidents that correlate with a synthetic failure."""
        correlated = []
        for incident in self._incidents:
            time_diff = abs((failure.timestamp - incident.started_at).total_seconds())
            if time_diff <= self.correlation_window.total_seconds():
                correlated.append(incident)
        return correlated

    def get_uncorrelated_failures(self) -> list[SyntheticFailure]:
        """Find synthetic failures with no matching incident (potential new issues)."""
        uncorrelated = []
        for failure in self._failures:
            if not self.correlate(failure):
                uncorrelated.append(failure)
        return uncorrelated
