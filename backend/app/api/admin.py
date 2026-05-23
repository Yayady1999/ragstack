from fastapi import APIRouter, Depends

from app.core.auth import require_admin
from app.core.config import load_runtime_settings, save_runtime_settings
from app.integrations.registry import available_connectors, get_connector
from app.models.schemas import IntegrationSyncRequest, RuntimeSettings

router = APIRouter(prefix="/api/admin", tags=["admin"])


@router.get("/settings")
def get_settings(_user: dict = Depends(require_admin)):
    cfg = load_runtime_settings()
    # mask the API key for safety
    if cfg.get("api_key"):
        cfg["api_key"] = cfg["api_key"][:4] + "****"
    return cfg


@router.put("/settings")
def update_settings(body: RuntimeSettings, _user: dict = Depends(require_admin)):
    updates = body.model_dump(exclude_none=True)
    saved = save_runtime_settings(updates)
    if saved.get("api_key"):
        saved["api_key"] = saved["api_key"][:4] + "****"
    return saved


@router.get("/integrations")
def get_integrations(_user: dict = Depends(require_admin)):
    return {"available": available_connectors()}


@router.post("/integrations/sync")
def trigger_sync(body: IntegrationSyncRequest, _user: dict = Depends(require_admin)):
    connector = get_connector(body.connector)
    try:
        docs = connector.fetch_documents(body.config)
        return {"synced": len(docs)}
    except NotImplementedError as exc:
        return {"status": "stub", "message": str(exc)}
    except ValueError as exc:
        return {"status": "error", "message": str(exc)}
