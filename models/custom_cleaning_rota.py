# -*- coding: utf-8 -*-
from odoo import api, fields, models, _


class CustomCleaningRota(models.Model):
    _name = 'custom.cleaning.rota'
    _description = 'Cleaning Rota and Inspection'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'period_start desc, id desc'

    name = fields.Char('Rota Name', required=True)
    period_start = fields.Date('Period Start', required=True)
    period_end = fields.Date('Period End', required=True)
    responsible_role = fields.Char('Responsible Role', default='Administration Officers')
    week_line_ids = fields.One2many('custom.cleaning.week', 'rota_id', 'Weekly Schedule')
    company_id = fields.Many2one('res.company', default=lambda self: self.env.company)
    state = fields.Selection([
        ('draft', 'Draft'),
        ('active', 'Active'),
        ('completed', 'Completed'),
    ], default='draft', string='Status', tracking=True)

    def action_activate(self):
        self.write({'state': 'active'})

    def action_complete(self):
        self.write({'state': 'completed'})

    def action_reset_draft(self):
        self.write({'state': 'draft'})

    def action_print_report(self):
        return self.env.ref('hseq_management.action_report_cleaning_rota').report_action(self)


class CustomCleaningWeek(models.Model):
    _name = 'custom.cleaning.week'
    _description = 'Cleaning Rota Week Line'
    _order = 'id'

    rota_id = fields.Many2one('custom.cleaning.rota', required=True, ondelete='cascade')
    month = fields.Selection([
        ('jan', 'January'), ('feb', 'February'), ('mar', 'March'), ('apr', 'April'),
        ('may', 'May'), ('jun', 'June'), ('jul', 'July'), ('aug', 'August'),
        ('sep', 'September'), ('oct', 'October'), ('nov', 'November'), ('dec', 'December'),
    ], string='Month')
    week_number = fields.Selection([
        ('week1', 'Week 1'), ('week2', 'Week 2'), ('week3', 'Week 3'), ('week4', 'Week 4'),
    ], string='Week')
    mon_done = fields.Boolean('Mon')
    tue_done = fields.Boolean('Tue')
    wed_done = fields.Boolean('Wed')
    thu_done = fields.Boolean('Thu')
    fri_done = fields.Boolean('Fri')
    sat_done = fields.Boolean('Sat')
    janitor_signed = fields.Char('Janitor Signed')
    supervisor_signed = fields.Char('Supervisor Signed')
