"""Datadog API synthetic test definitions."""
from dataclasses import dataclass, field
from typing import Optional


@dataclass
class APITestConfig:
    """Configuration for a Datadog API synthetic test."""
    name: str
    url: str
    method: str = "GET"
    expected_status: int = 200
    timeout: int = 30
    frequency: int = 300  # seconds
    locations: list = field(default_factory=lambda: ["aws:us-east-1", "aws:eu-west-1"])
    headers: dict = field(default_factory=dict)
    assertions: list = field(default_factory=list)
    tags: list = field(default_factory=list)


class APISyntheticManager:
    """Manage Datadog API synthetic tests programmatically."""

    def __init__(self, api_key: Optional[str] = None, app_key: Optional[str] = None):
        self.api_key = api_key
        self.app_key = app_key
        self._tests: list[APITestConfig] = []

    def add_test(self, config: APITestConfig) -> None:
        self._tests.append(config)

    def build_test_payload(self, config: APITestConfig) -> dict:
        """Build Datadog API payload for synthetic test creation."""
        return {
            "name": config.name,
            "type": "api",
            "subtype": "http",
            "config": {
                "request": {
                    "method": config.method,
                    "url": config.url,
                    "headers": config.headers,
                    "timeout": config.timeout,
                },
                "assertions": config.assertions or [
                    {"type": "statusCode", "operator": "is", "target": config.expected_status},
                    {"type": "responseTime", "operator": "lessThan", "target": 5000},
                ],
            },
            "locations": config.locations,
            "options": {
                "tick_every": config.frequency,
                "min_failure_duration": 0,
                "min_location_failed": 1,
            },
            "tags": config.tags,
            "status": "live",
        }

    def get_all_tests(self) -> list[APITestConfig]:
        return self._tests


# Pre-defined API tests
HEALTH_CHECK_TEST = APITestConfig(
    name="API Health Check",
    url="https://api.example.com/health",
    method="GET",
    expected_status=200,
    frequency=60,
    tags=["team:sre", "service:api", "priority:p1"],
)

AUTH_ENDPOINT_TEST = APITestConfig(
    name="Auth Service Availability",
    url="https://api.example.com/auth/status",
    method="GET",
    expected_status=200,
    frequency=120,
    tags=["team:sre", "service:auth", "priority:p1"],
)
