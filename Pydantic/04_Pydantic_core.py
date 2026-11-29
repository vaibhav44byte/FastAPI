from pydantic import BaseModel,Field

## some basic concepts 

#1. Optional fields
class Student(BaseModel):
    name: str
    age: int
    phone: str | None = None

Student2 = Student(
    name='Rakhi',
    age=45,
    #phone='09876543'
)
print(Student2)

#2. Field() function
class Student1(BaseModel):
    name: str=Field(min_length=3)
    age: int=Field(gt=18,lt=60)

Student3 = Student1(
    name='Rakhi Bhadoriya',
    age=90
)
print(Student3)
