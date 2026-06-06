"""Datadog browser synthetic test configurations."""
from dataclasses import dataclass, field
from typing import Optional


@dataclass
class BrowserStep:
    """A single step in a browser synthetic test."""
    name: str
    action: str  # click, type, navigate, assert
    selector: Optional[str] = None
    value: Optional[str] = None
    wait_ms: int = 1000


@dataclass
class BrowserTestConfig:
    """Configuration for a Datadog browser synthetic test."""
    name: str
    start_url: str
    steps: list = field(default_factory=list)
    frequency: int = 900
    locations: list = field(default_factory=lambda: ["aws:us-east-1"])
    tags: list = field(default_factory=list)
    viewport: dict = field(default_factory=lambda: {"width": 1440, "height": 900})


class BrowserSyntheticManager:
    """Manage Datadog browser synthetic tests."""

    def __init__(self):
        self._tests: list[BrowserTestConfig] = []

    def add_test(self, config: BrowserTestConfig) -> None:
        self._tests.append(config)

    def build_test_payload(self, config: BrowserTestConfig) -> dict:
        return {
            "name": config.name,
            "type": "browser",
            "config": {
                "request": {"url": config.start_url},
                "variables": [],
            },
            "locations": config.locations,
            "options": {
                "tick_every": config.frequency,
                "device_ids": ["chrome.laptop_large"],
            },
            "tags": config.tags,
            "status": "live",
        }


# Pre-defined browser tests
LOGIN_FLOW_TEST = BrowserTestConfig(
    name="User Login Flow",
    start_url="https://app.example.com/login",
    steps=[
        BrowserStep(name="Enter email", action="type", selector="#email", value="test@example.com"),
        BrowserStep(name="Enter password", action="type", selector="#password", value="{{SYNTHETIC_PASSWORD}}"),
        BrowserStep(name="Click login", action="click", selector="#login-button"),
        BrowserStep(name="Verify dashboard", action="assert", selector=".dashboard-title"),
    ],
    tags=["team:frontend", "flow:login", "priority:p1"],
)
