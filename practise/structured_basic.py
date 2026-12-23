from pydantic import BaseModel, Field
from typing import Literal
from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate

class Movie(BaseModel):
    title:str = Field(description="The title of the movie")
    year:int = Field(description="The release year of the movie")
    genre:Literal["Action","Comedy","Drama","Horror","Romance"] = Field(description="The genre of the movie")

llm = ChatGroq(model="openai/gpt-oss-120b",temperature=0)

structured_llm = llm.with_structured_output(Movie, method="json_schema")

result = structured_llm.invoke("Tell me about the movie 'Inception'?")

print(type(result))
print(result)
print(result.year)