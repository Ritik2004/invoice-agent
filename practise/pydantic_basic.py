from pydantic import BaseModel, ValidationError, Field
from datetime import date

class Person(BaseModel):
    name:str
    age:int
    birthday:date

try:
    p = Person(name="John Doe", age=30, birthday="1990-01-01")
    print(type(p.age))
except ValidationError as e:
    print(e)