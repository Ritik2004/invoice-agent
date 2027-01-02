from langchain_core.tools import tool
from app.db import get_overdue_invoices,get_total_spend, get_invoice
from datetime import date
from langchain_groq import ChatGroq
from langchain_core.messages import HumanMessage
from langchain_core.messages import SystemMessage
from app.rag import build_context
from langgraph.types import interrupt

llm = ChatGroq(model="openai/gpt-oss-120b", temperature=0)

@tool
def overdue_invoices():
    """It returns unpaid invoices whose due date has passed"""
    return get_overdue_invoices(str(date.today()))


@tool
def total_spend(category:str,start_date:str,end_date:str):
    """This gives us total spend of the particulur category which can be (software, hosting, travel, office, professional_services, marketing, other) that we pass in between given time interval.Dates must be YYYY-MM-DD."""
    return get_total_spend(category, start_date,end_date)

@tool
def search_invoice(query:str)->str:
    """Use it when you want to see whats written in invoices:items,services,descriptions. Please avoid
    it if u want to find total or overdue invoices because we have other tools for that."""
    return build_context(query)

@tool 
def draft_reminder(invoice_number:str)->str:
    """Draft a payment reminder email for one invoice, using its invoice number.
    It only returns the draft text. It never sends an email."""
    row = get_invoice(invoice_number)
    if row is None:
        return "Invoice not found"

    #  tuple unpcak
    vendor, email ,number, total, currency ,due = row  

    return f"""To: {email}
  Subject: Payment Reminder: {number}

   Hello {vendor},
   This is a reminder about invoice {number} for {total} {currency}, due on {due}.

   Regards,
   Account Team
"""

@tool
def send_email(to:str,subject:str,body:str) -> str:
    """Send an email. A human must approve it first."""
    approved = interrupt({"to":to,"subject":subject,"body":body})
    if approved is True:
        with open("data/outbox.txt","a") as f:
            f.write(f"To:{to}\n Subject:{subject} \n{body}\n-------\n")
        return "Email Sent"
    else:
        return "Email cancelled by user"
        





if __name__ == "__main__":
    print(search_invoice.invoke({"query":"printer toner"}))
    # tools_by_name = {
    #     "overdue_invoices":overdue_invoices,
    #     "total_spend":total_spend
    # }
    # llm_with_tools = llm.bind_tools([overdue_invoices,total_spend])
    # #ask the questions
    # messages = [
    #     SystemMessage(f"Today's date is {date.today()}."),
    #     HumanMessage("How much did I spend on software this quarter?")]
    # ai_msg = llm_with_tools.invoke(messages)
    # messages.append(ai_msg)

    # #get the ai tool request
    # tool_call = ai_msg.tool_calls[0]
    # print(tool_call)

    # #find the right tool by name save it and radd the result
    # tool = tools_by_name[tool_call["name"]]
    # result = tool.invoke(tool_call)
    # messages.append(result)

    # final = llm_with_tools.invoke(messages)
    # print(final.content)

    
