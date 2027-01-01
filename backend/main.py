from datetime import date, datetime

from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, field_validator
from sqlalchemy.orm import Session

from database import engine, SessionLocal
import models


# Create database tables
models.Base.metadata.create_all(bind=engine)

# Initialize FastAPI
app = FastAPI(title="MediBook API")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Database connection
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# Doctor schema
class DoctorCreate(BaseModel):
    name: str
    specialization: str


# Appointment schema with validation
class AppointmentCreate(BaseModel):
    patient_name: str
    doctor_id: int
    appointment_date: str
    appointment_time: str

    @field_validator("appointment_date")
    @classmethod
    def validate_date(cls, value):
        try:
            selected_date = date.fromisoformat(value)
        except ValueError:
            raise ValueError(
                "Invalid date format. Use YYYY-MM-DD"
            )

        if selected_date < date.today():
            raise ValueError(
                "Cannot book appointments in the past"
            )

        return value

    @field_validator("appointment_time")
    @classmethod
    def validate_time(cls, value):
        try:
            datetime.strptime(value, "%H:%M")
        except ValueError:
            raise ValueError(
                "Invalid time format. Use HH:MM"
            )

        return value


# Appointment status schema
class AppointmentStatusUpdate(BaseModel):
    status: str


# Home endpoint
@app.get("/")
def home():
    return {
        "message": "Welcome to MediBook API"
    }


# Add doctor
@app.post("/doctors")
def add_doctor(
    doctor: DoctorCreate,
    db: Session = Depends(get_db)
):
    new_doctor = models.Doctor(
        **doctor.model_dump()
    )

    db.add(new_doctor)
    db.commit()
    db.refresh(new_doctor)

    return new_doctor


# View all doctors
@app.get("/doctors")
def get_doctors(
    db: Session = Depends(get_db)
):
    return db.query(
        models.Doctor
    ).all()


# View one doctor
@app.get("/doctors/{doctor_id}")
def get_doctor(
    doctor_id: int,
    db: Session = Depends(get_db)
):
    doctor = db.get(
        models.Doctor,
        doctor_id
    )

    if not doctor:
        raise HTTPException(
            status_code=404,
            detail="Doctor not found"
        )

    return doctor


# Update doctor
@app.put("/doctors/{doctor_id}")
def update_doctor(
    doctor_id: int,
    doctor_data: DoctorCreate,
    db: Session = Depends(get_db)
):
    doctor = db.get(
        models.Doctor,
        doctor_id
    )

    if not doctor:
        raise HTTPException(
            status_code=404,
            detail="Doctor not found"
        )

    doctor.name = doctor_data.name
    doctor.specialization = doctor_data.specialization

    db.commit()
    db.refresh(doctor)

    return doctor


# Delete doctor safely
@app.delete("/doctors/{doctor_id}")
def delete_doctor(
    doctor_id: int,
    db: Session = Depends(get_db)
):
    doctor = db.get(
        models.Doctor,
        doctor_id
    )

    if not doctor:
        raise HTTPException(
            status_code=404,
            detail="Doctor not found"
        )

    existing_appointments = db.query(
        models.Appointment
    ).filter(
        models.Appointment.doctor_id == doctor_id
    ).first()

    if existing_appointments:
        raise HTTPException(
            status_code=400,
            detail="Cannot delete a doctor with existing appointments"
        )

    db.delete(doctor)
    db.commit()

    return {
        "message": "Doctor deleted successfully"
    }


# Book appointment
@app.post("/appointments")
def book_appointment(
    appointment: AppointmentCreate,
    db: Session = Depends(get_db)
):
    doctor = db.get(
        models.Doctor,
        appointment.doctor_id
    )

    if not doctor:
        raise HTTPException(
            status_code=404,
            detail="Doctor not found"
        )

    # Check for duplicate bookings
    existing = db.query(
        models.Appointment
    ).filter(
        models.Appointment.doctor_id == appointment.doctor_id,
        models.Appointment.appointment_date == appointment.appointment_date,
        models.Appointment.appointment_time == appointment.appointment_time,
        models.Appointment.status == "Booked"
    ).first()

    if existing:
        raise HTTPException(
            status_code=409,
            detail="This appointment slot is already booked"
        )

    new_appointment = models.Appointment(
        **appointment.model_dump()
    )

    db.add(new_appointment)
    db.commit()
    db.refresh(new_appointment)

    return new_appointment


# View all appointments
@app.get("/appointments")
def get_appointments(
    db: Session = Depends(get_db)
):
    return db.query(
        models.Appointment
    ).all()


# Cancel appointment
@app.delete("/appointments/{appointment_id}")
def cancel_appointment(
    appointment_id: int,
    db: Session = Depends(get_db)
):
    appointment = db.get(
        models.Appointment,
        appointment_id
    )

    if not appointment:
        raise HTTPException(
            status_code=404,
            detail="Appointment not found"
        )

    appointment.status = "Cancelled"
    db.commit()

    return {
        "message": "Appointment cancelled"
    }


# Update appointment status
@app.patch("/appointments/{appointment_id}/status")
def update_appointment_status(
    appointment_id: int,
    data: AppointmentStatusUpdate,
    db: Session = Depends(get_db)
):
    appointment = db.get(
        models.Appointment,
        appointment_id
    )

    if not appointment:
        raise HTTPException(
            status_code=404,
            detail="Appointment not found"
        )

    allowed_statuses = [
        "Booked",
        "Cancelled",
        "Completed"
    ]

    if data.status not in allowed_statuses:
        raise HTTPException(
            status_code=400,
            detail="Invalid appointment status"
        )

    appointment.status = data.status

    db.commit()
    db.refresh(appointment)

    return appointment


# View appointments for a specific doctor
@app.get("/doctors/{doctor_id}/appointments")
def get_doctor_appointments(
    doctor_id: int,
    db: Session = Depends(get_db)
):
    doctor = db.get(
        models.Doctor,
        doctor_id
    )

    if not doctor:
        raise HTTPException(
            status_code=404,
            detail="Doctor not found"
        )

    appointments = db.query(
        models.Appointment
    ).filter(
        models.Appointment.doctor_id == doctor_id
    ).all()

    return appointments


# Appointment statistics
@app.get("/statistics")
def get_statistics(
    db: Session = Depends(get_db)
):
    total_doctors = db.query(
        models.Doctor
    ).count()

    total_appointments = db.query(
        models.Appointment
    ).count()

    booked_appointments = db.query(
        models.Appointment
    ).filter(
        models.Appointment.status == "Booked"
    ).count()

    cancelled_appointments = db.query(
        models.Appointment
    ).filter(
        models.Appointment.status == "Cancelled"
    ).count()

    completed_appointments = db.query(
        models.Appointment
    ).filter(
        models.Appointment.status == "Completed"
    ).count()

    return {
        "total_doctors": total_doctors,
        "total_appointments": total_appointments,
        "booked_appointments": booked_appointments,
        "cancelled_appointments": cancelled_appointments,
        "completed_appointments": completed_appointments
    }