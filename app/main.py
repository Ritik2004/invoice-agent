from fastapi import FastAPI
from langchain_core.messages import HumanMessage
from pydantic import BaseModel
from app.agent import app as agent_app
from langgraph.types import Command
from app.pipeline import app as pipeline_app
from fastapi import UploadFile
from pathlib import Path

UPLOAD_DIR = Path("data/upload")

api = FastAPI()

class AskRequest(BaseModel):
    question:str
    thread_id:str

class ApproveRequest(BaseModel):
    thread_id:str
    approved:bool

@api.get("/health")
def health():
    return {"status":"ok"}


@api.post("/ask")
def ask(req: AskRequest):
    config = {"configurable":{"thread_id":req.thread_id}}
    result = agent_app.invoke({"messages":[HumanMessage(req.question)]},config)

    if "__interrupt__" in result:
        draft = result["__interrupt__"][0].value
        return {"status":"pending approval", "draft":draft}
    return {"answer":result["messages"][-1].content}

@api.post("/approve")
def approve(req:ApproveRequest):
    config = {"configurable":{"thread_id":req.thread_id}}
    result = agent_app.invoke(Command(resume=req.approved), config)
    return {"answer":result["messages"][-1].content}


@api.post("/upload")
def upload(file: UploadFile):
    UPLOAD_DIR.mkdir(exist_ok=True)
    name = Path(file.filename).name
    path = UPLOAD_DIR / name

    with open(path,"wb") as f:
        f.write(file.file.read())

    result = pipeline_app.invoke({"pdf_path":str(path)})
    if result.get("error"):
        return {"status": "failed", "error": result["error"]}
    return {"status": "saved", "invoice_number": result["invoice"].invoice_number}
