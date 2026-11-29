
from app.collectors.cpu import CPUCollector
from app.collectors.memory import MemoryCollector
from app.collectors.disk import DiskCollector
from app.collectors.process import ProcessCollector


def main():
    collectors = [
        CPUCollector(),
        MemoryCollector(),
        DiskCollector(),
    ]

    for collector in collectors:
        print(f"\nCollector: {collector.__class__.__name__}")
        metrics = collector.collect()

        for metric in metrics:
            print(
                f"{metric.name}: {metric.value:.2f} "
                f"{metric.unit} | source={metric.source} "
                f"| time={metric.timestamp.isoformat()}"
            )

    process_collector = ProcessCollector()
    processes = process_collector.collect()

    print("\nCollector: ProcessCollector")
    print(f"Processes discovered: {len(processes)}")

    top_processes = sorted(
        processes,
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
