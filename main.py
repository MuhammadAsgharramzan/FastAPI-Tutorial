from fastapi import FastAPI, HTTPException
from sqlmodel import SQLModel, Field, create_engine, Session, select
from pydantic import BaseModel
from typing import List
import os
from dotenv import  load_dotenv


load_dotenv()

app = FastAPI()

# Database setup - load connection string from environment variable
DATABASE_URL = os.getenv("DATABASE_URL")
if not DATABASE_URL:
    # Default to SQLite database if no environment variable is set
    DATABASE_URL = "sqlite:///./students.db"

engine = create_engine(DATABASE_URL, echo=True)

# Student model using SQLModel for database compatibility
class Student(SQLModel, table=True):  # Changed to table=True for database usage
    id: int = Field(default=None, primary_key=True)
    name: str
    age: int
    email: str

# Model for creating a student (without ID, since ID will be generated)
class CreateStudentRequest(BaseModel):
    name: str
    age: int
    email: str

# Create the database tables on startup and add initial data
@app.on_event("startup")
def on_startup():
    SQLModel.metadata.create_all(engine)

    # Add initial demo students if the database is empty
    with Session(engine) as session:
        student_count = session.exec(select(Student)).all()
        if len(student_count) == 0:
            demo_students = [
                Student(id=1, name="Ahmed Khan", age=20, email="ahmed.khan@example.com"),
                Student(id=2, name="Fatima Ali", age=19, email="fatima.ali@example.com"),
                Student(id=3, name="Omar Sheikh", age=21, email="omar.sheikh@example.com")
            ]

            for student in demo_students:
                session.add(student)
            session.commit()

@app.get("/")
def hello():
    return {"message": "hello world !"}

@app.get("/students", response_model=List[Student])
def get_all_students():
    """Endpoint to get all students"""
    with Session(engine) as session:
        students = session.exec(select(Student)).all()
        return students

@app.get("/students/{student_id}", response_model=Student)
def get_student_by_id(student_id: int):
    """Endpoint to get a single student by their ID"""
    with Session(engine) as session:
        student = session.exec(select(Student).where(Student.id == student_id)).first()
        if not student:
            raise HTTPException(status_code=404, detail=f"Student with ID {student_id} not found")
        return student

@app.post("/students", response_model=Student)
def create_student(request: CreateStudentRequest):
    """Endpoint to create a new student"""
    with Session(engine) as session:
        new_student = Student(
            name=request.name,
            age=request.age,
            email=request.email
        )
        session.add(new_student)
        session.commit()
        session.refresh(new_student)
        return new_student