# -*- coding: utf-8 -*-
from odoo import api, fields, models, _


class CustomInternalAudit(models.Model):
    _name = 'custom.internal.audit'
    _description = 'Internal Audit Plan'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'opening_meeting desc, id desc'

    name = fields.Char('Reference', readonly=True, default='/', copy=False)
    organization = fields.Char('Organization', default='MUNIG Engineering Solutions Limited')
    scope = fields.Text('Scope', required=True)
    audit_criteria = fields.Text('Audit Criteria', required=True)
    lead_auditor_id = fields.Many2one('res.users', 'Lead Auditor', required=True)
    auditor_ids = fields.Many2many('res.users', 'custom_audit_auditor_rel', 'audit_id', 'user_id', 'Audit Team')
    address = fields.Char('Address')
    opening_meeting = fields.Datetime('Opening Meeting')
    closing_meeting = fields.Datetime('Closing Meeting')
    audit_day_ids = fields.One2many('custom.audit.day', 'audit_id', 'Audit Schedule')
    prepared_by = fields.Many2one('res.users', 'Prepared By', default=lambda self: self.env.user)
    designation = fields.Char('Designation')
    company_id = fields.Many2one('res.company', default=lambda self: self.env.company)
    state = fields.Selection([
        ('draft', 'Draft'),
        ('planned', 'Planned'),
        ('in_progress', 'In Progress'),
        ('completed', 'Completed'),
    ], default='draft', string='Status', tracking=True)

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get('name', '/') == '/':
                vals['name'] = self.env['ir.sequence'].next_by_code('custom.internal.audit') or '/'
        return super().create(vals_list)

    def action_plan(self):
        self.write({'state': 'planned'})

    def action_start(self):
        self.write({'state': 'in_progress'})

    def action_complete(self):
        self.write({'state': 'completed'})

    def action_reset_draft(self):
        self.write({'state': 'draft'})

    def action_print_report(self):
        return self.env.ref('hseq_management.action_report_internal_audit').report_action(self)


class CustomAuditDay(models.Model):
    _name = 'custom.audit.day'
    _description = 'Audit Day Schedule'
    _order = 'day_number, audit_date'

    audit_id = fields.Many2one('custom.internal.audit', required=True, ondelete='cascade')
    day_number = fields.Integer('Day')
    audit_date = fields.Date('Date')
    process = fields.Char('Process / Area')
    audit_time = fields.Char('Time')
    auditor_id = fields.Many2one('res.users', 'Auditor')
