# -*- coding: utf-8 -*-
from odoo import api, fields, models, _


class CustomImsAssessment(models.Model):
    _name = 'custom.ims.assessment'
    _description = 'IMS Self Assessment Checklist'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'assessment_date desc, id desc'

    name = fields.Char('Reference', readonly=True, default='/', copy=False)
    assessment_date = fields.Date('Assessment Date', required=True, default=fields.Date.today)
    assessed_by = fields.Many2one('res.users', 'Assessed By', required=True,
                                   default=lambda self: self.env.user)
    assessment_line_ids = fields.One2many('custom.ims.assessment.line', 'assessment_id', 'Assessment Items')
    total_yes = fields.Integer('Total Yes', compute='_compute_stats', store=True)
    total_no = fields.Integer('Total No', compute='_compute_stats', store=True)
    compliance_pct = fields.Float('Compliance %', compute='_compute_stats', store=True)
    notes = fields.Text('Notes / Observations')
    company_id = fields.Many2one('res.company', default=lambda self: self.env.company)
    state = fields.Selection([
        ('draft', 'Draft'),
        ('completed', 'Completed'),
    ], default='draft', string='Status', tracking=True)

    @api.depends('assessment_line_ids.score')
    def _compute_stats(self):
        for rec in self:
            yes = sum(1 for l in rec.assessment_line_ids if l.score == 'yes')
            no = sum(1 for l in rec.assessment_line_ids if l.score == 'no')
            total = yes + no
            rec.total_yes = yes
            rec.total_no = no
            rec.compliance_pct = (yes / total * 100) if total else 0.0

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get('name', '/') == '/':
                vals['name'] = self.env['ir.sequence'].next_by_code('custom.ims.assessment') or '/'
        return super().create(vals_list)

    def action_complete(self):
        self.write({'state': 'completed'})

    def action_reset_draft(self):
        self.write({'state': 'draft'})

    def action_print_report(self):
        return self.env.ref('hseq_management.action_report_ims_assessment').report_action(self)


class CustomImsAssessmentLine(models.Model):
    _name = 'custom.ims.assessment.line'
    _description = 'IMS Assessment Line'
    _order = 'clause_number'

    assessment_id = fields.Many2one('custom.ims.assessment', required=True, ondelete='cascade')
    clause_number = fields.Char('Clause No.')
    ims_requirement = fields.Text('IMS Requirement')
    score = fields.Selection([('yes', 'Yes'), ('no', 'No')], string='Score')
    objective_evidence = fields.Text('Objective Evidence')
