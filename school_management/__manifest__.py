{
    'name': 'School Management',
    'version': '19.0.1.0.0',
    'summary': 'School Management System',
    'description': 'School Management Module for Odoo 19',
    'category': 'Education',
    'author': 'UmAir',
    'license': 'LGPL-3',

    'depends': ['base'],

    'data': ["security/groups.xml",
        "security/ir.model.access.csv",
        "views/student_view.xml",
        "views/teacher_view.xml",
        "views/classroom_view.xml",
        "views/ai_assistant_views.xml",],

    'application': True,
    'installable': True,
    'auto_install': False,
}
