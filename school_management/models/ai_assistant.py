from odoo import models, fields
from odoo.exceptions import AccessError


class SchoolAIAssistant(models.Model):
    _name = "school.ai.assistant"
    _description = "EduCore AI Administrator Assistant"

    question = fields.Text(
        string="Ask a Question",
        required=True
    )

    answer = fields.Text(
        string="Assistant Answer",
        readonly=True
    )

    def _get_school_data(self):
        """
        Retrieve school information through Odoo ORM.
        No sudo() is used, so the current user's
        access rights and record rules are respected.
        """

        Student = self.env["school.student"]
        Teacher = self.env["school.teacher"]
        Classroom = self.env["school.classroom"]

        # Retrieve counts
        total_students = Student.search_count([])
        total_teachers = Teacher.search_count([])
        total_classrooms = Classroom.search_count([])

        # Fee statistics
        paid_students = Student.search_count([
            ("fee_status", "=", "paid")
        ])

        unpaid_students = Student.search_count([
            ("fee_status", "=", "unpaid")
        ])

        partial_students = Student.search_count([
            ("fee_status", "=", "partial")
        ])

        # Attendance statistics
        absent_students = Student.search_count([
            ("attendance_status", "=", "absent")
        ])

        present_students = Student.search_count([
            ("attendance_status", "=", "present")
        ])

        late_students = Student.search_count([
            ("attendance_status", "=", "late")
        ])

        # Retrieve a small, bounded student sample
        students = Student.search_read(
            domain=[],
            fields=[
                "name",
                "roll_number",
                "classroom_id",
                "fee_status",
                "attendance_status",
            ],
            limit=5,
            order="name asc"
        )

        return {
            "total_students": total_students,
            "total_teachers": total_teachers,
            "total_classrooms": total_classrooms,
            "paid_students": paid_students,
            "unpaid_students": unpaid_students,
            "partial_students": partial_students,
            "absent_students": absent_students,
            "present_students": present_students,
            "late_students": late_students,
            "sample_students": students,
        }

    def action_ask_ai(self):
        self.ensure_one()

        try:
            if not self.question or not self.question.strip():
                self.answer = "Please enter a question."
                return {
                    "type": "ir.actions.client",
                    "tag": "reload",
                }

            # Build LangGraph agent using current Odoo environment
            from .ai_agent import build_agent

            agent = build_agent(self.env)

            # Send the administrator's question to LangGraph
            result = agent.invoke({
                "messages": [
                    {
                        "role": "user",
                        "content": self.question,
                    }
                ]
            })

            # Get the final AI response
            response = result["messages"][-1].content

            if isinstance(response, list):
                response = "\n".join(
                    item.get("text", "")
                    if isinstance(item, dict)
                    else str(item)
                        for item in response
                )

            self.answer = str(response)

        except AccessError:
            self.answer = (
                "You do not have permission to access "
                "the requested school information."
            )

        except Exception:
            import logging
            logging.getLogger(__name__).exception(
                "EduCore AI Assistant failed"
            )
            self.answer = (
                "Sorry, the AI Assistant encountered an error. "
                "Please check the Odoo server logs."
            )

        return {
            "type": "ir.actions.client",
            "tag": "reload",
        }