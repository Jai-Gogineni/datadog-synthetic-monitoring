# Datadog Synthetic Monitoring

[![CI](https://github.com/Jai-Gogineni/datadog-synthetic-monitoring/actions/workflows/ci.yml/badge.svg)](https://github.com/Jai-Gogineni/datadog-synthetic-monitoring/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.11](https://img.shields.io/badge/Python-3.11-blue.svg)](https://www.python.org/downloads/)

Comprehensive Datadog synthetic monitoring framework with API/browser tests, SLO tracking, and incident correlation for production observability.

## Architecture

```mermaid
graph TB
    subgraph Synthetic Tests
        API[API Tests] --> DD[Datadog Platform]
        BRW[Browser Tests] --> DD
    end

    subgraph SLO Tracking
        DD --> ST[SLO Tracker]
        ST --> AV[Availability %]
        ST --> LAT[Latency P99]
        ST --> COMP[Compliance Check]
    end

    subgraph Incident Correlation
        DD --> |Failures| IC[Incident Correlator]
        IC --> CORR[Correlated Incidents]
        IC --> UNC[Uncorrelated = New Issues]
    end

    subgraph Alerting
        ST --> |SLO Breach| ALERT[Alert Manager]
        IC --> |New Issue| ALERT
        ALERT --> PD[PagerDuty]
        ALERT --> SL[Slack]
    end
```

## Quick Start

```bash
git clone https://github.com/Jai-Gogineni/datadog-synthetic-monitoring.git
cd datadog-synthetic-monitoring
pip install pytest pyyaml
pytest tests/ -v
```

## Project Structure

```
├── src/
│   ├── synthetics/
│   │   ├── api_tests.py          # API synthetic test definitions
│   │   └── browser_tests.py      # Browser synthetic configs
│   ├── slo/
│   │   └── slo_tracker.py        # SLO tracking from synthetics
│   └── incidents/
│       └── correlator.py         # Correlate synthetics with incidents
├── config/
│   ├── monitors.yaml             # Monitor definitions
│   └── synthetics.yaml           # Synthetic test configs
├── tests/
│   └── test_slo_tracker.py
├── requirements.txt
└── .github/workflows/ci.yml
```

## Features

- **API Synthetics** — Multi-region HTTP endpoint monitoring
- **Browser Tests** — Full user flow validation
- **SLO Tracking** — Availability and latency SLO calculations
- **Incident Correlation** — Match failures with known incidents
- **YAML Config** — Declarative test and monitor definitions

## License

MIT
