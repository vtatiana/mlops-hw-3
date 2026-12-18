import uuid

PROPOSALS= {}

def create_proposal(user, token, service_id, subject, description, priority= "P3"):
    pid= str(uuid.uuid4())
    PROPOSALS[pid]= {
        "user_id": user["user_id"],
        "tenant_id": user["tenant_id"],
        "token": token,
        "service_id": service_id,
        "subject": subject,
        "description": description,
        "priority": priority,
        "confirmed": False,
    }
    return   pid

def confirm_proposal(pid, user_id):
    p= PROPOSALS.get(pid)
    if not p:
        return   {"error": "not found"}
    if p["user_id"] != user_id:
        return   {"error": "forbidden"}
    if p["confirmed"]:
        return   {"error": "already confirmed"}
    p["confirmed"]= True
    return   p
