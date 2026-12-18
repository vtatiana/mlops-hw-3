import asyncio

REQUESTS= {}

class RequestState:
    def __init__(self, request_id):
        self.request_id= request_id
        self.status= "running"
        self.queue= asyncio.Queue()
        self.cancelled= False
        self.task= None

def create_request(request_id):
    st= RequestState(request_id)
    REQUESTS[request_id]= st
    return   st

def get_request(request_id):
    return   REQUESTS.get(request_id)

def cancel_request(request_id):
    st= REQUESTS.get(request_id)
    if not st:
        return   False
    st.cancelled= True
    if st.task:
        st.task.cancel()
    st.status= "cancelled"
    return   True

IDEMPOTENCY= {}

def get_by_idempotency(key):
    return   IDEMPOTENCY.get(key)

def save_idempotency(key, request_id):
    IDEMPOTENCY[key]= request_id
