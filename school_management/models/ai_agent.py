import os

from dotenv import load_dotenv

load_dotenv(
    "/home/umair/odoo-19.0/educore_ai_agent/.env",
)
from langchain_core.tools import tool
from langchain_google_genai import ChatGoogleGenerativeAI
from langgraph.prebuilt import create_react_agent


# Load Gemini API key from the existing agent project


SYSTEM_PROMPT = """
You are EduCore AI Administrator Assistant.

You answer questions using actual EduCore Odoo database records.

IMPORTANT RULES:

1. Always use the available tools for school database questions.
2. Never invent student, teacher, or classroom information.
3. Use the student_count_tool for student counts.
4. Use search_students_tool for individual student searches,
   names, roll numbers, and fee-status searches.
5. Use search_teachers_tool for teacher searches.
6. Use search_classrooms_tool for classroom searches.
7. Use school_analytics_tool for fee and attendance statistics.
8. Only report information returned by the tools.
9. If no matching records exist, say so clearly.
10. Keep answers simple and organized.
12. When an administrator asks for names of students
    with a particular fee status, use search_students_tool
    with the fee_status argument. Do not rely only on
    school_analytics_tool for names.
"""


def build_agent(env):

    # Tool 1: Student count
    @tool
    def student_count_tool() -> str:
        """Get the total number of registered students."""

        Student = env["school.student"]
        count = Student.search_count([])

        return f"Total registered students: {count}"

    # Tool 2: Search students
    @tool
    def search_students_tool(
        search_term: str = "",
        fee_status: str = "",
    ) -> str:
        """
        Search students by name, roll number, or fee status.

        Args:
            search_term: Student name or roll number.
            fee_status: Optional fee status: paid, unpaid, or partial.
        """

        Student = env["school.student"]

        domain = []

        if search_term:
            domain += [
                "|",
                ("name", "ilike", search_term),
                ("roll_number", "ilike", search_term),
            ]

        if fee_status:
            domain.append(("fee_status", "=", fee_status.lower()))

        students = Student.search_read(
            domain,
            fields=[
                "name",
                "roll_number",
                "classroom_id",
                "fee_status",
                "attendance_status",
            ],
            limit=20,
            order="name asc",
        )

        if not students:
            return "No matching students found."

        return "\n".join(
            f"Name: {s['name']}, "
            f"Roll Number: {s['roll_number']}, "
            f"Classroom: {s['classroom_id'][1] if s['classroom_id'] else 'Not assigned'}, "
            f"Fee Status: {s['fee_status']}, "
            f"Attendance: {s['attendance_status']}"
                for s in students
        )

    # Tool 3: Search teachers
    @tool
    def search_teachers_tool(subject: str) -> str:
        """Find teachers by their teaching subject."""

        Teacher = env["school.teacher"]

        teachers = Teacher.search_read(
            [("subject", "ilike", subject)],
            fields=["name", "employee_id", "subject"],
            limit=10,
        )

        if not teachers:
            return f"No teachers found for subject: {subject}"

        return "\n".join(
            f"Name: {t['name']}, "
            f"Employee ID: {t['employee_id']}, "
            f"Subject: {t['subject']}"
            for t in teachers
        )

    # Tool 4: Search classrooms
    @tool
    def search_classrooms_tool(search_term: str) -> str:
        """Find classrooms by name, code, or grade."""

        Classroom = env["school.classroom"]

        classrooms = Classroom.search_read(
            [
                "|", "|",
                ("name", "ilike", search_term),
                ("code", "ilike", search_term),
                ("grade", "ilike", search_term),
            ],
            fields=[
                "name",
                "code",
                "grade",
                "capacity",
                "teacher_id",
                "student_count",
            ],
            limit=10,
        )

        if not classrooms:
            return f"No classrooms found matching: {search_term}"

        return "\n".join(
            f"Classroom: {c['name']}, "
            f"Code: {c['code']}, "
            f"Grade: {c['grade']}, "
            f"Teacher: {c['teacher_id'][1] if c['teacher_id'] else 'Not assigned'}, "
            f"Students: {c['student_count']}, "
            f"Capacity: {c['capacity']}"
            for c in classrooms
        )

    # Tool 5: School analytics
    @tool
    def school_analytics_tool() -> str:
        """Get fee payment and attendance statistics."""

        Student = env["school.student"]

        total = Student.search_count([])

        fees = {
            status: Student.search_count([
                ("fee_status", "=", status)
            ])
            for status in ["paid", "unpaid", "partial"]
        }

        attendance = {
            status: Student.search_count([
                ("attendance_status", "=", status)
            ])
            for status in ["present", "absent", "late"]
        }

        return (
            f"Total students: {total}\n"
            f"Fees paid: {fees['paid']}\n"
            f"Fees unpaid: {fees['unpaid']}\n"
            f"Fees partially paid: {fees['partial']}\n"
            f"Present: {attendance['present']}\n"
            f"Absent: {attendance['absent']}\n"
            f"Late: {attendance['late']}"
        )

    tools = [
        student_count_tool,
        search_students_tool,
        search_teachers_tool,
        search_classrooms_tool,
        school_analytics_tool,
    ]

    api_key = os.getenv("GOOGLE_API_KEY")

    if not api_key:
        raise ValueError("GOOGLE_API_KEY is not configured.")

    model = ChatGoogleGenerativeAI(
        model="gemini-3.5-flash-lite",
        google_api_key=api_key,
        temperature=0,
    )

    return create_react_agent(
        model=model,
        tools=tools,
        prompt=SYSTEM_PROMPT,
    )