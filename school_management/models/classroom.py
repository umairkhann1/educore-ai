from odoo import models, fields


class SchoolClassroom(models.Model):
    _name = "school.classroom"
    _description = "School Classroom"
    _rec_name = "name"
    _order = "name"

    name = fields.Char(
        string="Class Name",
        required=True
    )

    code = fields.Char(
        string="Class Code",
        required=True
    )

    grade = fields.Selection(
        [
            ("1", "Grade 1"),
            ("2", "Grade 2"),
            ("3", "Grade 3"),
            ("4", "Grade 4"),
            ("5", "Grade 5"),
            ("6", "Grade 6"),
            ("7", "Grade 7"),
            ("8", "Grade 8"),
            ("9", "Grade 9"),
            ("10", "Grade 10"),
        ],
        string="Grade"
    )

    capacity = fields.Integer(
        string="Maximum Capacity",
        default=30
    )

    teacher_id = fields.Many2one(
        "school.teacher",
        string="Class Teacher",
        ondelete="restrict"
    )

    student_ids = fields.One2many(
        "school.student",
        "classroom_id",
        string="Students"
    )

    student_count = fields.Integer(
        string="Number of Students",
        compute="_compute_student_count"
    )

    _sql_constraints = [
        (
            "class_code_unique",
            "UNIQUE(code)",
            "Class code must be unique."
        ),
    ]

    def _compute_student_count(self):
        for classroom in self:
            classroom.student_count = len(classroom.student_ids)