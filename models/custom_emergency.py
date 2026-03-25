# -*- coding: utf-8 -*-
from odoo import api, fields, models, _


class CustomEmergencyPlan(models.Model):
    _name = 'custom.emergency.plan'
    _description = 'Emergency Evacuation Plan'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'effective_date desc, id desc'

    name = fields.Char('Plan Title', required=True)
    effective_date = fields.Date('Effective Date', required=True)
    reviewed_by = fields.Many2one('res.users', 'Reviewed By')
    assembly_point = fields.Char('Assembly Point')
    fire_call_point_loc = fields.Char('Fire Call Point Location')
    evacuation_steps = fields.Text('Evacuation Steps (a–j)')
    fire_warden_id = fields.Many2one('res.users', 'Fire Warden')
    deputy_warden_id = fields.Many2one('res.users', 'Deputy Fire Warden')
    hse_manager_id = fields.Many2one('res.users', 'HSE Manager')
    md_contact = fields.Char('MD Contact Number')
    ambulance_contact = fields.Char('Ambulance Contact')
    fire_service_contact = fields.Char('Fire Service Contact')
    is_current = fields.Boolean('Is Current Plan', default=True)
    company_id = fields.Many2one('res.company', default=lambda self: self.env.company)
    state = fields.Selection([
        ('draft', 'Draft'),
        ('active', 'Active'),
        ('archived', 'Archived'),
    ], default='draft', string='Status', tracking=True)

    def action_activate(self):
        self.env['custom.emergency.plan'].search([
            ('id', '!=', self.id), ('is_current', '=', True)
        ]).write({'is_current': False})
        self.write({'state': 'active', 'is_current': True})

    def action_archive_plan(self):
        self.write({'state': 'archived', 'is_current': False})

    def action_reset_draft(self):
        self.write({'state': 'draft'})

    def action_print_report(self):
        return self.env.ref('hseq_management.action_report_emergency_plan').report_action(self)


class CustomEmergencyContact(models.Model):
    _name = 'custom.emergency.contact'
    _description = 'Emergency Contact Numbers'
    _inherit = ['mail.thread']
    _order = 'contact_type, sequence, id'

    name = fields.Char('Contact Name / Service', required=True)
    contact_type = fields.Selection([
        ('external', 'External'),
        ('internal', 'Internal'),
    ], string='Type', required=True)
    role = fields.Char('Role / Designation')
    contact_number = fields.Char('Contact Number', required=True)
    is_active = fields.Boolean('Active', default=True)
    sequence = fields.Integer('Sequence', default=10)
    company_id = fields.Many2one('res.company', default=lambda self: self.env.company)

    def action_print_report(self):
        contacts = self.env['custom.emergency.contact'].search([])
        return self.env.ref('hseq_management.action_report_emergency_contact').report_action(contacts)
