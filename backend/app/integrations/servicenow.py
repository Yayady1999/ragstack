"""ServiceNow connector (stub).

Pulls knowledge-base articles via the ServiceNow REST API.
"""

from app.integrations.base import BaseConnector, FetchedDocument


class ServiceNowConnector(BaseConnector):
    name = "servicenow"

    def validate_config(self, config: dict) -> None:
        for key in ("instance_url", "username", "password"):
            if key not in config:
                raise ValueError(f"ServiceNow connector requires '{key}'")

    def fetch_documents(self, config: dict) -> list[FetchedDocument]:
        self.validate_config(config)
        # In production:
        #   1. GET /api/now/table/kb_knowledge with auth
        #   2. Iterate articles, extract body text
        #   3. Return as FetchedDocument list
        raise NotImplementedError(
            "ServiceNow integration is stubbed. "
            "Implement using the ServiceNow Table API (kb_knowledge)."
        )
