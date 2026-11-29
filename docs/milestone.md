# SentinelOps – Development Milestones

## Milestone 1.1: CPU and Memory Metrics Collection

**Status:** Completed  
**Phase:** Phase 1 – Metrics Collection Engine

### Objective
Implement the foundational metrics collection mechanism for SentinelOps by developing independent CPU and memory collectors with a standardized metric representation.

### Implementation

- **Metric Model:** Introduced a standardized, immutable metric data structure using Python dataclasses.
- **Base Collector:** Established an abstract collector interface to ensure consistency across future collector implementations.
- **CPU Collector:** Implemented CPU utilization collection using `psutil`.
- **Memory Collector:** Implemented memory utilization, used memory, and available memory collection using `psutil`.
- **Timestamping:** Each metric is recorded with a timezone-aware UTC timestamp.
- **Modular Architecture:** Separated metric models, collector interfaces, and individual collector implementations.

### Metrics Collected

| Metric | Description | Unit |
|---|---|---|
| CPU Usage | CPU utilization | Percent |
| Memory Usage | Percentage of memory utilized | Percent |
| Memory Used | Amount of memory currently used | MB |
| Memory Available | Amount of memory available | MB |

### Testing and Validation

- Implemented unit tests for metric creation, CPU collection, and memory collection.
- Used mocking to simulate system metric values and validate collector behavior deterministically.
- Successfully executed all three unit tests using pytest.
- Validated live metric collection through a temporary verification script.

**Test Results:** 3/3 tests passed.

### Technical Stack

- Python
- psutil
- pytest
- unittest.mock
- Git and GitHub Codespaces

### Limitations

Live metrics currently reflect the system environment accessible to the running Codespace. They do not necessarily represent unrestricted host-level metrics.

### Outcome

Successfully established the foundational metrics collection layer for SentinelOps. The system now supports standardized, timestamped CPU and memory metrics, providing the foundation for persistent storage, monitoring rules, and incident detection in subsequent milestones.