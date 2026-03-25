# -*- coding: utf-8 -*-
from odoo import api, fields, models, _


class HseqDrill(models.Model):
    _name = 'hseq.drill'
    _description = 'Emergency Drill'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'date desc, id desc'

    name = fields.Char(string='Drill Reference', required=True, copy=False,
                       readonly=True, default=lambda self: _('New'))
    state = fields.Selection([
        ('planned', 'Planned'),
        ('in_progress', 'In Progress'),
        ('completed', 'Completed'),
        ('cancelled', 'Cancelled'),
    ], string='Status', default='planned', tracking=True, copy=False)

    drill_type = fields.Selection([
        ('fire', 'Fire Evacuation'),
        ('spill', 'Chemical / Oil Spill'),
        ('medical', 'Medical Emergency'),
        ('flood', 'Flood / Storm'),
        ('bomb', 'Bomb Threat'),
        ('lockdown', 'Lockdown'),
        ('other', 'Other'),
    ], string='Drill Type', required=True)

    title = fields.Char(string='Drill Title', required=True)
    date = fields.Datetime(string='Drill Date & Time', required=True)
    date_deadline = fields.Date(string='Report Due Date')
    location = fields.Char(string='Location / Site')
    duration_minutes = fields.Integer(string='Duration (minutes)')

    coordinator_id = fields.Many2one('hr.employee', string='Drill Coordinator', tracking=True)
    responsible_id = fields.Many2one('hr.employee', string='Responsible', tracking=True)
    approved_id = fields.Many2one('hr.employee', string='Reviewed By', tracking=True)
    company_id = fields.Many2one('res.company', default=lambda self: self.env.company)

    objectives = fields.Text(string='Drill Objectives')
    observations = fields.Text(string='Observations / Findings')
    lessons_learned = fields.Text(string='Lessons Learned')
    overall_rating = fields.Selection([
        ('excellent', 'Excellent'),
        ('satisfactory', 'Satisfactory'),
        ('needs_improvement', 'Needs Improvement'),
        ('unsatisfactory', 'Unsatisfactory'),
    ], string='Overall Rating')

    participant_ids = fields.One2many('hseq.drill.line', 'drill_id', string='Participants')
    notes = fields.Html(string='Notes')

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get('name', _('New')) == _('New'):
                vals['name'] = self.env['ir.sequence'].next_by_code('hseq.drill') or _('New')
        return super().create(vals_list)

    def action_in_progress(self):
        self.write({'state': 'in_progress'})

    def action_complete(self):
        self.write({'state': 'completed'})

    def action_cancel(self):
        self.write({'state': 'cancelled'})

    def action_reset(self):
        self.write({'state': 'planned'})


class HseqDrillLine(models.Model):
    _name = 'hseq.drill.line'
    _description = 'Drill Participant'

    drill_id = fields.Many2one('hseq.drill', string='Drill', required=True, ondelete='cascade')
    sequence = fields.Integer(default=10)
    employee_id = fields.Many2one('hr.employee', string='Employee', required=True)
    department_id = fields.Many2one('hr.department', string='Department',
                                    related='employee_id.department_id', store=True)
    role = fields.Char(string='Role in Drill')
    participated = fields.Boolean(string='Participated', default=True)
    remarks = fields.Char(string='Remarks')
