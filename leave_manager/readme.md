#                                   Leave Management Module for Odoo
This custom module is made using python in Docker, PostgreSQL and odoo18.
A custom Odoo module that allows employees to submit leave requests and managers to approve or reject them through a role-based workflow.

##                                              Installation
1. Copy the `leave_manager` folder into your Odoo `custom-addons` directory.
2. Update the apps list: **Settings → Apps → Update Apps List** (enable developer mode if needed).
3. Search for **Leave Management** and click **Install**.
4. Dependencies (`hr`, `mail`) will be installed automatically.

##                                                  Usage

###                     For Employees
1. Go to **Leave Management → My Requests**.
2. Click **New** to create a leave request.
3. Fill in the leave type, dates, and reason.
4. Click **Submit** — the request is assigned to your manager (or admin by default).

###                     For Managers
1. Go to **Leave Management → Dashboard** to see pending approvals.
2. Open a request and click **Approve** or **Reject**.
3. Employees are notified via chatter and activities.

##                          Security Model

| Layer             | Mechanism                                     | Purpose                                           |
|-------            |-----------                                    |---------                                          |
| **Groups**        | `group_leave_employee`, `group_leave_manager` | Define roles                                      |
| **Access Rights** | `ir.model.access.csv`                         | Control CRUD per group                            |
| **Record Rules**  | `ir.rule` domains                             | Employees see only their own; managers see all    |
| **Python Checks** | `is_approver` + `ValidationError`             | Prevent unauthorized state changes via API        |

##                          Module Structure

```
leave_management/
├── __init__.py
├── __manifest__.py
├── README.md
├── models/
│   ├── __init__.py
│   └── leave_request.py
├── security/
│   ├── ir.model.access.csv
│   └── security.xml
├── data/
│   └── leave_sequence.xml
├── views/
│   ├── leave_request_view.xml
│   └── menu.xml
└── demo/
    └── demo_leaves.xml
```

##                                  Workflow

```
[DRAFT] --Submit--> [SUBMITTED] --Approve--> [APPROVED]
   ^                     |
   |                     +--Reject--> [REJECTED]
   +------Reset to Draft-------------+
```

##                                 Extra Features

- Date validation (end ≥ start)
- Kanban view
- Dashboard for pending approvals
- Working-days calculation (uses employee's resource calendar)
- Demo data