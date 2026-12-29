
from sqlalchemy.orm import Session
from sqlalchemy import or_

from app import models, schemas


# Add Student
def create_student(db: Session, student: schemas.StudentCreate):
    db_student = models.Student(**student.model_dump())

    db.add(db_student)
    db.commit()
    db.refresh(db_student)

    return db_student


# Get All Students
def get_students(
    db: Session,
    skip: int = 0,
    limit: int = 100,
    search: str = None
):
    query = db.query(models.Student)

    if search:
        term = f"%{search.strip()}%"
        query = query.filter(
            or_(
                models.Student.name.ilike(term),
                models.Student.email.ilike(term),
                models.Student.course.ilike(term)
            )
        )

    return query.order_by(
        models.Student.id.desc()
    ).offset(skip).limit(limit).all()


# Get Student by ID
def get_student(db: Session, student_id: int):
    return (
        db.query(models.Student)
        .filter(models.Student.id == student_id)
        .first()
    )


# Update Student
def update_student(
    db: Session,
    student_id: int,
    student: schemas.StudentUpdate
):
    db_student = get_student(db, student_id)

    if db_student is None:
        return None

    update_data = student.model_dump(exclude_unset=True)

    for field, value in update_data.items():
        setattr(db_student, field, value)

    db.commit()
    db.refresh(db_student)

    return db_student


# Delete Student
def delete_student(db: Session, student_id: int):
    db_student = get_student(db, student_id)

    if db_student is None:
        return None

    db.delete(db_student)
    db.commit()

    return db_student


# Total Student Count
def get_student_count(db: Session):
    return db.query(models.Student).count()
