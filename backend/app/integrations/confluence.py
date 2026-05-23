"""Confluence Wiki connector (stub).

Pulls pages from a Confluence space via the REST API.
"""

from app.integrations.base import BaseConnector, FetchedDocument


class ConfluenceConnector(BaseConnector):
    name = "confluence"

    def validate_config(self, config: dict) -> None:
        for key in ("base_url", "space_key", "email", "api_token"):
            if key not in config:
                raise ValueError(f"Confluence connector requires '{key}'")

    def fetch_documents(self, config: dict) -> list[FetchedDocument]:
        self.validate_config(config)
        # In production:
        #   1. GET /wiki/rest/api/content?spaceKey=...&expand=body.storage
        #   2. Strip HTML from each page body
        #   3. Return as FetchedDocument list
        raise NotImplementedError(
            "Confluence integration is stubbed. "
            "Implement using the Confluence REST API v2."
        )
