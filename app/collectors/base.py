from abc import ABC, abstractmethod
from typing import Generic, TypeVar

T = TypeVar("T")


class BaseCollector(ABC, Generic[T]):
    @abstractmethod
    def collect(self) -> list[T]:
        """Collect and return structured data."""
        raise NotImplementedError
