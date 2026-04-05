import os
import uvicorn
import base64
import io
import numpy as np
from PIL import Image
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from datetime import datetime
from dotenv import load_dotenv
from google import genai
from google.genai import types

# Load Environment
current_dir = os.path.dirname(os.path.abspath(__file__))
env_path = os.path.join(current_dir, ".env")
load_dotenv(dotenv_path=env_path)

api_key = os.getenv("GEMINI_API_KEY")
if not api_key:
    raise ValueError(f"❌ GEMINI_API_KEY is missing! Check your .env file.")

client = genai.Client(api_key=api_key)
app = FastAPI(title="OpsNerve RAG Agent")

# ==========================================
# 🌐 CORS CONFIGURATION
# ==========================================
# Allow the Next.js frontend to talk to the Python backend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ==========================================
# 📚 KNOWLEDGE BASE (Mock Vector DB)
# ==========================================
COMPANY_RUNBOOKS = [
    {
        "title": "Fixing OutOfMemory (OOMKilled) Pods",
        "content": "If a pod crashes with OOMKilled, it exceeded its memory limit. Action: Edit the deployment YAML. Increase memory limits by 256Mi and requests by 128Mi. Run: `kubectl set resources deployment <app> --limits=memory=<new_limit> --requests=memory=<new_request>`"
    },
    {
        "title": "Database Connection Timeouts",
        "content": "If the app cannot connect to the DB, verify the VPC peering and check if the max_connections limit on Postgres is reached. Action: Scale up the PgBouncer instance."
    }
]

RUNBOOK_EMBEDDINGS = []

def embed_text(text: str) -> np.ndarray:
    """Converts text into a multi-dimensional float array using Gemini's active unified embedding model."""
    response = client.models.embed_content(
        model='gemini-embedding-001',
        contents=text
    )
    return np.array(response.embeddings[0].values)

def compute_cosine_similarity(vec_a: np.ndarray, vec_b: np.ndarray) -> float:
    """Calculates how closely related two vectors are (0.0 to 1.0)."""
    dot_product = np.dot(vec_a, vec_b)
    norm_a = np.linalg.norm(vec_a)
    norm_b = np.linalg.norm(vec_b)
    return dot_product / (norm_a * norm_b)

@app.on_event("startup")
async def startup_event():
    """Pre-compute vector embeddings for our runbooks when the server starts."""
    print("📚 Initializing Knowledge Base Vectors with gemini-embedding-001...")
    for rb in COMPANY_RUNBOOKS:
        vector = embed_text(rb['title'] + " " + rb['content'])
        RUNBOOK_EMBEDDINGS.append({"runbook": rb, "vector": vector})
    print(f"✅ Loaded {len(RUNBOOK_EMBEDDINGS)} runbooks into memory.")

# ==========================================
# 🧠 AGENT ROUTING LOGIC
# ==========================================
class SystemAlert(BaseModel):
    alert_id: str
    service_name: str
    severity: str
    timestamp: str
    raw_logs: str
    dashboard_image_b64: str

@app.post("/api/v1/alerts/incoming")
async def receive_alert(alert: SystemAlert):
    print(f"\n[{datetime.now().strftime('%H:%M:%S')}] 🚨 ALERT: {alert.service_name} 🚨")
    
    try:
        # STEP 1: Multimodal Diagnosis (The "Eyes")
        image_data = base64.b64decode(alert.dashboard_image_b64)
        img = Image.open(io.BytesIO(image_data))
        
        vision_prompt = f"Analyze these logs: {alert.raw_logs}\nAnd this metric graph. What is the root cause? Be concise."
        
        print("⏳ Agent is analyzing visual metrics and text logs...")
        vision_response = client.models.generate_content(
            model='gemini-2.5-flash',
            contents=[vision_prompt, img]
        )
        diagnosis = vision_response.text.strip()
        print(f"💡 DIAGNOSIS: {diagnosis}")

        # STEP 2: Vector Retrieval (The "Memory")
        print("🔍 Searching Knowledge Base for relevant runbooks...")
        diagnosis_vector = embed_text(diagnosis)
        
        best_runbook = None
        highest_score = -1.0
        
        for item in RUNBOOK_EMBEDDINGS:
            score = compute_cosine_similarity(diagnosis_vector, item["vector"])
            if score > highest_score:
                highest_score = score
                best_runbook = item["runbook"]
                
        print(f"📘 FOUND RUNBOOK: '{best_runbook['title']}' (Confidence: {highest_score:.2f})")

        # STEP 3: Action Formulation (The "Hands")
        print("⚙️ Formulating execution plan...")
        action_prompt = f"""
        You are a Senior SRE. 
        Diagnosis: {diagnosis}
        Company Runbook to apply: {best_runbook['content']}
        Service Name: {alert.service_name}
        
        Provide the exact terminal command or steps the human SRE needs to run to fix this right now.
        Format it cleanly.
        """
        
        action_response = client.models.generate_content(
            model='gemini-2.5-flash',
            contents=action_prompt
        )
        
        execution_plan = action_response.text.strip()
        print(f"\n🚀 EXECUTION PLAN:\n{execution_plan}\n")

        return {
            "status": "plan_ready",
            "alert_id": alert.alert_id,
            "diagnosis": diagnosis,
            "runbook_used": best_runbook['title'],
            "execution_plan": execution_plan
        }

    except Exception as e:
        print(f"❌ Error: {str(e)}")
        raise HTTPException(status_code=500, detail="Agent failure")

if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)