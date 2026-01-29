from datetime import datetime
import uuid

def submit_to_portal(case_id: str, payload: dict) -> dict:

    return {
        "portal_radicado": f"EXT-{uuid.uuid4().hex[:10].upper()}",
        "submitted_at": datetime.now().isoformat() + "Z",
        "status": "RECEIVED"
    }
