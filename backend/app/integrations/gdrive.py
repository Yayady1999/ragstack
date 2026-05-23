"""Google Drive connector (stub).

Requires a Google service account JSON key and a folder ID.
This stub demonstrates the integration pattern — full OAuth / service-account
flow should be implemented for production use.
"""

from app.integrations.base import BaseConnector, FetchedDocument


class GoogleDriveConnector(BaseConnector):
    name = "gdrive"

    def validate_config(self, config: dict) -> None:
        if "folder_id" not in config:
            raise ValueError("Google Drive connector requires 'folder_id'")
        if "credentials_json" not in config:
            raise ValueError("Google Drive connector requires 'credentials_json' (service account key)")

    def fetch_documents(self, config: dict) -> list[FetchedDocument]:
        self.validate_config(config)
        # In production, use the Google Drive API:
        #   1. Authenticate with service account credentials
        #   2. List files in the specified folder
        #   3. Download each file as bytes
        #   4. Return as FetchedDocument list
        raise NotImplementedError(
            "Google Drive integration is stubbed. "
            "Implement using google-api-python-client with a service account."
        )
