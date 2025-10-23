import reflex as rx
from app.auth import AuthState


def login_form() -> rx.Component:
    return rx.el.form(
        rx.el.div(
            rx.el.label("Username", class_name="text-sm font-medium text-gray-700"),
            rx.el.input(
                name="username",
                placeholder="Enter your username",
                class_name="mt-1 block w-full px-3 py-2 bg-white border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-indigo-500 focus:border-indigo-500 sm:text-sm",
            ),
            class_name="mb-4",
        ),
        rx.el.div(
            rx.el.label("Password", class_name="text-sm font-medium text-gray-700"),
            rx.el.input(
                name="password",
                type="password",
                placeholder="Enter your password",
                class_name="mt-1 block w-full px-3 py-2 bg-white border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-indigo-500 focus:border-indigo-500 sm:text-sm",
            ),
            class_name="mb-6",
        ),
        rx.el.button(
            "Log In",
            type="submit",
            class_name="w-full flex justify-center py-2 px-4 border border-transparent rounded-md shadow-sm text-sm font-medium text-white bg-indigo-600 hover:bg-indigo-700 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-indigo-500",
        ),
        on_submit=AuthState.process_login,
        class_name="w-full max-w-md",
    )


def login_page() -> rx.Component:
    return rx.el.div(
        rx.el.div(
            rx.el.h2(
                "Login to your account",
                class_name="text-center text-3xl font-extrabold text-gray-900",
            ),
            class_name="mb-8",
        ),
        login_form(),
        rx.el.p(
            "Don't have an account? ",
            rx.el.a(
                "Register here",
                href="/register",
                class_name="font-medium text-indigo-600 hover:text-indigo-500",
            ),
            class_name="mt-6 text-center text-sm text-gray-600",
        ),
        class_name="min-h-screen bg-gray-50 flex flex-col justify-center items-center py-12 sm:px-6 lg:px-8",
    )


def register_form() -> rx.Component:
    return rx.el.form(
        rx.el.div(
            rx.el.label("Username", class_name="text-sm font-medium text-gray-700"),
            rx.el.input(
                name="username",
                placeholder="Enter a username",
                class_name="mt-1 block w-full px-3 py-2 bg-white border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-indigo-500 focus:border-indigo-500 sm:text-sm",
            ),
            class_name="mb-4",
        ),
        rx.el.div(
            rx.el.label("Email", class_name="text-sm font-medium text-gray-700"),
            rx.el.input(
                name="email",
                type="email",
                placeholder="Enter your email",
                class_name="mt-1 block w-full px-3 py-2 bg-white border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-indigo-500 focus:border-indigo-500 sm:text-sm",
            ),
            class_name="mb-4",
        ),
        rx.el.div(
            rx.el.label("Password", class_name="text-sm font-medium text-gray-700"),
            rx.el.input(
                name="password",
                type="password",
                placeholder="Enter a password",
                class_name="mt-1 block w-full px-3 py-2 bg-white border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-indigo-500 focus:border-indigo-500 sm:text-sm",
            ),
            class_name="mb-6",
        ),
        rx.el.button(
            "Register",
            type="submit",
            class_name="w-full flex justify-center py-2 px-4 border border-transparent rounded-md shadow-sm text-sm font-medium text-white bg-indigo-600 hover:bg-indigo-700 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-indigo-500",
        ),
        on_submit=AuthState.process_registration,
        class_name="w-full max-w-md",
    )


def register_page() -> rx.Component:
    return rx.el.div(
        rx.el.div(
            rx.el.h2(
                "Create an account",
                class_name="text-center text-3xl font-extrabold text-gray-900",
            ),
            class_name="mb-8",
        ),
        register_form(),
        rx.el.p(
            "Already have an account? ",
            rx.el.a(
                "Log in",
                href="/login",
                class_name="font-medium text-indigo-600 hover:text-indigo-500",
            ),
            class_name="mt-6 text-center text-sm text-gray-600",
        ),
        class_name="min-h-screen bg-gray-50 flex flex-col justify-center items-center py-12 sm:px-6 lg:px-8",
    )


def index() -> rx.Component:
    return rx.el.main(
        rx.el.div(
            rx.cond(
                AuthState.is_authenticated,
                rx.el.div(
                    rx.el.h1(
                        f"Welcome, {AuthState.user.username}!",
                        class_name="text-3xl font-bold",
                    ),
                    rx.el.p(f"Your role is: {AuthState.user.role}"),
                    rx.el.button(
                        "Logout",
                        on_click=AuthState.logout,
                        class_name="mt-4 bg-red-500 text-white rounded-md py-2 px-4",
                    ),
                    class_name="text-center",
                ),
                rx.el.div(
                    rx.el.h1(
                        "Welcome to the Doctor Appointment System",
                        class_name="text-4xl font-extrabold text-gray-900",
                    ),
                    rx.el.p(
                        "Please login or register to continue.",
                        class_name="mt-4 text-lg text-gray-600",
                    ),
                    rx.el.div(
                        rx.el.a(
                            "Login",
                            href="/login",
                            class_name="mr-4 inline-flex items-center px-4 py-2 border border-transparent text-sm font-medium rounded-md shadow-sm text-white bg-indigo-600 hover:bg-indigo-700",
                        ),
                        rx.el.a(
                            "Register",
                            href="/register",
                            class_name="inline-flex items-center px-4 py-2 border border-gray-300 text-sm font-medium rounded-md shadow-sm text-gray-700 bg-white hover:bg-gray-50",
                        ),
                        class_name="mt-8",
                    ),
                    class_name="text-center",
                ),
            ),
            class_name="flex flex-col items-center justify-center text-center min-h-screen",
        ),
        class_name="font-['Inter'] bg-white",
        on_mount=AuthState.check_auth,
    )


from app.api import api_router
from app.states.admin_state import AdminDashboardState
from app.components.admin import admin_dashboard_page, departments_page, doctors_page

app = rx.App(
    theme=rx.theme(appearance="light"),
    head_components=[
        rx.el.link(rel="preconnect", href="https://fonts.googleapis.com"),
        rx.el.link(rel="preconnect", href="https://fonts.gstatic.com", cross_origin=""),
        rx.el.link(
            href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&display=swap",
            rel="stylesheet",
        ),
    ],
)
app.add_page(index, on_load=AuthState.check_auth)
app.add_page(login_page, route="/login")
app.add_page(register_page, route="/register")
app.add_page(
    admin_dashboard_page, route="/admin/dashboard", on_load=AdminDashboardState.on_load
)
app.add_page(
    departments_page, route="/admin/departments", on_load=AdminDashboardState.on_load
)
app.add_page(doctors_page, route="/admin/doctors", on_load=AdminDashboardState.on_load)
app.api = api_router