import reflex as rx
import httpx
import logging
from typing import TypedDict, Optional
from app.auth import AuthState
from app.models import Department, Doctor, Role

API_URL = "http://127.0.0.1:8000/api"


class Stats(TypedDict):
    total_appointments: int
    total_doctors: int
    total_departments: int
    total_patients: int


class AdminDashboardState(AuthState):
    stats: Stats = {
        "total_appointments": 0,
        "total_doctors": 0,
        "total_departments": 0,
        "total_patients": 0,
    }
    departments: list[Department] = []
    doctors: list[Doctor] = []
    show_department_form: bool = False
    show_doctor_form: bool = False
    current_department: Department | None = None
    current_doctor: Doctor | None = None
    is_editing: bool = False
    doctor_form_data: dict = {}
    department_filter: str = "all"

    @rx.var
    def filtered_doctors(self) -> list[Doctor]:
        if self.department_filter == "all":
            return self.doctors
        return [
            d for d in self.doctors if str(d.department_id) == self.department_filter
        ]

    @rx.event
    async def on_load(self):
        if not self.is_authenticated:
            return rx.redirect("/login")
        if not self.is_admin:
            if self.is_doctor:
                return rx.redirect("/doctor/appointments")
            if self.is_patient:
                return rx.redirect("/book-appointment")
            return rx.redirect("/")
        return [
            AdminDashboardState.load_stats,
            AdminDashboardState.load_departments,
            AdminDashboardState.load_doctors,
        ]

    @rx.event
    async def load_stats(self):
        try:
            async with httpx.AsyncClient() as client:
                appointments_resp = await client.get(
                    f"{API_URL}/appointments", headers=self.auth_headers
                )
                doctors_resp = await client.get(
                    f"{API_URL}/doctors", headers=self.auth_headers
                )
                departments_resp = await client.get(
                    f"{API_URL}/departments", headers=self.auth_headers
                )
                appointments_resp.raise_for_status()
                doctors_resp.raise_for_status()
                departments_resp.raise_for_status()
                self.stats["total_appointments"] = len(appointments_resp.json())
                self.stats["total_doctors"] = len(doctors_resp.json())
                self.stats["total_departments"] = len(departments_resp.json())
                self.stats["total_patients"] = 0
        except httpx.HTTPError as e:
            logging.exception(f"Error loading stats: {e}")

    @rx.event
    async def load_departments(self):
        try:
            async with httpx.AsyncClient() as client:
                response = await client.get(
                    f"{API_URL}/departments", headers=self.auth_headers
                )
                response.raise_for_status()
                self.departments = [Department(**d) for d in response.json()]
        except httpx.HTTPError as e:
            logging.exception(f"Error loading departments: {e}")

    @rx.event
    async def load_doctors(self):
        try:
            async with httpx.AsyncClient() as client:
                response = await client.get(
                    f"{API_URL}/doctors", headers=self.auth_headers
                )
                response.raise_for_status()
                self.doctors = [Doctor(**d) for d in response.json()]
        except httpx.HTTPError as e:
            logging.exception(f"Error loading doctors: {e}")

    @rx.var
    def auth_headers(self) -> dict[str, str]:
        return {"Authorization": f"Bearer {self.token}"}

    @rx.event
    def set_department_filter(self, value: str):
        self.department_filter = value

    @rx.event
    def toggle_department_form(self, department: Department | None = None):
        self.is_editing = department is not None
        self.current_department = department if self.is_editing else Department()
        self.show_department_form = not self.show_department_form

    @rx.event
    async def handle_department_submit(self, form_data: dict):
        department_data = {
            "name": form_data.get("name"),
            "description": form_data.get("description"),
        }
        try:
            async with httpx.AsyncClient() as client:
                if (
                    self.is_editing
                    and self.current_department
                    and self.current_department.id
                ):
                    response = await client.put(
                        f"{API_URL}/departments/{self.current_department.id}",
                        json=department_data,
                        headers=self.auth_headers,
                    )
                    yield rx.toast.success("Department updated successfully!")
                else:
                    response = await client.post(
                        f"{API_URL}/departments",
                        json=department_data,
                        headers=self.auth_headers,
                    )
                    yield rx.toast.success("Department created successfully!")
                response.raise_for_status()
                self.show_department_form = False
                self.current_department = None
                self.is_editing = False
            yield AdminDashboardState.load_departments
        except httpx.HTTPError as e:
            logging.exception(f"Failed to save department: {e}")
            yield rx.toast.error(f"Failed to save department: {e}")

    @rx.event
    async def delete_department(self, department_id: int):
        try:
            async with httpx.AsyncClient() as client:
                response = await client.delete(
                    f"{API_URL}/departments/{department_id}", headers=self.auth_headers
                )
                response.raise_for_status()
            yield rx.toast.success("Department deleted successfully!")
            yield AdminDashboardState.load_departments
        except httpx.HTTPError as e:
            logging.exception(f"Failed to delete department: {e}")
            yield rx.toast.error(f"Failed to delete department: {e}")

    @rx.event
    def toggle_doctor_form(self, doctor: Doctor | None = None):
        self.is_editing = doctor is not None
        self.current_doctor = doctor if self.is_editing else None
        if self.is_editing and doctor:
            self.doctor_form_data = doctor.model_dump()
            self.doctor_form_data["department_id"] = str(doctor.department_id)
        else:
            self.doctor_form_data = {}
        self.show_doctor_form = not self.show_doctor_form

    @rx.event
    def handle_doctor_form_change(self, update: dict):
        self.doctor_form_data.update(update)

    @rx.event
    async def handle_doctor_submit(self, form_data: dict):
        self.doctor_form_data.update(form_data)
        try:
            async with httpx.AsyncClient() as client:
                user_data = {
                    "username": self.doctor_form_data.pop("username"),
                    "password": self.doctor_form_data.pop("password"),
                }
                doctor_data = self.doctor_form_data
                doctor_data["department_id"] = int(doctor_data["department_id"])
                if self.is_editing and self.current_doctor:
                    yield rx.toast.error("Update doctor not implemented yet.")
                    return
                else:
                    payload = {"user": user_data, **doctor_data}
                    response = await client.post(
                        f"{API_URL}/doctors", json=payload, headers=self.auth_headers
                    )
                    yield rx.toast.success("Doctor created successfully!")
                response.raise_for_status()
                self.show_doctor_form = False
                self.current_doctor = None
                self.is_editing = False
            yield AdminDashboardState.load_doctors
        except httpx.HTTPError as e:
            logging.exception(f"Failed to save doctor: {e}")
            yield rx.toast.error(f"Failed to save doctor: {e}")

    @rx.event
    async def delete_doctor(self, doctor_id: int):
        yield rx.toast.error("Delete doctor not implemented yet.")