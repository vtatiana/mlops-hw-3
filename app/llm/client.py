import os
from openai import OpenAI

def get_client():
    base_url= os.environ.get("LLM_BASE_URL", "https://chat.immers.cloud/v1/endpoints/generate/")
    api_key= os.environ.get("LLM_API_KEY", "")
    return   OpenAI(api_key= api_key, base_url= base_url)

def get_model():
    return   os.environ.get("LLM_MODEL", "gemma-4-26b-a4b-it")

def chat_once(messages):
    client= get_client()
    resp= client.chat.completions.create(
        model= get_model(),
        messages= messages,
        max_tokens= 200,
    )
    return   resp.choices[0].message.content
