import os
import json
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

# Point the standard client to OpenRouter's servers
client = OpenAI(
  base_url="https://openrouter.ai/api/v1",
  api_key=os.environ.get("OPENROUTER_API_KEY"),
)

app = FastAPI(title="ReNode API")

# Mock Database
db = {"reduce": [], "reuse": [], "recycle": []}

class EvaluateRequest(BaseModel):
    device: str
    age: int
    condition: str

class CommitRequest(BaseModel):
    device: str
    age: int
    condition: str
    reasoning: str
    final_route: str

@app.post("/api/evaluate")
async def evaluate_hardware(data: EvaluateRequest):
    prompt = f"""
    Analyze this hardware for e-waste triage:
    Device: {data.device}, Age: {data.age} yrs, Condition: {data.condition}
    
    You must respond in valid JSON format.
    Return ONLY a JSON object with exactly two keys: 
    {{"suggested_route": "reduce", "reasoning": "1-sentence why"}}
    (suggested_route must be exactly "reduce", "reuse", or "recycle").
    """
    try:
        completion = client.chat.completions.create(
            model="openrouter/free", # Using the free Llama 3.1 endpoint!
            messages=[{"role": "user", "content": prompt}],
        )
        
        # Extract the text and aggressively strip any markdown formatting
        result_text = completion.choices[0].message.content
        clean_text = result_text.replace("```json", "").replace("```", "").strip()
        
        return json.loads(clean_text)
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/commit")
async def commit_hardware(data: CommitRequest):
    route = data.final_route.lower()
    if route not in db: raise HTTPException(status_code=400)
    db[route].append(data.dict())
    return {"message": "Success"}

@app.get("/api/inventory/{route}")
async def get_inventory(route: str):
    return {"items": db.get(route, [])}