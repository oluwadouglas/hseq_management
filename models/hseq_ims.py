# -*- coding: utf-8 -*-
from odoo import api, fields, models, _


class HseqIms(models.Model):
    _name = 'hseq.ims'
    _description = 'IMS Self-Assessment'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'date desc, id desc'

    name = fields.Char(string='IMS Reference', required=True, copy=False,
                       readonly=True, default=lambda self: _('New'))
    state = fields.Selection([
        ('draft', 'Draft'),
        ('in_progress', 'In Progress'),
        ('completed', 'Completed'),
        ('approved', 'Approved'),
    ], string='Status', default='draft', tracking=True, copy=False)

    title = fields.Char(string='Assessment Title', required=True)
    period = fields.Selection([
        ('q1', 'Q1'), ('q2', 'Q2'), ('q3', 'Q3'), ('q4', 'Q4'),
        ('h1', 'H1'), ('h2', 'H2'), ('annual', 'Annual'),
    ], string='Period', required=True)
    year = fields.Integer(string='Year', default=lambda self: fields.Date.today().year)
    date = fields.Date(string='Assessment Date', default=fields.Date.today, required=True)
    date_deadline = fields.Date(string='Submission Deadline')

    assessor_id = fields.Many2one('hr.employee', string='Lead Assessor', tracking=True)
    responsible_id = fields.Many2one('hr.employee', string='Responsible', tracking=True)
    approved_id = fields.Many2one('hr.employee', string='Approved By', tracking=True)
    company_id = fields.Many2one('res.company', default=lambda self: self.env.company)

    standard = fields.Selection([
        ('iso9001', 'ISO 9001:2015'),
        ('iso14001', 'ISO 14001:2015'),
        ('iso45001', 'ISO 45001:2018'),
        ('integrated', 'Integrated IMS'),
        ('other', 'Other'),
    ], string='Standard', default='integrated')

    line_ids = fields.One2many('hseq.ims.line', 'ims_id', string='Assessment Items')
    compliance_score = fields.Float(string='Compliance Score (%)',
                                    compute='_compute_score', store=True)
    notes = fields.Html(string='Notes')

    @api.depends('line_ids.score', 'line_ids.max_score')
    def _compute_score(self):
        for rec in self:
            lines = rec.line_ids
            total_max = sum(lines.mapped('max_score'))
            total_score = sum(lines.mapped('score'))
            rec.compliance_score = (total_score / total_max * 100) if total_max else 0.0

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get('name', _('New')) == _('New'):
                vals['name'] = self.env['ir.sequence'].next_by_code('hseq.ims') or _('New')
        return super().create(vals_list)

    def action_start(self):
        self.write({'state': 'in_progress'})

    def action_complete(self):
        self.write({'state': 'completed'})

    def action_approve(self):
        self.write({'state': 'approved', 'approved_id': self.env.user.employee_id.id})

    def action_reset_draft(self):
        self.write({'state': 'draft'})


class HseqImsLine(models.Model):
    _name = 'hseq.ims.line'
    _description = 'IMS Assessment Item'

    ims_id = fields.Many2one('hseq.ims', string='Assessment', required=True, ondelete='cascade')
    sequence = fields.Integer(default=10)
    clause = fields.Char(string='Clause / Section')
    requirement = fields.Char(string='Requirement', required=True)
    finding = fields.Text(string='Evidence / Finding')
    result = fields.Selection([
        ('conforming', 'Conforming'),
        ('partial', 'Partially Conforming'),
        ('non_conforming', 'Non-Conforming'),
        ('na', 'N/A'),
    ], string='Result', default='conforming')
    score = fields.Float(string='Score', default=0.0)
    max_score = fields.Float(string='Max Score', default=10.0)
    action_required = fields.Text(string='Action Required')
