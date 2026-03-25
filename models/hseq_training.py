# -*- coding: utf-8 -*-
from odoo import api, fields, models, _


class HseqTraining(models.Model):
    _name = 'hseq.training'
    _description = 'Training Attendance Record'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'date desc, id desc'

    name = fields.Char(string='Training Reference', required=True, copy=False,
                       readonly=True, default=lambda self: _('New'))
    state = fields.Selection([
        ('draft', 'Draft'),
        ('confirmed', 'Confirmed'),
        ('done', 'Completed'),
        ('cancelled', 'Cancelled'),
    ], string='Status', default='draft', tracking=True, copy=False)

    training_title = fields.Char(string='Training Title', required=True)
    training_type = fields.Selection([
        ('induction', 'Induction'),
        ('health_safety', 'Health & Safety'),
        ('fire_safety', 'Fire Safety'),
        ('first_aid', 'First Aid'),
        ('environmental', 'Environmental'),
        ('quality', 'Quality'),
        ('technical', 'Technical'),
        ('other', 'Other'),
    ], string='Training Type', required=True)

    trainer = fields.Char(string='Trainer / Provider')
    venue = fields.Char(string='Venue / Location')
    date = fields.Date(string='Training Date', default=fields.Date.today, required=True)
    date_deadline = fields.Date(string='Certificate Expiry Date')
    duration_hours = fields.Float(string='Duration (hours)')

    responsible_id = fields.Many2one('hr.employee', string='Organiser', tracking=True)
    company_id = fields.Many2one('res.company', default=lambda self: self.env.company)

    attendee_ids = fields.One2many('hseq.training.line', 'training_id', string='Attendees')
    notes = fields.Html(string='Notes / Objectives')

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get('name', _('New')) == _('New'):
                vals['name'] = self.env['ir.sequence'].next_by_code('hseq.training') or _('New')
        return super().create(vals_list)

    def action_confirm(self):
        self.write({'state': 'confirmed'})

    def action_done(self):
        self.write({'state': 'done'})

    def action_cancel(self):
        self.write({'state': 'cancelled'})

    def action_reset_draft(self):
        self.write({'state': 'draft'})


class HseqTrainingLine(models.Model):
    _name = 'hseq.training.line'
    _description = 'Training Attendee'

    training_id = fields.Many2one('hseq.training', string='Training', required=True, ondelete='cascade')
    sequence = fields.Integer(default=10)
    employee_id = fields.Many2one('hr.employee', string='Employee', required=True)
    job_position = fields.Char(string='Job Position', related='employee_id.job_title', store=True)
    department_id = fields.Many2one('hr.department', string='Department',
                                    related='employee_id.department_id', store=True)
    attended = fields.Boolean(string='Attended', default=True)
    result = fields.Selection([
        ('pass', 'Pass'), ('fail', 'Fail'), ('pending', 'Pending'),
    ], string='Result', default='pending')
    certificate_no = fields.Char(string='Certificate No.')
    notes = fields.Char(string='Notes')
