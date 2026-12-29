
from contextlib import asynccontextmanager

from fastapi import FastAPI, Depends, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from .database import Base, engine, get_db
from . import schemas, crud, models


# Database startup
@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    yield


# FastAPI application
app = FastAPI(
    title="Student Management System API",
    description="REST API for managing student records",
    version="1.0.0",
    lifespan=lifespan
)


# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Home endpoint
@app.get("/")
def home():
    return {
        "message": "Student Management System API is running",
        "status": "success",
        "docs": "/docs"
    }


# Health endpoint
@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "database": "configured"
    }


# Create student
@app.post(
    "/students",
    response_model=schemas.StudentResponse,
    status_code=201
)
def create_student(
    student: schemas.StudentCreate,
    db: Session = Depends(get_db)
):
    try:
        return crud.create_student(db, student)

    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="A student with this email already exists"
        )


# Get all students with optional search
@app.get(
    "/students",
    response_model=list[schemas.StudentResponse]
)
def read_students(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=100, ge=1, le=500),
    search: str | None = Query(default=None, max_length=100),
    db: Session = Depends(get_db)
):
    return crud.get_students(
        db=db,
        skip=skip,
        limit=limit,
        search=search
    )


# Get student by ID
@app.get(
    "/students/{student_id}",
    response_model=schemas.StudentResponse
)
def read_student(
    student_id: int,
    db: Session = Depends(get_db)
):
    student = crud.get_student(db, student_id)

    if student is None:
        raise HTTPException(
            status_code=404,
            detail="Student not found"
        )

    return student


# Update student
@app.put(
    "/students/{student_id}",
    response_model=schemas.StudentResponse
)
def update_student(
    student_id: int,
    student: schemas.StudentUpdate,
    db: Session = Depends(get_db)
):
    try:
        updated_student = crud.update_student(
            db,
            student_id,
            student
        )

        if updated_student is None:
            raise HTTPException(
                status_code=404,
                detail="Student not found"
            )

        return updated_student

    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="A student with this email already exists"
        )


# Delete student
@app.delete("/students/{student_id}")
def delete_student(
    student_id: int,
    db: Session = Depends(get_db)
):
    deleted_student = crud.delete_student(db, student_id)

    if deleted_student is None:
        raise HTTPException(
            status_code=404,
            detail="Student not found"
        )

    return {
        "message": "Student deleted successfully",
        "student_id": student_id
    }


# Student statistics
@app.get("/stats")
def student_statistics(
    db: Session = Depends(get_db)
):
    return {
        "total_students": crud.get_student_count(db)
    }
