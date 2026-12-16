from odoo import models, fields


class SchoolTeacher(models.Model):
    _name = "school.teacher"
    _description = "School Teacher"
    _rec_name = "name"
    _order = "name"

    name = fields.Char(
        string="Teacher Name",
        required=True
    )

    employee_id = fields.Char(
        string="Employee ID",
        required=True,
        copy=False
    )

    email = fields.Char(string="Email")
    phone = fields.Char(string="Phone")

    subject = fields.Char(
        string="Teaching Subject"
    )

    classroom_ids = fields.One2many(
        "school.classroom",
        "teacher_id",
        string="Assigned Classrooms"
    )

    active = fields.Boolean(default=True)

    _sql_constraints = [
        (
            "employee_id_unique",
            "UNIQUE(employee_id)",
            "Employee ID must be unique."
        ),
    ]