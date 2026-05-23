"""Base connector interface for external integrations."""

from abc import ABC, abstractmethod
from dataclasses import dataclass


@dataclass
class FetchedDocument:
    filename: str
    content: bytes
    source: str


class BaseConnector(ABC):
    """All integration connectors implement this interface."""

    @abstractmethod
    def validate_config(self, config: dict) -> None:
        """Raise ValueError if the config is incomplete."""

    @abstractmethod
    def fetch_documents(self, config: dict) -> list[FetchedDocument]:
        """Download documents and return them as in-memory blobs."""
