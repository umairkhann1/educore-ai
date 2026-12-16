from langchain_core.tools import tool
from tools.odoo_tools import (get_student_count, get_teachers, get_classrooms,
    get_school_analytics, get_students)



@tool
def student_count_tool() -> str:
    """Get the total number of students registered in EduCore."""

    count = get_student_count()

    return f"Total registered students: {count}"


@tool
def search_teachers_tool(subject: str) -> str:
    """Search EduCore teachers by their teaching subject.

    Args:
        subject: The subject taught by the teacher, such as Maths,
                 English, or Science.
    """

    teachers = get_teachers(subject)

    if not teachers:
        return f"No teachers found for subject: {subject}"

    results = []

    for teacher in teachers:
        results.append(
            f"Name: {teacher['name']}, "
            f"Employee ID: {teacher['employee_id']}, "
            f"Subject: {teacher['subject']}"
        )

    return "\n".join(results)


# Collect all available tools

@tool
def search_classrooms_tool(search_term: str = "") -> str:
    """Search EduCore classrooms by classroom name or code.

    Args:
        search_term: Classroom name or code.
    """

    classrooms = get_classrooms(search_term)

    if not classrooms:
        return f"No classrooms found for: {search_term}"

    results = []

    for classroom in classrooms:

        teacher = classroom.get("teacher_id")

        teacher_name = (
            teacher[1] if teacher else "Not assigned"
        )

        results.append(
            f"Classroom: {classroom['name']}, "
            f"Code: {classroom['code']}, "
            f"Grade: {classroom['grade']}, "
            f"Teacher: {teacher_name}, "
            f"Students: {classroom['student_count']}, "
            f"Capacity: {classroom['capacity']}"
        )

    return "\n".join(results)

@tool
def search_students_tool(search_term: str) -> str:
    """Search EduCore students by name or roll number."""

    students = get_students(search_term)

    if not students:
        return f"No students found for: {search_term}"

    results = []

    for student in students:

        classroom = student.get("classroom_id")

        classroom_name = (
            classroom[1] if classroom else "Not assigned"
        )

        results.append(
            f"Name: {student['name']}, "
            f"Roll Number: {student['roll_number']}, "
            f"Classroom: {classroom_name}, "
            f"Fee Status: {student['fee_status']}, "
            f"Attendance: {student['attendance_status']}"
        )

    return "\n".join(results)
@tool
def school_analytics_tool() -> str:
    """Get school-wide fee payment and attendance statistics."""

    data = get_school_analytics()

    fees = data["fees"]
    attendance = data["attendance"]

    return (
        f"Total students: {data['total_students']}\n"
        f"Fees paid: {fees['paid']}\n"
        f"Fees unpaid: {fees['unpaid']}\n"
        f"Fees partially paid: {fees['partial']}\n"
        f"Present: {attendance['present']}\n"
        f"Absent: {attendance['absent']}\n"
        f"Late: {attendance['late']}"
    )
odoo_tools = [
    student_count_tool,
    search_teachers_tool,
    search_classrooms_tool,
    search_students_tool,
    school_analytics_tool
]


if __name__ == "__main__":

    print("\n========== TEST 1: STUDENT COUNT ==========")
    print(student_count_tool.invoke({}))

    print("\n========== TEST 2: TEACHER SEARCH ==========")
    print(search_teachers_tool.invoke({"subject": "Maths"}))

    print("\n========== TEST 3: CLASSROOM SEARCH ==========")
    print(search_classrooms_tool.invoke({"search_term": ""}))

    print("\n========== TEST 4: STUDENT SEARCH ==========")
    print(search_students_tool.invoke({"search_term": ""}))

    print("\n========== TEST 5: SCHOOL ANALYTICS ==========")
    print(school_analytics_tool.invoke({}))

    print("\n========== ALL TESTS FINISHED ==========")