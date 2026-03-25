# -*- coding: utf-8 -*-
from odoo import api, fields, models, _


class HseqNc(models.Model):
    _name = 'hseq.nc'
    _description = 'Non-Conformance / Corrective Action Report (CAR)'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'date desc, id desc'

    name = fields.Char(string='NC Reference', required=True, copy=False,
                       readonly=True, default=lambda self: _('New'))
    state = fields.Selection([
        ('draft', 'Draft'),
        ('open', 'Open'),
        ('in_progress', 'In Progress'),
        ('verification', 'Verification'),
        ('closed', 'Closed'),
        ('cancelled', 'Cancelled'),
    ], string='Status', default='draft', tracking=True, copy=False)

    nc_type = fields.Selection([
        ('nonconformance', 'Non-Conformance'),
        ('observation', 'Observation'),
        ('opportunity', 'Opportunity for Improvement'),
        ('near_miss', 'Near Miss'),
        ('incident', 'Incident'),
    ], string='Type', required=True)

    title = fields.Char(string='Title / Subject', required=True)
    description = fields.Text(string='Description of Non-Conformance')
    immediate_action = fields.Text(string='Immediate Corrective Action')
    root_cause = fields.Text(string='Root Cause Analysis')
    date = fields.Date(string='Date Raised', default=fields.Date.today, required=True)
    date_deadline = fields.Date(string='Target Close Date', tracking=True)
    date_closed = fields.Date(string='Actual Close Date')

    source = fields.Selection([
        ('internal_audit', 'Internal Audit'),
        ('external_audit', 'External Audit'),
        ('inspection', 'Inspection'),
        ('incident', 'Incident'),
        ('customer', 'Customer Complaint'),
        ('self_identified', 'Self-Identified'),
        ('other', 'Other'),
    ], string='Source')

    raised_by_id = fields.Many2one('hr.employee', string='Raised By', tracking=True)
    responsible_id = fields.Many2one('hr.employee', string='Responsible Person', tracking=True)
    approved_id = fields.Many2one('hr.employee', string='Verified By', tracking=True)
    department_id = fields.Many2one('hr.department', string='Department')
    company_id = fields.Many2one('res.company', default=lambda self: self.env.company)

    action_ids = fields.One2many('hseq.nc.action', 'nc_id', string='Corrective Actions')
    notes = fields.Html(string='Notes')
    is_overdue = fields.Boolean(string='Overdue', compute='_compute_overdue', store=True)

    @api.depends('date_deadline', 'state')
    def _compute_overdue(self):
        today = fields.Date.today()
        for rec in self:
            rec.is_overdue = (
                rec.date_deadline and rec.date_deadline < today
                and rec.state not in ('closed', 'cancelled')
            )

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get('name', _('New')) == _('New'):
                vals['name'] = self.env['ir.sequence'].next_by_code('hseq.nc') or _('New')
        return super().create(vals_list)

    def action_open(self):
        self.write({'state': 'open'})

    def action_in_progress(self):
        self.write({'state': 'in_progress'})

    def action_verify(self):
        self.write({'state': 'verification'})

    def action_close(self):
        self.write({'state': 'closed', 'date_closed': fields.Date.today(),
                    'approved_id': self.env.user.employee_id.id})

    def action_cancel(self):
        self.write({'state': 'cancelled'})

    def action_reset_draft(self):
        self.write({'state': 'draft'})


class HseqNcAction(models.Model):
    _name = 'hseq.nc.action'
    _description = 'NC Corrective Action'

    nc_id = fields.Many2one('hseq.nc', string='NC Report', required=True, ondelete='cascade')
    sequence = fields.Integer(default=10)
    action = fields.Text(string='Corrective / Preventive Action', required=True)
    action_type = fields.Selection([
        ('corrective', 'Corrective'),
        ('preventive', 'Preventive'),
        ('improvement', 'Improvement'),
    ], string='Action Type', default='corrective')
    responsible_id = fields.Many2one('hr.employee', string='Responsible')
    date_deadline = fields.Date(string='Due Date')
    date_completed = fields.Date(string='Completed Date')
    status = fields.Selection([
        ('pending', 'Pending'), ('in_progress', 'In Progress'),
        ('done', 'Done'), ('overdue', 'Overdue'),
    ], string='Status', default='pending')
    evidence = fields.Text(string='Evidence / Notes')
