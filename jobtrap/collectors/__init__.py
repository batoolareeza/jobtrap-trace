from .base import Collector
from .local_folder import LocalFolderCollector
from .web_page import WebPageCollector

__all__ = ["Collector", "LocalFolderCollector", "WebPageCollector"]
