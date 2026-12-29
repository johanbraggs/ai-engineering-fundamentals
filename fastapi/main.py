from fastapi import FastAPI, Path, HTTPException, Query
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field, computed_field
from typing import Annotated, Literal
import json

app=FastAPI()

class Patient(BaseModel):
    id: Annotated[str, Field(..., description="Id Of the Patient", example="P001")]
    name: Annotated[str, Field(..., description="Name of the custoimer")]
    city: Annotated[str, Field(..., description="City of the Patient")]
    age: Annotated[int, Field(..., gt=0, lt=120, description="age of the Patient")]
    gender: Annotated[Literal['male','female','other'], Field(..., description="gender of the patient")]
    height: Annotated[float, Field(..., gt=0, description='height of patient in meters')]
    weight: Annotated[float, Field(..., gt=0, description="Weight of the Patient in Kgs")]

    @computed_field
    @property
    def verdict(self)-> str:
        if self.weight< 18:
            return 'Underweight'
        if self.weight<25:
            return 'Normal'
        if self.weight<30:
            return 'Overweight'

    @computed_field
    @property
    def bmi(self)-> float:
        bmi= round((self.weight)/(self.height**2),2)
        return bmi



def load_data():
    with open('patient.json', 'r') as f:
        data=json.load(f)
    return data

def save_data(data):
    with open('patient.json', 'w') as f:
        json.dump(data,f)

@app.get("/")
def hello():
    return {"message": "hello"}

@app.get("/about")
def about():
    return {"message": "trying to learn fast api"}

@app.get('/view')
def view():
    data=load_data()
    return data

@app.get('/patient/{patient_id}')
def view_patient(patient_id: str= Path(..., description='ID of the Patient', example="P001")):
    data=load_data()
    if patient_id in data:
        return data[patient_id]
    raise HTTPException(status_code=404, detail='Patient Not Found')

@app.get('/sort')
def sort_patient(sort_by: str = Query(..., description="Sort on basis or Height, weight or bmi", ), order: str=Query('asc', description="sort in asc or dsc order")):
    valid_fields=['height', 'weight', 'bmi']

    if sort_by not in valid_fields:
        raise HTTPException(status_code=400, detail="The enter filed is not a valid field")
    if order not in ['asc','desc']:
        raise HTTPException(status_code=400, detail="Invalid order , valid= asc or desc")

    data=load_data()
    sort_order=True if order=='desc' else False

    sorted_data=sorted(data.values(), key=lambda x:x.get(sort_by,0), reverse=sort_order)
    return sorted_data

@app.post('/create')
def create_patient(patient: Patient):

    data=load_data()

    if patient.id in data:
        raise HTTPException(status_code=400, detail="patient already exists")
    
    data[patient.id]= patient.model_dump(exclude=['id'])    
    save_data(data)
    return JSONResponse(status_code=201, content="Patient created Sucessfully")