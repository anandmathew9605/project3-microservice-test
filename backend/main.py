from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import boto3
import json

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

class Query(BaseModel):
    text: str

bedrock = boto3.client(service_name='bedrock-runtime', region_name='us-east-1')

@app.post("/api/analyze")
async def analyze_logs(query: Query):
    model_id = 'anthropic.claude-3-haiku-20240307-v1:0'
    prompt = f"System: You are a DevOps assistant. User asks: {query.text}"
    body = json.dumps({
        "anthropic_version": "bedrock-2023-05-31",
        "max_tokens": 500,
        "messages": [{"role": "user", "content": prompt}]
    })
    response = bedrock.invoke_model(body=body, modelId=model_id)
    response_body = json.loads(response.get("body").read())
    return {"reply": response_body.get("content")[0].get("text")}

@app.get("/api/health")
def health():
    return {"status": "healthy"}
