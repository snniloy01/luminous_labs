from odoo import models, fields, api, _
from odoo.exceptions import ValidationError


class LeaveRequest(models.Model):
    _name = 'leave.request'
    _description = 'Leave Request'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'create_date desc'

    # FIELDS
    name = fields.Char(
        string='Reference',
        readonly=True,
        copy=False,
        default='New',
    )
    employee_id = fields.Many2one(
        'hr.employee',
        string='Employee',
        required=True,
        default=lambda self: self.env.user.employee_id,
        tracking=True,
    )
    leave_type = fields.Selection([
        ('annual', 'Annual'),
        ('sick', 'Sick Leave'),
        ('unpaid', 'Unpaid Leave'),
        ('maternity', 'Maternity/Paternity'),
    ], string='Leave Type', required=True, tracking=True)

    start_date = fields.Date(string='Start Date', required=True, tracking=True)
    end_date = fields.Date(string='End Date', required=True, tracking=True)
    reason = fields.Text(string='Reason for Leave')

    state = fields.Selection([
        ('draft', 'Draft'),
        ('submitted', 'Submitted'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected'),
    ], string='Status', default='draft', tracking=True, copy=False)

    approver_id = fields.Many2one(
        'res.users',
        string='Assigned Approver',
        tracking=True,
    )
    total_days = fields.Float(
        string='Total Days',
        compute='_compute_total_days',
        store=True,
    )
    is_approver = fields.Boolean(compute='_compute_is_approver')

    # COMPUTES
    @api.depends('start_date', 'end_date')
    def _compute_total_days(self):
        for record in self:
            if record.start_date and record.end_date:
                # Safe calculation for all Odoo versions (Simple date difference)
                delta = record.end_date - record.start_date
                record.total_days = delta.days + 1
            else:
                record.total_days = 0

    @api.depends('approver_id')
    def _compute_is_approver(self):
        for rec in self:
            rec.is_approver = (
                rec.approver_id == self.env.user
                # IMPORTANT: Using 'test_c_m' to match your folder name
                or self.env.user.has_group('test_c_m.group_leave_manager')
            )

    # CONSTRAINTS
    @api.constrains('start_date', 'end_date')
    def _check_dates(self):
        for record in self:
            if record.start_date and record.end_date and record.start_date > record.end_date:
                raise ValidationError(_('End date cannot be before the start date.'))

    # CREATE (auto sequence)
    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get('name', 'New') == 'New':
                vals['name'] = self.env['ir.sequence'].next_by_code('leave.request') or 'New'
        return super().create(vals_list)

    # WORKFLOW ACTIONS

    def action_submit(self):
        for record in self:
            if record.state != 'draft':
                raise ValidationError(_('Only draft requests can be submitted.'))

            if not record.approver_id:
                record.approver_id = (
                    record.employee_id.parent_id.user_id
                    or self.env.ref('base.user_admin')
                )

            record.state = 'submitted'
            record.message_post(body=_('Leave request has been submitted for approval.'))

            record.activity_schedule(
                'mail.mail_activity_data_todo',
                user_id=record.approver_id.id,
                summary=_('Review Leave Request'),
                note=_('Please review and approve/reject the leave request for %s.')
                     % record.employee_id.name,
            )

    def action_approve(self):
        for record in self:
            if record.state != 'submitted':
                raise ValidationError(_('Only submitted requests can be approved.'))
            if not record.is_approver:
                raise ValidationError(_('Only the assigned approver or a Manager can approve this request.'))

            record.state = 'approved'
            record.message_post(body=_('Leave request has been approved.'))
            record.activity_feedback(['mail.mail_activity_data_todo'])

    def action_reject(self):
        for record in self:
            if record.state != 'submitted':
                raise ValidationError(_('Only submitted requests can be rejected.'))
            if not record.is_approver:
                raise ValidationError(_('Only the assigned approver or a Manager can reject this request.'))

            record.state = 'rejected'
            record.message_post(body=_('Leave request has been rejected.'))
            record.activity_feedback(['mail.mail_activity_data_todo'])

    def action_reset(self):
        for record in self:
            if record.state not in ('submitted', 'rejected'):
                raise ValidationError(_('Only rejected or submitted requests can be reset to draft.'))

            record.state = 'draft'
            record.message_post(body=_('Leave request has been reset to draft.'))