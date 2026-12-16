import os
import requests
from dotenv import load_dotenv

load_dotenv()

ODOO_URL = os.getenv("ODOO_URL")
ODOO_DB = os.getenv("ODOO_DB")
ODOO_USERNAME = os.getenv("ODOO_USERNAME")
ODOO_PASSWORD = os.getenv("ODOO_PASSWORD")



def get_odoo_session():
    """Authenticate with Odoo and diagnose login failures."""

    if not all([ODOO_URL, ODOO_DB, ODOO_USERNAME, ODOO_PASSWORD]):
        raise ValueError("Missing Odoo configuration in .env")

    session = requests.Session()

    response = session.post(
        f"{ODOO_URL}/web/session/authenticate",
        json={
            "jsonrpc": "2.0",
            "method": "call",
            "params": {
                "db": ODOO_DB,
                "login": ODOO_USERNAME,
                "password": ODOO_PASSWORD,
            },
        },
        timeout=15,
    )

    print("HTTP status:", response.status_code)

    response.raise_for_status()
    payload = response.json()

    if payload.get("error"):
        error = payload["error"]
        print("Odoo error:", error.get("message"))
        print("Error details:", error.get("data", {}).get("message"))
        raise PermissionError("Odoo rejected authentication")

    result = payload.get("result") or {}

    if not result.get("uid"):
        print("Authentication result:", result)
        raise PermissionError("Odoo did not return a valid user ID")

    print("Authenticated Odoo user ID:", result["uid"])

    return session


def get_student_count():
    """Retrieve the accessible student count from Odoo."""

    session = get_odoo_session()

    response = session.get(
        f"{ODOO_URL}/educore/api/student-count",
        timeout=15,
    )

    response.raise_for_status()

    data = response.json()

    if not data.get("success"):
        raise RuntimeError("Odoo did not return a successful response")

    return data["total_students"]

def get_teachers(subject=None):
    """Retrieve teacher records from Odoo."""

    session = get_odoo_session()

    response = session.get(
        f"{ODOO_URL}/educore/api/teachers",
        params={"subject": subject} if subject else {},
        timeout=15,
    )
    print("Teachers API HTTP status:", response.status_code)
    print("Teachers API response:", response.text)

    response.raise_for_status()

    data = response.json()

    if not data.get("success"):
        raise RuntimeError("Odoo teacher API failed")

    return data["teachers"]

def get_classrooms(search_term=None):
    """Retrieve classroom records from Odoo."""

    session = get_odoo_session()

    response = session.get(
        f"{ODOO_URL}/educore/api/classrooms",
        params={"search": search_term} if search_term else {},
        timeout=15,
    )

    response.raise_for_status()

    data = response.json()

    if not data.get("success"):
        raise RuntimeError("Odoo classroom API failed")

    return data["classrooms"]

def get_students(search_term=None):
    """Retrieve student records from Odoo."""

    session = get_odoo_session()

    response = session.get(
        f"{ODOO_URL}/educore/api/students",
        params={"search": search_term} if search_term else {},
        timeout=15,
    )

    response.raise_for_status()

    data = response.json()

    if not data.get("success"):
        raise RuntimeError("Odoo student API failed")

    return data["students"]

def get_school_analytics():
    """Retrieve school fee and attendance statistics from Odoo."""

    session = get_odoo_session()

    response = session.get(
        f"{ODOO_URL}/educore/api/analytics",
        timeout=15,
    )

    response.raise_for_status()

    data = response.json()

    if not data.get("success"):
        raise RuntimeError("Odoo analytics API failed")

    return data


if __name__ == "__main__":
    students = get_students()
    print("Authenticated students records:", len(students))
    for student in students[:3]:
        print(student["name"],
        student["roll_number"])

    count = get_student_count()

    teachers = get_teachers("Maths")

    print("========== EDUCORE ODOO CONNECTION ==========")
    print("Total students:", count)

    print("\nMathematics Teachers:")

    for teacher in teachers:
        print("Name:", teacher["name"])
        print("Employee ID:", teacher["employee_id"])
        print("Subject:", teacher["subject"])

    print("==============================================")



