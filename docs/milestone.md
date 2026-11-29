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

## Milestone 1.3: Process Monitoring

**Status:** Completed  
**Phase:** Phase 1 – Metrics Collection Engine

### Objective
Extend SentinelOps with process-level monitoring capabilities by collecting individual process CPU and memory usage, identifying processes using PID and name, and handling transient process-related errors.

### Implementation

- **Process Data Model:** Introduced an immutable `ProcessInfo` dataclass to represent process snapshots.
- **Generic Collector Interface:** Refactored `BaseCollector` to use Python generics, supporting collectors that return different structured data types.
- **Process Discovery:** Implemented process enumeration using `psutil.process_iter()`.
- **CPU Monitoring:** Captures process CPU utilization using `psutil`.
- **Memory Monitoring:** Captures resident memory usage (RSS) and converts it into MB.
- **Process Identification:** Records process IDs and names.
- **Error Handling:** Handles `NoSuchProcess`, `AccessDenied`, and `ZombieProcess` exceptions to prevent individual process failures from interrupting collection.
- **Filtering:** Skips process entries with unavailable required attributes.
- **Live Validation:** Extended the verification script to display the ten processes consuming the most resident memory.

### Process Information Collected

| Attribute | Description | Unit |
|---|---|---|
| PID | Process identifier | Integer |
| Name | Process name | String |
| CPU Usage | CPU utilization | Percent |
| Memory Usage | Resident memory consumption | MB |

### Testing and Validation

- Implemented unit tests for structured process information, missing attributes, and process disappearance.
- Simulated process termination during collection using mocked exceptions.
- Successfully executed the complete test suite.
- Validated live process discovery and memory-based sorting within the Codespace environment.

**Test Results:** 9/9 tests passed.

### Technical Stack

- Python
- psutil
- pytest
- unittest.mock
- dataclasses
- Generic typing
- logging
- Git and GitHub Codespaces

### Limitations

- Process CPU readings may initially report zero until subsequent sampling establishes a baseline.
- Process visibility and resource measurements depend on permissions and the process namespace available within the running Codespace.
- RSS measurements may include shared memory pages.

### Outcome

Successfully introduced process-level monitoring into SentinelOps. The project now supports aggregate CPU, memory and disk metrics alongside individual process snapshots. The generic collector interface allows the system to accommodate multiple data types, while defensive handling of transient process errors improves collection resilience.

## Milestone 1.4: Collection Integration and Refinement

**Status:** Completed  
**Phase:** Phase 1 – Metrics Collection Engine

### Objective
Integrate the individual system metric and process collectors into a unified monitoring engine capable of producing structured collection snapshots and handling component failures independently.

### Implementation

- **System Snapshot Model:** Introduced an immutable `SystemSnapshot` dataclass containing collection timestamps, system metrics, and process information.
- **Monitoring Engine:** Implemented a central orchestration component responsible for invoking the individual collectors and assembling collection results.
- **Collector Integration:** Integrated CPU, memory, disk, and process collectors into a unified collection cycle.
- **Failure Isolation:** Implemented exception handling to allow remaining collectors to operate when an individual collector fails unexpectedly.
- **Snapshot Timestamping:** Records a timezone-aware UTC timestamp at the beginning of each collection cycle.
- **Unified Entry Point:** Refactored the verification script to use the monitoring engine rather than directly invoking individual collectors.
- **Structured Output:** Consolidated aggregate system metrics and process snapshots into a single collection result.

### Architecture

The monitoring engine coordinates the following components:

- CPU Collector
- Memory Collector
- Disk Collector
- Process Collector

Aggregate metrics and process information are combined into a `SystemSnapshot` object.

### Testing and Validation

- Implemented tests for successful snapshot generation and collector integration.
- Simulated unexpected metric collector failures.
- Simulated process collector failures.
- Verified that remaining collection operations continue despite isolated failures.
- Executed the complete project test suite successfully.
- Validated live collection through the unified verification script.

**Test Results:** 12/12 tests passed.

### Technical Stack

- Python
- psutil
- pytest
- unittest.mock
- dataclasses
- Generic typing
- logging
- Git and GitHub Codespaces

### Limitations

- Collection is currently sequential rather than concurrent.
- Snapshot timestamps represent the beginning of a collection cycle, while individual metrics retain their own timestamps.
- Collection failures are logged but are not yet represented as structured collector health statuses in the snapshot.
- Collection is currently triggered manually through the verification script rather than through a scheduled monitoring loop.

### Outcome

Successfully consolidated the individual collectors into a unified monitoring engine. SentinelOps now produces structured collection snapshots containing CPU, memory, disk, and process information while maintaining isolation between collection components. The engine provides the foundational interface for subsequent persistence, API integration, monitoring rules, and automated collection.

## Milestone 2.1 — Database Initialization

### Objective
Establish a reliable database infrastructure for SentinelOps using SQLite, including configurable database paths, connection lifecycle management, and transaction handling.

### Implementation
- Created `app/storage/database.py` to encapsulate database configuration and connection management.
- Implemented configurable database paths using a default project-relative location and the `SENTINELOPS_DB_PATH` environment variable.
- Automatically created missing parent directories during database initialization.
- Implemented a custom connection context manager to manage connection lifecycle.
- Enabled named-row access using `sqlite3.Row`.
- Enabled SQLite foreign-key enforcement through connection-level configuration.
- Implemented automatic transaction commits on successful operations.
- Implemented transaction rollback on exceptions.
- Ensured connections are closed after use.
- Created `verify_database.py` to validate live database initialization.

### Testing and Validation
- Verified database file creation.
- Verified named-row access.
- Verified successful transaction commits.
- Verified transaction rollback behavior.
- Ran the complete pytest suite: 16 tests passed at the completion of this milestone.
- Successfully executed the live database initialization script.

### Outcome
SentinelOps now has a reusable SQLite database connection layer with configurable storage paths, transaction management, and connection lifecycle handling. This provides the foundation for schema creation and subsequent persistence operations.

### Limitations
- Database tables and schema were not yet defined at this milestone.
- Metric and process persistence were not yet implemented.
- Historical querying and database migrations were not yet implemented.


Metric(
    name="cpu_usage",
    value=40.0,
    unit="percent",
    timestamp=...,
    source="cpu",
)

## Milestone 2.3.1 — Metric Repository

### Objective
Implement a dedicated repository responsible for persisting collected system metrics into the SQLite database.

### Implementation
- Created `app/storage/metric_repository.py`.
- Implemented the `MetricRepository` class with dependency injection of the Database instance.
- Implemented batch metric insertion using `executemany()`.
- Associated metric records with their corresponding snapshot identifiers.
- Converted Python datetime objects into ISO 8601 timestamp strings.
- Used parameterized SQL queries.
- Leveraged the existing database connection manager for transaction handling.

### Testing and Validation
- Tested batch insertion of multiple metrics.
- Tested empty batch handling.
- Verified preservation of metric values, units, sources, and timestamps.
- Tested transaction rollback when a partially executed batch violates database constraints.
- Ran the complete pytest suite: 24 tests passed.
- Live validation performed using metrics collected by MonitoringEngine and persisted through MetricRepository.

### Outcome
SentinelOps now supports batch persistence of system metrics through a dedicated repository. Metric data can be associated with collection snapshots and stored in SQLite with transaction protection.

### Limitations
- Process persistence is not yet implemented.
- Historical metric retrieval methods are not yet implemented.
- Repository operations are not yet integrated into the MonitoringEngine's collection workflow.
- Snapshot creation and metric insertion are not yet coordinated as a single transaction.


## Milestone 2.4 — Process Repository

### Objective
Implement a dedicated repository for persisting process-level monitoring information into the SQLite database.

### Implementation
- Created `app/storage/process_repository.py`.
- Implemented the `ProcessRepository` class with dependency injection.
- Implemented batch process insertion using `executemany()`.
- Associated process records with their corresponding snapshot identifiers.
- Used parameterized SQL queries.
- Leveraged the existing database connection manager for transaction handling.

### Testing and Validation
- Tested batch insertion of multiple processes.
- Tested empty process list handling.
- Verified preservation of PID, process name, CPU utilization and memory usage.
- Tested transaction rollback when duplicate process identifiers violate the composite primary key.
- Ran the complete pytest suite: 28 tests passed.
- Live validation performed using processes collected by MonitoringEngine and persisted through ProcessRepository.

### Outcome
SentinelOps now supports persistent storage of both system metrics and process-level monitoring information.

### Limitations
- Historical process retrieval methods are not yet implemented.
- Repository operations are not yet integrated into the MonitoringEngine workflow.
- Snapshot creation and associated data persistence are not yet coordinated as a single transaction.

### Phase 2.5 — Historical Data Retrieval

**Status:** Completed

Implemented historical data retrieval functionality across all three persistence repositories.

**1. MetricRepository**
- Retrieve historical metrics from SQLite.
- Filter records by metric name.
- Filter records using start and end timestamps.
- Return records in chronological order.
- Support configurable result limits.
- Reconstruct database records into Metric objects.

**2. ProcessRepository**
- Retrieve processes belonging to a specific snapshot.
- Filter processes by name.
- Sort processes by CPU utilization.
- Support configurable result limits.
- Reconstruct database records into ProcessInfo objects.

**3. SnapshotRepository**
- Create snapshot records and retrieve generated snapshot IDs.
- Retrieve historical snapshots.
- Filter snapshots by timestamp range.
- Return snapshots in newest-first order.
- Support configurable result limits.

**4. Data Models**
- Introduced SnapshotRecord as a dedicated database representation.
- Preserved SystemSnapshot as the in-memory representation of a monitoring collection cycle.
- Maintained separation between collection models and persistence models.

**5. Validation**
- Added automated tests for all repository retrieval operations.
- Verified chronological ordering, filtering, result limits, and invalid input handling.
- Full automated test suite: 45 tests passed.
- Successfully executed verify_history.py against the SQLite database.
- Live verification persisted 8 metrics and 21 processes under a newly generated snapshot record and retrieved historical data successfully.

**Outcome:** SentinelOps can now persist and retrieve historical system metrics, process information, and snapshot records using SQLite.

### 2.6 Integrated Persistence Workflow — Completed

**Objective:** Introduce a centralized persistence service to coordinate the storage of system snapshots, metrics, and process information within a single atomic database transaction.

**Implementation:**
- Implemented `SnapshotPersistenceService` to coordinate all three repositories.
- Added `SnapshotPersistenceResult` as an immutable result model containing the snapshot ID and persistence counts.
- Reused a single SQLite database connection across all repository operations.
- Ensured transaction atomicity: successful operations commit together, while any insertion failure triggers a complete rollback.
- Updated `verify_history.py` to use the centralized persistence service.

**Validation:**
- Verified successful persistence of snapshots, metrics, and processes.
- Tested rollback when metric insertion fails.
- Tested rollback when process insertion fails after snapshot and metric insertion.
- Confirmed all 49 automated tests pass.

**Outcome:** SentinelOps now supports atomic persistence of complete monitoring snapshots, preventing partially stored monitoring records and improving data consistency.

### Phase 3: Rule-Based Monitoring and Incident Management

#### Milestone 3.1 — Monitoring Rule Models and Database Schema

**Status: Completed**

Implemented the foundational data models and database schema required for rule-based monitoring and incident management.

**Models introduced:**
- `MonitoringRule`: Represents a configurable monitoring rule, including its metric, comparison operator, threshold, severity, duration, and enabled state.
- `RuleEvaluation`: Represents the outcome of evaluating a monitoring rule against an observed metric.

**Database schema additions:**

Three new SQLite tables were introduced:

1. `monitoring_rules`
   - Stores monitoring rule definitions and configuration.
   - Supports comparison operators: `>`, `>=`, `<`, `<=`, and `==`.
   - Supports `info`, `warning`, and `critical` severity levels.
   - Stores rule duration and enabled state.

2. `rule_states`
   - Persists rule evaluation state.
   - Tracks pending violation start time, last evaluation time, and consecutive observation count.
   - Supports duration-based evaluation across application restarts.

3. `incidents`
   - Stores triggered incident information and lifecycle state.
   - Supports active and resolved incidents.
   - Records triggering values, latest observed values, thresholds, and timestamps.

**Database constraints and indexes:**
- Added foreign-key relationships between rules, rule states, and incidents.
- Added validation constraints for operators, severity, duration, and incident status.
- Added indexes for incident lookup by rule and status, and incident creation time.
- Added a partial unique index to enforce at most one active incident per monitoring rule.

**Verification:**
- Confirmed successful imports of both Phase 3 models.
- Successfully initialized the extended SQLite schema.
- Existing test suite passed: 49/49 tests.
- Existing Phase 2 persistence functionality remains intact.

**Outcome:** Established the data-model and database foundation for the rule evaluation engine and incident lifecycle management.

**Next milestone:** 3.2 — Monitoring Rule Repository.

### Milestone 3.2 — Monitoring Rule Repository

**Status: Completed**

Implemented the repository layer responsible for persisting, retrieving, and managing monitoring rules in SQLite.

**Implementation:**

Created `app/storage/rule_repository.py` with the following operations:

- `create_rule()`: Persists a new monitoring rule.
- `get_rule()`: Retrieves a rule using its unique identifier.
- `get_rules()`: Retrieves all rules, with optional filtering for enabled rules.
- `update_rule()`: Updates an existing rule's configuration.
- `set_rule_enabled()`: Enables or disables a rule without deleting its history.

**Design and engineering decisions:**

- Repository methods return strongly typed `MonitoringRule` objects instead of exposing raw database records.
- SQL queries use parameterized values.
- UTC timestamps are generated when rules are created.
- Write operations support optional caller-managed SQLite connections.
- Repository methods respect transaction ownership and support rollback.
- Duplicate rule identifiers are prevented by database primary-key constraints.
- Missing rules are handled through explicit return values rather than unnecessary exceptions.

**Testing and verification:**

Created `tests/test_rule_repository.py` with 17 tests covering:

- Rule creation and persistence.
- Disabled-rule persistence.
- Duplicate identifier handling.
- Caller-managed transactions and rollback.
- Rule retrieval and missing-rule handling.
- Listing and filtering enabled rules.
- Rule configuration updates.
- Enabling and disabling rules.
- Invalid enable/disable arguments.

**Outcome:** Established a dedicated persistence layer for configurable monitoring rules, separating database operations from future evaluation and incident-management logic.

**Verification:** Complete test suite passed — 66/66 tests.

**Next milestone:** 3.3 — Rule Evaluation Engine.

### Milestone 3.3.1 — Rule State Model and Repository

**Status:** Completed

Implemented persistent rule evaluation state management.

**Components added:**
- `RuleState`: immutable data model representing a rule's pending violation state.
- `RuleStateRepository`: repository responsible for retrieving, saving, updating, and resetting rule states.

**Key capabilities:**
- Tracks the first violating observation using `pending_since`.
- Records the latest evaluated observation using `last_evaluated_at`.
- Tracks consecutive violating observations.
- Uses SQLite upsert operations to update existing state records.
- Supports caller-managed database transactions.
- Preserves transactional rollback behavior.
- Enforces foreign-key relationships with monitoring rules.

**Testing:**
- 8 dedicated tests covering persistence, updates, resets, transactions, foreign-key enforcement, and model validation.
- Full test suite: 74 tests passed before the final exception-specific test refinement.

### Milestone 3.3.2 — Operator Comparison

**Status:** Completed

Implemented the comparison component of the Rule Evaluation Engine.

**Component added:**
- `RuleEvaluator` in `app/core/rule_evaluator.py`.

**Supported operators:**
- `>` — Greater than
- `>=` — Greater than or equal to
- `<` — Less than
- `<=` — Less than or equal to
- `==` — Equal to

**Implementation details:**
- Uses Python's standard `operator` module for comparison operations.
- Validates operators against the supported operator definitions.
- Raises a clear `ValueError` for unsupported operators.
- Keeps comparison logic independent of duration tracking, persistence, and incident management.

**Testing:**
- 16 dedicated test scenarios covering all supported operators, threshold boundaries, and invalid operators.
- Full test suite: 90 tests passed before the comparison implementation refinement.

### Milestone 3.3.2 — Operator Comparison

**Status:** Completed and verified

Implemented the comparison component of the Rule Evaluation Engine.

**Component added:**
- `RuleEvaluator` in `app/core/rule_evaluator.py`.

**Supported operators:**
- `>` — Greater than
- `>=` — Greater than or equal to
- `<` — Less than
- `<=` — Less than or equal to
- `==` — Equal to

**Implementation details:**
- Uses Python's standard `operator` module for comparison operations.
- Validates operators against the supported operator definitions.
- Raises a clear `ValueError` for unsupported operators.
- Keeps comparison logic independent of duration tracking, persistence, and incident management.

**Testing:**
- 16 dedicated test scenarios covering all supported operators, threshold boundaries, and invalid operators.
- Full test suite: 90/90 tests passed after implementation refinement.
