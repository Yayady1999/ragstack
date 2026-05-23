"""Connector registry — maps connector names to their classes."""

from app.integrations.base import BaseConnector
from app.integrations.confluence import ConfluenceConnector
from app.integrations.gdrive import GoogleDriveConnector
from app.integrations.servicenow import ServiceNowConnector

_CONNECTORS: dict[str, type[BaseConnector]] = {
    "gdrive": GoogleDriveConnector,
    "servicenow": ServiceNowConnector,
    "confluence": ConfluenceConnector,
}


def get_connector(name: str) -> BaseConnector:
    cls = _CONNECTORS.get(name)
    if cls is None:
        raise ValueError(f"Unknown connector: {name}. Available: {list(_CONNECTORS)}")
    return cls()


def available_connectors() -> list[str]:
    return list(_CONNECTORS.keys())
