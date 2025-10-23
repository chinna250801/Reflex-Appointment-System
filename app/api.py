import reflex as rx
from fastapi import Depends, HTTPException, status, Body, APIRouter, Cookie
from sqlmodel import select
import datetime
from app.models import (
    Department,
    Doctor,
    Patient,
    Availability,
    Appointment,
    User,
    Role,
    AppointmentStatus,
)
from app.auth import AuthState, verify_token, hash_password


async def get_current_user(token: str = Cookie(None)) -> User:
    if not token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Not authenticated",
            headers={"WWW-Authenticate": "Bearer"},
        )
    payload = verify_token(token)
    if not payload:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )
    username: str | None = payload.get("sub")
    if username is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )
    async with rx.asession() as session:
        result = await session.exec(select(User).where(User.username == username))
        user = result.one_or_none()
        if user is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="User not found",
                headers={"WWW-Authenticate": "Bearer"},
            )
        return user


def require_role(role: Role):
    async def role_checker(current_user: User = Depends(get_current_user)) -> User:
        if current_user.role != role:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN, detail="Operation not permitted"
            )
        return current_user

    return role_checker


api_router = APIRouter()


@api_router.get("/api/departments")
async def get_departments() -> list[Department]:
    with rx.session() as session:
        departments = session.exec(select(Department)).all()
        return departments


@api_router.post("/api/departments", status_code=status.HTTP_201_CREATED)
async def create_department(
    department: Department = Body(...), admin: User = Depends(require_role(Role.ADMIN))
) -> Department:
    with rx.session() as session:
        session.add(department)
        session.commit()
        session.refresh(department)
        return department


@api_router.put("/api/departments/{department_id}")
async def update_department(
    department_id: int,
    department_update: Department = Body(...),
    admin: User = Depends(require_role(Role.ADMIN)),
) -> Department:
    with rx.session() as session:
        department = session.get(Department, department_id)
        if not department:
            raise HTTPException(status_code=404, detail="Department not found")
        department_data = department_update.model_dump(exclude_unset=True)
        for key, value in department_data.items():
            setattr(department, key, value)
        session.add(department)
        session.commit()
        session.refresh(department)
        return department


@api_router.delete(
    "/api/departments/{department_id}", status_code=status.HTTP_204_NO_CONTENT
)
async def delete_department(
    department_id: int, admin: User = Depends(require_role(Role.ADMIN))
):
    with rx.session() as session:
        department = session.get(Department, department_id)
        if not department:
            raise HTTPException(status_code=404, detail="Department not found")
        session.delete(department)
        session.commit()
    return


@api_router.get("/api/doctors")
async def get_doctors(department_id: int | None = None) -> list[Doctor]:
    with rx.session() as session:
        query = select(Doctor)
        if department_id:
            query = query.where(Doctor.department_id == department_id)
        doctors = session.exec(query).all()
        return doctors


@api_router.post("/api/doctors", status_code=status.HTTP_201_CREATED)
async def create_doctor(
    doctor_data: dict = Body(...), admin: User = Depends(require_role(Role.ADMIN))
) -> Doctor:
    with rx.session() as session:
        user_data = doctor_data.pop("user")
        existing_user = session.exec(
            select(User).where(User.username == user_data["username"])
        ).first()
        if existing_user:
            raise HTTPException(status_code=400, detail="Username already exists")
        hashed_password = hash_password(user_data["password"])
        new_user = User(
            username=user_data["username"], password=hashed_password, role=Role.DOCTOR
        )
        session.add(new_user)
        session.commit()
        session.refresh(new_user)
        new_doctor = Doctor(**doctor_data, user_id=new_user.id)
        session.add(new_doctor)
        session.commit()
        session.refresh(new_doctor)
        return new_doctor


@api_router.get("/api/patients/me")
async def get_current_patient_info(
    current_user: User = Depends(require_role(Role.PATIENT)),
) -> Patient:
    with rx.session() as session:
        patient = session.exec(
            select(Patient).where(Patient.user_id == current_user.id)
        ).first()
        if not patient:
            raise HTTPException(
                status_code=404,
                detail="Patient profile not found for the current user.",
            )
        return patient


@api_router.get("/api/availability")
async def get_availability(doctor_id: int, date: datetime.date) -> list:
    with rx.session() as session:
        doctor = session.get(Doctor, doctor_id)
        if not doctor:
            raise HTTPException(status_code=404, detail="Doctor not found")
        weekday = date.weekday()
        availabilities = session.exec(
            select(Availability).where(
                Availability.doctor_id == doctor_id, Availability.weekday == weekday
            )
        ).all()
        booked_appointments = session.exec(
            select(Appointment).where(
                Appointment.doctor_id == doctor_id, Appointment.date == date
            )
        ).all()
        booked_slots = {appt.start_time for appt in booked_appointments}
        available_slots = []
        for availability in availabilities:
            current_time = datetime.datetime.combine(date, availability.start_time)
            end_time = datetime.datetime.combine(date, availability.end_time)
            while current_time < end_time:
                if current_time.time() not in booked_slots:
                    available_slots.append(current_time.time())
                current_time += datetime.timedelta(minutes=availability.slot_duration)
        return sorted(available_slots)


@api_router.post("/api/appointments", status_code=status.HTTP_201_CREATED)
async def book_appointment(
    appointment_data: dict = Body(...), current_user: User = Depends(get_current_user)
) -> Appointment:
    with rx.session() as session:
        if current_user.role != Role.PATIENT:
            raise HTTPException(
                status_code=403, detail="Only patients can book appointments."
            )
        patient = session.exec(
            select(Patient).where(Patient.user_id == current_user.id)
        ).first()
        if not patient:
            raise HTTPException(status_code=404, detail="Patient profile not found")
        doctor_id = appointment_data["doctor_id"]
        date = datetime.datetime.strptime(appointment_data["date"], "%Y-%m-%d").date()
        start_time = datetime.datetime.strptime(
            appointment_data["start_time"], "%H:%M:%S"
        ).time()
        existing_appointment = session.exec(
            select(Appointment).where(
                Appointment.doctor_id == doctor_id,
                Appointment.date == date,
                Appointment.start_time == start_time,
                Appointment.status == AppointmentStatus.BOOKED,
            )
        ).first()
        if existing_appointment:
            raise HTTPException(
                status_code=409, detail="This time slot is already booked."
            )
        doctor = session.get(Doctor, doctor_id)
        if not doctor:
            raise HTTPException(status_code=404, detail="Doctor not found")
        slot_duration = 30
        end_time = (
            datetime.datetime.combine(date, start_time)
            + datetime.timedelta(minutes=slot_duration)
        ).time()
        new_appointment = Appointment(
            doctor_id=doctor_id,
            patient_id=patient.id,
            date=date,
            start_time=start_time,
            end_time=end_time,
            status=AppointmentStatus.BOOKED,
        )
        session.add(new_appointment)
        session.commit()
        session.refresh(new_appointment)
        return new_appointment


@api_router.get("/api/appointments")
async def list_appointments(
    current_user: User = Depends(get_current_user),
) -> list[Appointment]:
    with rx.session() as session:
        query = select(Appointment)
        if current_user.role == Role.DOCTOR:
            doctor = session.exec(
                select(Doctor).where(Doctor.user_id == current_user.id)
            ).first()
            if not doctor:
                return []
            query = query.where(Appointment.doctor_id == doctor.id)
        elif current_user.role == Role.PATIENT:
            patient = session.exec(
                select(Patient).where(Patient.user_id == current_user.id)
            ).first()
            if not patient:
                return []
            query = query.where(Appointment.patient_id == patient.id)
        elif current_user.role != Role.ADMIN:
            return []
        appointments = session.exec(query).all()
        return appointments