from odoo import models, fields


class SchoolStudent(models.Model):
    _name = "school.student"
    _description = "School Student"
    _rec_name = "name"
    _order = "name"

    name = fields.Char(
        string="Student Name",
        required=True
    )

    roll_number = fields.Char(
        string="Roll Number",
        required=True,
        copy=False
    )

    classroom_id = fields.Many2one(
        "school.classroom",
        string="Classroom",
        ondelete="restrict"
    )

    date_of_birth = fields.Date(
        string="Date of Birth"
    )

    gender = fields.Selection(
        [
            ("male", "Male"),
            ("female", "Female"),
            ("other", "Other"),
        ],
        string="Gender"
    )

    email = fields.Char(string="Email")
    phone = fields.Char(string="Phone")

    attendance_status = fields.Selection(
        [
            ("present", "Present"),
            ("absent", "Absent"),
            ("late", "Late"),
        ],
        string="Today's Attendance",
        default="present"
    )

    fee_status = fields.Selection(
        [
            ("paid", "Paid"),
            ("unpaid", "Unpaid"),
            ("partial", "Partially Paid"),
        ],
        string="Fee Status",
        default="unpaid"
    )

    active = fields.Boolean(default=True)

    _sql_constraints = [
        (
            "roll_number_unique",
            "UNIQUE(roll_number)",
            "Student roll number must be unique."
        ),
    ]