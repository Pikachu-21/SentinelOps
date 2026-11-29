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

## Milestone 1.2: Disk Metrics Collection

**Status:** Completed  
**Phase:** Phase 1 – Metrics Collection Engine

### Objective
Extend the metrics collection engine to support filesystem monitoring with configurable mount points, standardized measurements, and graceful error handling.

### Implementation

- **Disk Collector:** Implemented a dedicated disk collector using `psutil.disk_usage()`.
- **Configurable Mount Points:** Enabled monitoring of configurable filesystem mount points, defaulting to `/`.
- **Disk Metrics:** Collects disk utilization percentage, used space, free space, and total capacity.
- **Unit Conversion:** Converts disk capacity measurements from bytes to MB using a binary conversion factor.
- **Error Handling:** Handles filesystem-related `OSError` exceptions and returns an empty metric collection when measurements cannot be obtained.
- **Logging:** Uses Python's logging framework to record collection failures.
- **Modular Design:** Integrates with the existing abstract collector interface and standardized metric model.

### Metrics Collected

| Metric | Description | Unit |
|---|---|---|
| Disk Usage | Percentage of filesystem space utilized | Percent |
| Disk Used | Occupied filesystem capacity | MB |
| Disk Free | Available filesystem capacity | MB |
| Disk Total | Total filesystem capacity | MB |

### Testing and Validation

- Implemented unit tests for disk metric generation, custom mount point support, and error handling.
- Used mocked filesystem responses for deterministic testing.
- Simulated an inaccessible filesystem to validate graceful failure behavior.
- Executed the complete project test suite successfully.
- Validated live disk metrics through the verification script.

**Test Results:** 6/6 tests passed.

### Technical Stack

- Python
- psutil
- pytest
- unittest.mock
- logging
- Git and GitHub Codespaces

### Limitations

Filesystem metrics currently reflect the filesystem accessible within the running Codespace environment. They do not necessarily represent the physical host's disk utilization.

### Outcome

Successfully extended the SentinelOps monitoring engine to support disk monitoring alongside CPU and memory collection. The disk collector introduces configurable filesystem targeting and graceful error handling, laying the groundwork for monitoring rules, incident detection, and persistent metric storage.