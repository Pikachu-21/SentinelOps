
from app.core.engine import MonitoringEngine


def main():
    engine = MonitoringEngine()
    snapshot = engine.collect_snapshot()

    print(
        f"\nCollection Snapshot: "
        f"{snapshot.timestamp.isoformat()}"
    )

    print("\nSystem Metrics")

    for metric in snapshot.metrics:
        print(
            f"{metric.name}: {metric.value:.2f} "
            f"{metric.unit} | source={metric.source} "
            f"| time={metric.timestamp.isoformat()}"
        )

    print("\nProcess Monitoring")
    print(f"Processes discovered: {len(snapshot.processes)}")

    top_processes = sorted(
        snapshot.processes,
        key=lambda process: process.memory_mb,
        reverse=True,
    )[:10]

    for process in top_processes:
        print(
            f"PID={process.pid} | Name={process.name} "
            f"| CPU={process.cpu_percent:.2f}% "
            f"| Memory={process.memory_mb:.2f} MB"
        )


if __name__ == "__main__":
    main()
