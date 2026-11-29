from app.collectors.cpu import CPUCollector
from app.collectors.memory import MemoryCollector
from app.collectors.disk import DiskCollector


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


if __name__ == "__main__":
    main()