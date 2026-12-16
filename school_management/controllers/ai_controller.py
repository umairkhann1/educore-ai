import logging
_logger = logging.getLogger(__name__)
from odoo import http
from odoo.http import request


class EduCoreAIController(http.Controller):

    @http.route(
        "/educore/api/student-count",
        type="http",
        auth="user",
        methods=["GET"],
    )
    def get_student_count(self, **kwargs):

        Student = request.env["school.student"]

        total_students = Student.search_count([])

        return request.make_json_response({
            "success": True,
            "total_students": total_students,
        })

    @http.route(
        "/educore/api/teachers",
        type="http",
        auth="user",
        methods=["GET"],
    )
    def get_teachers(self, **kwargs):

        subject = request.httprequest.args.get("subject", "")

        Teacher = request.env["school.teacher"]

        domain = [("active", "=", True)]

        if subject:
            domain.append(("subject", "ilike", subject))

        teachers = Teacher.search_read(
            domain,
            fields=["name", "employee_id", "subject"],
            limit=50,
        )

        return request.make_json_response({
            "success": True,
            "total_teachers": len(teachers),
            "teachers": teachers,
        })

    @http.route(
        "/educore/api/students",
        type="http",
        auth="user",
        methods=["GET"],
    )
    def get_students(self, **kwargs):

        search_term = request.httprequest.args.get("search", "").strip()

        domain = [("active", "=", True)]

        if search_term:
            domain = [
                "&",
                ("active", "=", True),
                "|",
                ("name", "ilike", search_term),
                ("roll_number", "ilike", search_term),
            ]

        students = request.env["school.student"].search_read(
            domain,
            fields=[
                "name",
                "roll_number",
                "classroom_id",
                "fee_status",
                "attendance_status",
            ],
            limit=50,
        )

        return request.make_json_response({
            "success": True,
            "total_students": len(students),
            "students": students,
        })

    @http.route(
        "/educore/api/classrooms",
        type="http",
        auth="user",
        methods=["GET"],
    )
    def get_classrooms(self, **kwargs):

        search_term = request.httprequest.args.get("search", "").strip()

        domain = []

        if search_term:
            grade_number = search_term.lower().replace("grade", "").strip()

            if grade_number.isdigit():
                domain = [
                    ("grade", "=", grade_number)
                ]
            else:
                domain = [
                    "|",
                    ("name", "ilike", search_term),
                    ("code", "ilike", search_term),
                ]

        classrooms = request.env["school.classroom"].search_read(
            domain,
            fields=[
                "name",
                "code",
                "grade",
                "capacity",
                "teacher_id",
                "student_count",
            ],
            limit=50,
        )

        return request.make_json_response({
            "success": True,
            "total_classrooms": len(classrooms),
            "classrooms": classrooms,
        })

    @http.route(
        "/educore/api/analytics",
        type="http",
        auth="user",
        methods=["GET"],
    )
    def get_school_analytics(self, **kwargs):

        Student = request.env["school.student"]

        # Only count active students
        active_domain = [("active", "=", True)]

        total_students = Student.search_count(active_domain)

        # Fee statistics
        paid = Student.search_count(
            active_domain + [("fee_status", "=", "paid")]
        )

        unpaid = Student.search_count(
            active_domain + [("fee_status", "=", "unpaid")]
        )

        partial = Student.search_count(
            active_domain + [("fee_status", "=", "partial")]
        )

        # Attendance statistics
        present = Student.search_count(
            active_domain + [("attendance_status", "=", "present")]
        )

        absent = Student.search_count(
            active_domain + [("attendance_status", "=", "absent")]
        )

        late = Student.search_count(
            active_domain + [("attendance_status", "=", "late")]
        )

        return request.make_json_response({
            "success": True,
            "total_students": total_students,

            "fees": {
                "paid": paid,
                "unpaid": unpaid,
                "partial": partial,
            },

            "attendance": {
                "present": present,
                "absent": absent,
                "late": late,
            },
        })