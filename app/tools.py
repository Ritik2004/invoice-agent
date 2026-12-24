from langchain_core.tools import tool
from app.db import get_overdue_invoices,get_total_spend
from datetime import date
from langchain_groq import ChatGroq
from langchain_core.messages import HumanMessage
from langchain_core.messages import SystemMessage

llm = ChatGroq(model="openai/gpt-oss-120b", temperature=0)

@tool
def overdue_invoices():
    """It returns unpaid invoices whose due date has passed"""
    return get_overdue_invoices(str(date.today()))


@tool
def total_spend(category:str,start_date:str,end_date:str):
    """This gives us total spend of the particulur category which can be (software, hosting, travel, office, professional_services, marketing, other) that we pass in between given time interval.Dates must be YYYY-MM-DD."""
    return get_total_spend(category, start_date,end_date)


if __name__ == "__main__":
    tools_by_name = {
        "overdue_invoices":overdue_invoices,
        "total_spend":total_spend
    }
    llm_with_tools = llm.bind_tools([overdue_invoices,total_spend])
    #ask the questions
    messages = [
        SystemMessage(f"Today's date is {date.today()}."),
        HumanMessage("How much did I spend on software this quarter?")]
    ai_msg = llm_with_tools.invoke(messages)
    messages.append(ai_msg)

    #get the ai tool request
    tool_call = ai_msg.tool_calls[0]
    print(tool_call)

    #find the right tool by name save it and radd the result
    tool = tools_by_name[tool_call["name"]]
    result = tool.invoke(tool_call)
    messages.append(result)

    final = llm_with_tools.invoke(messages)
    print(final.content)

    
