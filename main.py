from fastapi import FastAPI , UploadFile,File
from fastapi.middleware.cors import CORSMiddleware
from pypdf import PdfReader
import requests
import json
app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

def analyze_with_ollama(resume_text):
    url="http://localhost:11434/api/generate"
    prompt=f"""
    Analyze the following resume.
    Return Only valid JSON format:{{
    "skills":[],
    "missing_skills":[],
    "suggestions":[]
    }}
    Rules:
    - Always return at least 3 items in each field
    - Be relevant to software/IT jobs
    - Do not return any extra text

    Resume:{resume_text}"""
    payload={"model":"mistral",
             "prompt":prompt,
             "stream":False}
    response = requests.post(url,json =payload)
    return response.json()["response"]

@app.get("/")
def home():
    return {"message":"AI Resume Analyzer Running"}
@app.post("/upload")

async def upload_resume(file:UploadFile=File(...)):
    reader =PdfReader(file.file)
    text =""
    for page in reader.pages:
        text += page.extract_text()
    ai_raw =analyze_with_ollama(text[:2000])
    try: 
        ai_data = json.loads(ai_raw)
    except:
        ai_data = {"error": "invalid ai respo","raw":ai_raw}
    return {
        "resume_preview":text[:300],
        "analysis":ai_data
    
    }
   
