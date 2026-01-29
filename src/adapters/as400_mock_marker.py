from datetime import datetime

def mark_as400(customer_id: str, obligation_id: str, status: str) -> dict:
    return {
        "customer_id": customer_id,
        "obligation_id": obligation_id,
        "new_status": status,
        "marked_at": datetime.now().isoformat() + "Z"
    }
