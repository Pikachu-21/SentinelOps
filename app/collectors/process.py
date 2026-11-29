
import logging

import psutil

from app.collectors.base import BaseCollector
from app.models.process import ProcessInfo


logger = logging.getLogger(__name__)


class ProcessCollector(BaseCollector[ProcessInfo]):
    def collect(self) -> list[ProcessInfo]:
        processes = []

        for proc in psutil.process_iter(
            attrs=["pid", "name", "memory_info"],
            ad_value=None,
        ):
            try:
                info = proc.info

                if info["name"] is None or info["memory_info"] is None:
                    continue

                memory_mb = info["memory_info"].rss / (1024 ** 2)

                cpu_percent = proc.cpu_percent(interval=None)

                processes.append(
                    ProcessInfo(
                        pid=info["pid"],
                        name=info["name"],
                        cpu_percent=cpu_percent,
                        memory_mb=memory_mb,
                    )
                )

            except (
                psutil.NoSuchProcess,
                psutil.AccessDenied,
                psutil.ZombieProcess,
            ):
                logger.debug(
                    "Skipping process that could not be inspected."
                )
                continue

        return processes
