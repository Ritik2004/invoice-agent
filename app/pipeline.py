from typing import TypedDict
from app.schemas import InvoiceSchema
from app.pdf_utils import extract_text_from_pdf
from app.extract import chain
from app.db import save_invoice
from langgraph.graph import StateGraph, START, END

class PipelineState(TypedDict):
    pdf_path:str
    text:str
    invoice:InvoiceSchema
    error:str | None 
    attempts:int


def read_pdf(state: PipelineState)->dict:
    path = state["pdf_path"]
    text_result = extract_text_from_pdf(path)
    return {"text":text_result}

def extract(state: PipelineState) -> dict:
    attempts = state.get("attempts",0)+1
    try:
        invoice = chain.invoke({"invoice_text":state["text"]})
        return {"invoice":invoice, "error":None, "attempts":attempts}
    except Exception as e:
        return {"error": str(e), "attempts": attempts}


def save(state: PipelineState) -> dict:
    save_invoice(state["invoice"])
    return {}

def after_extract(state:PipelineState)->str:
    if state["error"] is None:
        return "save_pdf"
    elif state["attempts"]<3:
        return "extract_pdf"
    else:
        return END

graph = StateGraph(PipelineState)
graph.add_node("read_pdf",read_pdf)
graph.add_node("extract_pdf",extract)
graph.add_node("save_pdf",save)
graph.add_edge(START, "read_pdf")
graph.add_edge("read_pdf","extract_pdf")
graph.add_edge("save_pdf", END)
graph.add_conditional_edges("extract_pdf", after_extract)

app = graph.compile()

if __name__ == "__main__":
    result = app.invoke({"pdf_path": "data/samples/acme_hosting.pdf"})
    print(result)