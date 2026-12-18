import httpx
import os

DOMAIN_URL= os.environ.get("DOMAIN_API_URL", "http://domain_service:8080")

def _headers(token):
    return   {"Authorization": f"Bearer {token}"}

def tool_get_account(token):
    r= httpx.get(f"{DOMAIN_URL}/account", headers=_headers(token), timeout=10)
    r.raise_for_status()
    return   r.json()

def tool_get_service_status(token, service_id, region= "eu"):
    r= httpx.get(
        f"{DOMAIN_URL}/service_status",
        params={"service_id": service_id, "region": region},
        headers=_headers(token),
        timeout=10,
    )
    r.raise_for_status()
    return   r.json()

def tool_get_ticket(token, ticket_id):
    r= httpx.get(f"{DOMAIN_URL}/ticket/{ticket_id}", headers=_headers(token), timeout=10)
    r.raise_for_status()
    return   r.json()

def tool_create_ticket(token, service_id, subject, description, priority= "P3", idempotency_key= "key"):
    body= {
        "service_id": service_id,
        "subject": subject,
        "description": description,
        "priority": priority,
        "idempotency_key": idempotency_key,
    }
    r= httpx.post(f"{DOMAIN_URL}/tickets", json=body, headers=_headers(token), timeout=10)
    r.raise_for_status()
    return   r.json()
