{
    'name': 'Leave Management System ',
    'version': '1.0.0',
    'author': 'Md. Shoadul Islam Niloy',
    'category': 'Human Resources',
    'summary': 'Manage employee leave requests with role-based approval workflow',
    'depends': ['base', 'hr', 'mail'],
    'data': [
        'security/security.xml',
        'security/ir.model.access.csv',
        'data/leave_sequence.xml',
        'views/leave_request_view.xml',
        'views/menu.xml',
    ],
    'demo': [
        'demo/demo_leaves.xml',
    ],
    'installable': True,
    'application': True,
    'license': 'LGPL-3',
}