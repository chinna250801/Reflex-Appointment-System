import reflex as rx
from app.states.admin_state import AdminDashboardState
from app.models import Department, Doctor


def stat_card(title: str, value: rx.Var, icon: str) -> rx.Component:
    return rx.el.div(
        rx.el.div(
            rx.icon(icon, class_name="h-6 w-6 text-gray-500"),
            class_name="p-3 bg-gray-100 rounded-full",
        ),
        rx.el.div(
            rx.el.p(title, class_name="text-sm font-medium text-gray-500"),
            rx.el.p(value, class_name="text-2xl font-bold"),
            class_name="ml-4",
        ),
        class_name="flex items-center p-4 bg-white rounded-lg shadow",
    )


def admin_sidebar() -> rx.Component:
    return rx.el.div(
        rx.el.h2("Admin Panel", class_name="text-xl font-bold p-4 border-b"),
        rx.el.nav(
            rx.el.a(
                "Dashboard",
                href="/admin/dashboard",
                class_name="block p-4 hover:bg-gray-100",
            ),
            rx.el.a(
                "Departments",
                href="/admin/departments",
                class_name="block p-4 hover:bg-gray-100",
            ),
            rx.el.a(
                "Doctors",
                href="/admin/doctors",
                class_name="block p-4 hover:bg-gray-100",
            ),
        ),
        class_name="w-64 h-screen bg-gray-50 border-r",
    )


def admin_layout(main_content: rx.Component) -> rx.Component:
    return rx.el.div(
        admin_sidebar(),
        rx.el.main(main_content, class_name="flex-1 p-8"),
        class_name="flex",
    )


def admin_dashboard_page() -> rx.Component:
    return admin_layout(
        rx.el.div(
            rx.el.h1("Dashboard", class_name="text-3xl font-bold mb-8"),
            rx.el.div(
                stat_card(
                    "Total Departments",
                    AdminDashboardState.stats["total_departments"].to_string(),
                    "building",
                ),
                stat_card(
                    "Total Doctors",
                    AdminDashboardState.stats["total_doctors"].to_string(),
                    "users",
                ),
                stat_card(
                    "Total Appointments",
                    AdminDashboardState.stats["total_appointments"].to_string(),
                    "calendar",
                ),
                stat_card(
                    "Total Patients",
                    AdminDashboardState.stats["total_patients"].to_string(),
                    "user-plus",
                ),
                class_name="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6",
            ),
        )
    )


def department_form() -> rx.Component:
    return rx.radix.primitives.dialog.root(
        rx.radix.primitives.dialog.trigger(
            rx.el.button(
                "Add Department",
                on_click=lambda: AdminDashboardState.toggle_department_form(),
                class_name="px-4 py-2 bg-blue-500 text-white rounded",
            )
        ),
        rx.radix.primitives.dialog.content(
            rx.radix.primitives.dialog.title(
                rx.cond(
                    AdminDashboardState.is_editing, "Edit Department", "Add Department"
                )
            ),
            rx.el.form(
                rx.el.input(
                    name="name",
                    placeholder="Department Name",
                    default_value=AdminDashboardState.current_department.name,
                    class_name="w-full mb-4 p-2 border rounded",
                ),
                rx.el.input(
                    name="description",
                    placeholder="Description",
                    default_value=AdminDashboardState.current_department.description,
                    class_name="w-full mb-4 p-2 border rounded",
                ),
                rx.el.button(
                    "Save",
                    type="submit",
                    class_name="px-4 py-2 bg-blue-500 text-white rounded",
                ),
                on_submit=AdminDashboardState.handle_department_submit,
            ),
        ),
        open=AdminDashboardState.show_department_form,
        on_open_change=AdminDashboardState.set_show_department_form,
    )


def departments_page() -> rx.Component:
    return admin_layout(
        rx.el.div(
            rx.el.h1("Departments", class_name="text-3xl font-bold mb-8"),
            department_form(),
            rx.el.table(
                rx.el.thead(
                    rx.el.tr(
                        rx.el.th("Name", class_name="px-4 py-2"),
                        rx.el.th("Description", class_name="px-4 py-2"),
                        rx.el.th("Actions", class_name="px-4 py-2"),
                    )
                ),
                rx.el.tbody(
                    rx.foreach(
                        AdminDashboardState.departments,
                        lambda dept: rx.el.tr(
                            rx.el.td(dept.name, class_name="border px-4 py-2"),
                            rx.el.td(dept.description, class_name="border px-4 py-2"),
                            rx.el.td(
                                rx.el.button(
                                    "Edit",
                                    on_click=lambda: AdminDashboardState.toggle_department_form(
                                        dept
                                    ),
                                    class_name="mr-2 px-2 py-1 bg-yellow-500 text-white rounded",
                                ),
                                rx.el.button(
                                    "Delete",
                                    on_click=lambda: AdminDashboardState.delete_department(
                                        dept.id
                                    ),
                                    class_name="px-2 py-1 bg-red-500 text-white rounded",
                                ),
                                class_name="border px-4 py-2",
                            ),
                        ),
                    )
                ),
                class_name="w-full mt-4",
            ),
        )
    )


def doctor_form() -> rx.Component:
    return rx.radix.primitives.dialog.root(
        rx.radix.primitives.dialog.trigger(
            rx.el.button(
                "Add Doctor",
                on_click=lambda: AdminDashboardState.toggle_doctor_form(),
                class_name="px-4 py-2 bg-blue-500 text-white rounded",
            )
        ),
        rx.radix.primitives.dialog.content(
            rx.radix.primitives.dialog.title(
                rx.cond(AdminDashboardState.is_editing, "Edit Doctor", "Add Doctor")
            ),
            rx.el.form(
                rx.el.input(
                    name="name",
                    placeholder="Doctor Name",
                    default_value=AdminDashboardState.doctor_form_data.get("name", ""),
                    class_name="w-full mb-4 p-2 border rounded",
                ),
                rx.el.input(
                    name="specialization",
                    placeholder="Specialization",
                    default_value=AdminDashboardState.doctor_form_data.get(
                        "specialization", ""
                    ),
                    class_name="w-full mb-4 p-2 border rounded",
                ),
                rx.el.select(
                    rx.foreach(
                        AdminDashboardState.departments,
                        lambda d: rx.el.option(d.name, value=d.id.to_string()),
                    ),
                    name="department_id",
                    default_value=AdminDashboardState.doctor_form_data.get(
                        "department_id", ""
                    ).to_string(),
                    on_change=lambda val: AdminDashboardState.handle_doctor_form_change(
                        {"department_id": val}
                    ),
                    class_name="w-full mb-4 p-2 border rounded",
                ),
                rx.el.input(
                    name="username",
                    placeholder="Username for Login",
                    default_value=AdminDashboardState.doctor_form_data.get(
                        "username", ""
                    ),
                    class_name="w-full mb-4 p-2 border rounded",
                ),
                rx.el.input(
                    name="password",
                    type="password",
                    placeholder="Password for Login",
                    default_value=AdminDashboardState.doctor_form_data.get(
                        "password", ""
                    ),
                    class_name="w-full mb-4 p-2 border rounded",
                ),
                rx.el.button(
                    "Save",
                    type="submit",
                    class_name="px-4 py-2 bg-blue-500 text-white rounded",
                ),
                on_submit=AdminDashboardState.handle_doctor_submit,
            ),
        ),
        open=AdminDashboardState.show_doctor_form,
        on_open_change=AdminDashboardState.set_show_doctor_form,
    )


def doctors_page() -> rx.Component:
    return admin_layout(
        rx.el.div(
            rx.el.h1("Doctors", class_name="text-3xl font-bold mb-8"),
            rx.el.div(
                doctor_form(),
                rx.el.select(
                    rx.el.option("All Departments", value="all"),
                    rx.foreach(
                        AdminDashboardState.departments,
                        lambda d: rx.el.option(d.name, value=d.id.to_string()),
                    ),
                    on_change=AdminDashboardState.set_department_filter,
                    class_name="ml-4 p-2 border rounded",
                ),
                class_name="flex items-center mb-4",
            ),
            rx.el.table(
                rx.el.thead(
                    rx.el.tr(
                        rx.el.th("Name", class_name="px-4 py-2"),
                        rx.el.th("Specialization", class_name="px-4 py-2"),
                        rx.el.th("Department", class_name="px-4 py-2"),
                        rx.el.th("Actions", class_name="px-4 py-2"),
                    )
                ),
                rx.el.tbody(
                    rx.foreach(
                        AdminDashboardState.filtered_doctors,
                        lambda doc: rx.el.tr(
                            rx.el.td(doc.name, class_name="border px-4 py-2"),
                            rx.el.td(doc.specialization, class_name="border px-4 py-2"),
                            rx.el.td(
                                doc.department.name, class_name="border px-4 py-2"
                            ),
                            rx.el.td(
                                rx.el.button(
                                    "Edit",
                                    on_click=lambda: AdminDashboardState.toggle_doctor_form(
                                        doc
                                    ),
                                    class_name="mr-2 px-2 py-1 bg-yellow-500 text-white rounded",
                                ),
                                rx.el.button(
                                    "Delete",
                                    on_click=lambda: AdminDashboardState.delete_doctor(
                                        doc.id
                                    ),
                                    class_name="px-2 py-1 bg-red-500 text-white rounded",
                                ),
                                class_name="border px-4 py-2",
                            ),
                        ),
                    )
                ),
                class_name="w-full mt-4",
            ),
        )
    )