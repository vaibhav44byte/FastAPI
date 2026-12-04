from tokenize import String
from pydantic import BaseModel,Field,computed_field
from fastapi.responses import JSONResponse
from envs.langchain.Lib import json
from fastapi import FastAPI, Path, HTTPException, Query
from typing import Annotated,Literal, Optional

app = FastAPI()
# Pydantic model for patient data
class Patient(BaseModel):
    id: Annotated[str, Field(..., description="Unique identifier for the patient", example="P001")]
    name: Annotated[str,Field(...,description='Name of the patient',example='John Doe')] 
    city: Annotated[str,Field(...,description='City of the patient',example='New York')]
    age: Annotated[int,Field(...,gt=0,lt=150,description='Age of the patient')]
    gender: Annotated[Literal['male','female'],Field(...,description='Gender of the patient',example='male')]
    height: Annotated[float,Field(...,gt=0,description='Height of the patient',example='175.5')]
    weight: Annotated[float,Field(...,gt=0,description='Weight of the patient',example='70.0')]

    @computed_field
    @property
    def bmi(self) -> float:
        bmi = round(self.weight / ((self.height / 100) ** 2), 2)
        return bmi

    @computed_field
    @property
    def verdict(self) -> str:
        if self.bmi < 18.5:
            return 'Underweight'
        elif 18.5 <= self.bmi < 25:
            return 'Normal weight' 
        elif self.bmi <30:
            return 'Normal'
        else:
            return 'Overweight'

class PatientUpdate(BaseModel):
    name: Annotated[Optional[str], Field(default=None)]
    city: Annotated[Optional[str], Field(default=None)]
    age: Annotated[Optional[int], Field(default=None, gt=0)]
    gender: Annotated[Optional[Literal['male', 'female']], Field(default=None)]
    height: Annotated[Optional[float], Field(default=None, gt=0)]
    weight: Annotated[Optional[float], Field(default=None, gt=0)]



## Retrive part (GET)

def load_data():
    with open('patients.json', 'r') as file:
        data = json.load(file)
    return data

def save_data(data):
    with open('patients.json', 'w') as f:
        json.dump(data, f, indent=4)

@app.get("/")
def hello():
    return{'message':'Patient management System API'}

@app.get("/about")
def about():
    return{'message':'Fully functional API to manage your patient records'}

@app.get('/view')
def view():
    data = load_data()
    return data

@app.get('/patient/{patient_id}')
def view_patient(patient_id: str = Path(...,description='ID of the patient in the DB',example='P001')):
    # load all the patients 
    data = load_data()

    if patient_id in data:
        return data[patient_id]
    raise HTTPException(status_code=404,detail='Data not found')

@app.get('/sort')
def sort_patients(sort_by: str = Query(...,description='Sort on the basis of height, weight or bmi'),order: str = Query('asc',description='sort in asc or desc order')):
    valid_fields = ['height', 'weight', 'bmi']
    if sort_by not in valid_fields:
        raise HTTPException(status_code=400,detail=f'Invalid field select from {valid_fields}')

    if order not in ['asc','desc']:
        raise HTTPException(status_code=400,detail='Invalid order select from asc or desc')
    data = load_data()
    sort_order = True if order == 'desc' else False

    sorted_data=sorted(data.values(), key=lambda x: x[sort_by], reverse=sort_order)

    return sorted_data



## Create part (POST)

@app.post('/create')
def create_patient(patient: Patient):

    # load existing data
    data = load_data()
    
    # check if the patient already exists
    if patient.id in data:
        raise HTTPException(status_code=400, detail='Patient with this ID already exists')

    # new patient add to the database
    data[patient.id] = patient.model_dump(exclude=['id'])

    # save into json file
    save_data(data)
    # return success message
    return JSONResponse(content={'message': 'Patient created successfully'}, status_code=201)



## Update part (PUT)

@app.put('/edit/{patient_id}')
def update_patient(patient_id:str,patient_update: PatientUpdate):

    # Load existing data
    data = load_data()
    if patient_id not in data:
        raise HTTPException(status_code=404, detail='Patient not found')

    # existing patient data
    existing_patient_data = data[patient_id]

    updated_patient_data = patient_update.model_dump(exclude_unset=True)


    for key, value in updated_patient_data.items():
        existing_patient_data[key] = value

    #existing_patient_data -> pydantic object -> updated bmi + verdict 
    Patient_obj = Patient(id=patient_id, **existing_patient_data)

    #-> pydantic object -> dict
    existing_patient_data = Patient_obj.model_dump(exclude=['id'])

    # add this dict to data
    data[patient_id] = existing_patient_data

    #save data
    save_data(data)

    return JSONResponse(content={'message': 'Patient updated successfully'}, status_code=200)


## Delete part (DELETE)

@app.delete('/delete/{patient_id}')
def delete_patient(patient_id: str):
    #load data
    data = load_data()

    if patient_id not in data:
        raise HTTPException(status_code=404, detail='Patient not found')

    #delete patient
    del data[patient_id]

    save_data(data)

    return JSONResponse(content={'message': 'Patient deleted successfully'}, status_code=200)




