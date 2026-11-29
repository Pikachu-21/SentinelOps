from abc import ABC, abstractmethod

from app.models.metric import Metric


class BaseCollector(ABC):

    @abstractmethod
    def collect(self) -> list[Metric]:
        """Collect and return system metrics."""
        raise NotImplementedError