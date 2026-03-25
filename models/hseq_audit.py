# -*- coding: utf-8 -*-
from odoo import api, fields, models, _


class HseqAudit(models.Model):
    _name = 'hseq.audit'
    _description = 'Internal Audit Plan'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'date desc, id desc'

    name = fields.Char(string='Audit Reference', required=True, copy=False,
                       readonly=True, default=lambda self: _('New'))
    state = fields.Selection([
        ('planned', 'Planned'),
        ('in_progress', 'In Progress'),
        ('completed', 'Completed'),
        ('closed', 'Closed'),
        ('cancelled', 'Cancelled'),
    ], string='Status', default='planned', tracking=True, copy=False)

    title = fields.Char(string='Audit Title', required=True)
    audit_type = fields.Selection([
        ('internal', 'Internal Audit'),
        ('supplier', 'Supplier Audit'),
        ('process', 'Process Audit'),
        ('system', 'System Audit'),
        ('compliance', 'Compliance Audit'),
    ], string='Audit Type', required=True, default='internal')

    standard = fields.Selection([
        ('iso9001', 'ISO 9001:2015'),
        ('iso14001', 'ISO 14001:2015'),
        ('iso45001', 'ISO 45001:2018'),
        ('integrated', 'Integrated IMS'),
        ('legal', 'Legal & Regulatory'),
        ('other', 'Other'),
    ], string='Standard / Scope')

    date = fields.Date(string='Audit Date', default=fields.Date.today, required=True)
    date_deadline = fields.Date(string='Report Due Date')
    date_end = fields.Date(string='Audit End Date')
    location = fields.Char(string='Audit Location')

    lead_auditor_id = fields.Many2one('hr.employee', string='Lead Auditor', tracking=True)
    responsible_id = fields.Many2one('hr.employee', string='Auditee / Responsible', tracking=True)
    approved_id = fields.Many2one('hr.employee', string='Reviewed By', tracking=True)
    company_id = fields.Many2one('res.company', default=lambda self: self.env.company)

    scope = fields.Text(string='Audit Scope')
    objectives = fields.Text(string='Audit Objectives')
    finding_ids = fields.One2many('hseq.audit.finding', 'audit_id', string='Audit Findings')
    notes = fields.Html(string='Notes')

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get('name', _('New')) == _('New'):
                vals['name'] = self.env['ir.sequence'].next_by_code('hseq.audit') or _('New')
        return super().create(vals_list)

    def action_start(self):
        self.write({'state': 'in_progress'})

    def action_complete(self):
        self.write({'state': 'completed'})

    def action_close(self):
        self.write({'state': 'closed', 'approved_id': self.env.user.employee_id.id})

    def action_cancel(self):
        self.write({'state': 'cancelled'})

    def action_reset(self):
        self.write({'state': 'planned'})


class HseqAuditFinding(models.Model):
    _name = 'hseq.audit.finding'
    _description = 'Audit Finding'

    audit_id = fields.Many2one('hseq.audit', string='Audit', required=True, ondelete='cascade')
    sequence = fields.Integer(default=10)
    clause = fields.Char(string='Clause / Reference')
    finding_type = fields.Selection([
        ('nonconformance', 'Non-Conformance'),
        ('observation', 'Observation'),
        ('opportunity', 'Opportunity for Improvement'),
        ('positive', 'Positive Finding'),
    ], string='Finding Type', required=True, default='observation')
    description = fields.Text(string='Finding Description', required=True)
    evidence = fields.Text(string='Evidence')
    corrective_action = fields.Text(string='Required Corrective Action')
    responsible_id = fields.Many2one('hr.employee', string='Responsible')
    date_deadline = fields.Date(string='Due Date')
    status = fields.Selection([
        ('open', 'Open'), ('in_progress', 'In Progress'), ('closed', 'Closed'),
    ], string='Status', default='open')
