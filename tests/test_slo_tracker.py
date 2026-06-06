"""Tests for SLO tracker."""
import pytest
from datetime import datetime, timedelta
from src.slo.slo_tracker import SLOTracker, SyntheticResult, SLOTarget
from src.incidents.correlator import IncidentCorrelator, SyntheticFailure, Incident


class TestSLOTracker:
    def setup_method(self):
        self.tracker = SLOTracker()

    def test_perfect_availability(self):
        now = datetime.now()
        for i in range(100):
            self.tracker.add_result(SyntheticResult(
                test_id="test-1", passed=True, response_time_ms=50.0,
                timestamp=now - timedelta(hours=i), location="us-east-1"
            ))
        assert self.tracker.calculate_availability("test-1") == 100.0

    def test_partial_availability(self):
        now = datetime.now()
        for i in range(90):
            self.tracker.add_result(SyntheticResult(
                test_id="test-1", passed=True, response_time_ms=50.0,
                timestamp=now - timedelta(hours=i), location="us-east-1"
            ))
        for i in range(10):
            self.tracker.add_result(SyntheticResult(
                test_id="test-1", passed=False, response_time_ms=5000.0,
                timestamp=now - timedelta(hours=90 + i), location="us-east-1"
            ))
        assert self.tracker.calculate_availability("test-1") == 90.0

    def test_empty_results(self):
        assert self.tracker.calculate_availability("nonexistent") == 100.0

    def test_slo_compliance(self):
        now = datetime.now()
        for i in range(1000):
            self.tracker.add_result(SyntheticResult(
                test_id="api-health", passed=True, response_time_ms=45.0,
                timestamp=now - timedelta(minutes=i), location="us-east-1"
            ))
        target = SLOTarget(name="API Availability", target_percentage=99.9, test_ids=["api-health"])
        compliance = self.tracker.check_slo_compliance(target)
        assert compliance["api-health"]["compliant"] is True


class TestIncidentCorrelator:
    def test_correlate_failure_with_incident(self):
        correlator = IncidentCorrelator(correlation_window_minutes=15)
        now = datetime.now()

        incident = Incident(id="INC-1", title="API Outage", severity="sev1", started_at=now)
        failure = SyntheticFailure(
            test_id="test-1", test_name="Health Check",
            timestamp=now + timedelta(minutes=2), location="us-east-1", error_message="timeout"
        )

        correlator.add_incident(incident)
        correlated = correlator.correlate(failure)
        assert len(correlated) == 1
        assert correlated[0].id == "INC-1"

    def test_no_correlation_outside_window(self):
        correlator = IncidentCorrelator(correlation_window_minutes=15)
        now = datetime.now()

        incident = Incident(id="INC-1", title="Old Issue", severity="sev3", started_at=now - timedelta(hours=2))
        failure = SyntheticFailure(
            test_id="test-1", test_name="Health Check",
            timestamp=now, location="us-east-1", error_message="500 error"
        )

        correlator.add_incident(incident)
        correlated = correlator.correlate(failure)
        assert len(correlated) == 0
