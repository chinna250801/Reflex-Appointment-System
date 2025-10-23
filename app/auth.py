import reflex as rx
from typing import Callable
import time
import jwt
from functools import wraps
import bcrypt
import logging
from app.models import Role, User, Patient, Doctor
from sqlmodel import select

SECRET_KEY = "YOUR_SUPER_SECRET_KEY"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30


def hash_password(password: str) -> str:
    return bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")


def verify_password(plain_password: str, hashed_password: str) -> bool:
    return bcrypt.checkpw(
        plain_password.encode("utf-8"), hashed_password.encode("utf-8")
    )


def create_access_token(data: dict) -> str:
    to_encode = data.copy()
    expire = time.time() + ACCESS_TOKEN_EXPIRE_MINUTES * 60
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt


def verify_token(token: str) -> dict[str, str | int] | None:
    try:
        if not token:
            return None
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        return payload
    except jwt.PyJWTError as e:
        logging.exception(f"Error decoding token: {e}")
        return None


class AuthState(rx.State):
    token: str = rx.Cookie("")
    user: User | None = None

    @rx.var
    def is_authenticated(self) -> bool:
        return self.token != "" and self.user is not None

    @rx.var
    def is_admin(self) -> bool:
        return self.is_authenticated and self.user.role == Role.ADMIN

    @rx.var
    def is_doctor(self) -> bool:
        return self.is_authenticated and self.user.role == Role.DOCTOR

    @rx.var
    def is_patient(self) -> bool:
        return self.is_authenticated and self.user.role == Role.PATIENT

    @rx.event
    async def process_login(self, form_data: dict):
        username = form_data.get("username")
        password = form_data.get("password")
        if not username or not password:
            return rx.toast.error("Username and password are required.")
        async with rx.asession() as session:
            result = await session.exec(select(User).where(User.username == username))
            user = result.one_or_none()
            if user and verify_password(password, user.password):
                self.user = user
                self.token = create_access_token(
                    data={"sub": user.username, "role": user.role.value}
                )
                return rx.redirect("/")
            else:
                return rx.toast.error("Invalid username or password")

    @rx.event
    async def process_registration(self, form_data: dict):
        username = form_data.get("username")
        password = form_data.get("password")
        email = form_data.get("email")
        role = form_data.get("role", Role.PATIENT.value)
        if not all([username, password, email]):
            return rx.toast.error("All fields are required.")
        async with rx.asession() as session:
            result = await session.exec(select(User).where(User.username == username))
            existing_user = result.one_or_none()
            if existing_user:
                return rx.toast.error("Username already exists.")
            hashed_pass = hash_password(password)
            user_role = Role(role)
            new_user = User(username=username, password=hashed_pass, role=user_role)
            session.add(new_user)
            await session.commit()
            await session.refresh(new_user)
            if user_role == Role.PATIENT:
                new_patient = Patient(name=username, email=email, user_id=new_user.id)
                session.add(new_patient)
                await session.commit()
            self.user = new_user
            self.token = create_access_token(
                data={"sub": new_user.username, "role": new_user.role.value}
            )
            return rx.redirect("/")

    @rx.event
    def logout(self):
        self.token = ""
        self.user = None
        return rx.redirect("/login")

    @rx.event
    async def check_auth(self):
        if not self.is_authenticated and self.token:
            payload = verify_token(self.token)
            if payload:
                username = payload.get("sub")
                async with rx.asession() as session:
                    result = await session.exec(
                        select(User).where(User.username == username)
                    )
                    user = result.one_or_none()
                    if user:
                        self.user = user
                        return
            self.token = ""
            self.user = None
        if not self.is_authenticated and self.router.page.path not in [
            "/login",
            "/register",
        ]:
            return rx.redirect("/login")