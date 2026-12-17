"""One collector per source (P5: sites change, so each source gets its own small collector)."""
from abc import ABC, abstractmethod


class Collector(ABC):
    name = "base"

    def __init__(self, data_dir):
        self.data_dir = data_dir

    @abstractmethod
    def collect(self, *args, **kwargs) -> list[dict]:
        """Save raw items with save_snapshot and return the manifest entries."""
