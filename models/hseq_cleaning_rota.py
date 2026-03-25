# -*- coding: utf-8 -*-
from odoo import api, fields, models, _


class HseqCleaningRota(models.Model):
    _name = 'hseq.cleaning.rota'
    _description = 'Cleaning Rota'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'date desc, id desc'

    name = fields.Char(string='Rota Reference', required=True, copy=False,
                       readonly=True, default=lambda self: _('New'))
    state = fields.Selection([
        ('draft', 'Draft'),
        ('active', 'Active'),
        ('completed', 'Completed'),
        ('cancelled', 'Cancelled'),
    ], string='Status', default='draft', tracking=True, copy=False)

    title = fields.Char(string='Rota Title', required=True)
    period_type = fields.Selection([
        ('daily', 'Daily'),
        ('weekly', 'Weekly'),
        ('monthly', 'Monthly'),
        ('quarterly', 'Quarterly'),
    ], string='Period', required=True, default='weekly')

    date = fields.Date(string='Start Date', default=fields.Date.today, required=True)
    date_end = fields.Date(string='End Date')
    site = fields.Char(string='Site / Area')

    supervisor_id = fields.Many2one('hr.employee', string='Supervisor', tracking=True)
    responsible_id = fields.Many2one('hr.employee', string='Responsible', tracking=True)
    company_id = fields.Many2one('res.company', default=lambda self: self.env.company)

    line_ids = fields.One2many('hseq.cleaning.rota.line', 'rota_id', string='Cleaning Tasks')
    notes = fields.Html(string='Notes')

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get('name', _('New')) == _('New'):
                vals['name'] = self.env['ir.sequence'].next_by_code('hseq.cleaning.rota') or _('New')
        return super().create(vals_list)

    def action_activate(self):
        self.write({'state': 'active'})

    def action_complete(self):
        self.write({'state': 'completed'})

    def action_cancel(self):
        self.write({'state': 'cancelled'})

    def action_reset_draft(self):
        self.write({'state': 'draft'})


class HseqCleaningRotaLine(models.Model):
    _name = 'hseq.cleaning.rota.line'
    _description = 'Cleaning Task'

    rota_id = fields.Many2one('hseq.cleaning.rota', string='Rota', required=True, ondelete='cascade')
    sequence = fields.Integer(default=10)
    area = fields.Char(string='Area / Location', required=True)
    task = fields.Char(string='Cleaning Task', required=True)
    frequency = fields.Selection([
        ('daily', 'Daily'), ('weekly', 'Weekly'), ('monthly', 'Monthly'),
    ], string='Frequency', default='daily')
    assigned_to_id = fields.Many2one('hr.employee', string='Assigned To')
    scheduled_date = fields.Date(string='Scheduled Date')
    done = fields.Boolean(string='Completed')
    completed_by_id = fields.Many2one('hr.employee', string='Completed By')
    completed_date = fields.Date(string='Completion Date')
    remarks = fields.Char(string='Remarks')
