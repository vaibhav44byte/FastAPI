from pydantic import BaseModel,Field,model_validator,computed_field

## some basic concepts 

#1. Optional fields
class Student(BaseModel):
    name: str
    age: int #these are required fields
    #phone: str | None = None
    password: str | None = None
    confirm_password: str | None = None

Student2 = Student(
    name='Rakhi',
    age=45
    #phone='09876543'
)
print(Student2)

# Validators
#2. Field() function - there is also an @field_validator used for validation of fields
class Student1(BaseModel):
    name: str=Field(min_length=3)
    age: int=Field(gt=18,lt=60)

Student3 = Student1(
    name='Rakhi Bhadoriya',
    age=45
)
print(Student3)

#3. Model validator

class Child(BaseModel):
    name: str
    age: int #these are required fields
    #phone: str | None = None
    password: str | None = None
    confirm_password: str | None = None
    @model_validator(mode='after')
    def check_password(self):
        if self.password != self.confirm_password:
            raise ValueError('Password and confirm password do not match')

        return self

student4 = Child(
    name='Vaibhav',
    age=20,
    password='1234567',
    confirm_password='1234567'
)

print(student4)

#4. Computed fields

class marks(BaseModel):
    name: str
    marks1: int
    marks2: int
    marks3: int

    @computed_field
    @property
    def total_marks(self)-> int:
        return self.marks1 + self.marks2 + self.marks3

Student5 = marks(
    name='sunny',
    marks1=45,
    marks2=50,
    marks3=55
)
print(Student5.total_marks)

#5. Nested models
class Address(BaseModel):
    city: str
    state: str
    pincode: int


class Academic(BaseModel):
    branch: str
    semester: int

class Student_profile(BaseModel):
    name: str
    age: int
    address: Address
    academic: Academic

Student6 = Student_profile(
    name='Rakhi',
    age=45,
    address=Address(
        city='Indore',
        state='Madhya Pradesh',
        pincode=452001
    ),
    academic=Academic(
        branch='CSE',
        semester=6
    )
)

print(Student6)

#6. Serialization
print(Student2.model_dump()) # Converts model to dictionary
print(Student2.model_dump_json()) # Converts model to JSON string

# Deserialization - student = json.loads(json_data)





