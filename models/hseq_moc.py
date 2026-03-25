# -*- coding: utf-8 -*-
from odoo import api, fields, models, _


class HseqMoc(models.Model):
    _name = 'hseq.moc'
    _description = 'Management of Change'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'date desc, id desc'

    name = fields.Char(string='MOC Reference', required=True, copy=False,
                       readonly=True, default=lambda self: _('New'))
    state = fields.Selection([
        ('draft', 'Draft'),
        ('in_review', 'In Review'),
        ('approved', 'Approved'),
        ('implemented', 'Implemented'),
        ('closed', 'Closed'),
        ('rejected', 'Rejected'),
    ], string='Status', default='draft', tracking=True, copy=False)

    change_type = fields.Selection([
        ('process', 'Process Change'),
        ('equipment', 'Equipment Change'),
        ('material', 'Material Change'),
        ('procedure', 'Procedure Change'),
        ('organizational', 'Organizational Change'),
        ('other', 'Other'),
    ], string='Change Type', required=True)

    title = fields.Char(string='Change Title', required=True)
    description = fields.Text(string='Description of Change')
    reason = fields.Text(string='Reason for Change')
    date = fields.Date(string='Request Date', default=fields.Date.today, required=True)
    date_planned = fields.Date(string='Planned Implementation Date')
    date_actual = fields.Date(string='Actual Implementation Date')
    date_deadline = fields.Date(string='Review Deadline')

    requestor_id = fields.Many2one('hr.employee', string='Requested By', tracking=True)
    responsible_id = fields.Many2one('hr.employee', string='Responsible', tracking=True)
    approved_id = fields.Many2one('hr.employee', string='Approved By', tracking=True)
    company_id = fields.Many2one('res.company', default=lambda self: self.env.company)

    risk_assessment = fields.Text(string='Risk Assessment')
    impact_assessment = fields.Text(string='Impact Assessment')
    line_ids = fields.One2many('hseq.moc.line', 'moc_id', string='Action Items')
    notes = fields.Html(string='Notes')

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get('name', _('New')) == _('New'):
                vals['name'] = self.env['ir.sequence'].next_by_code('hseq.moc') or _('New')
        return super().create(vals_list)

    def action_submit_review(self):
        self.write({'state': 'in_review'})

    def action_approve(self):
        self.write({'state': 'approved', 'approved_id': self.env.user.employee_id.id})

    def action_implement(self):
        self.write({'state': 'implemented', 'date_actual': fields.Date.today()})

    def action_close(self):
        self.write({'state': 'closed'})

    def action_reject(self):
        self.write({'state': 'rejected'})

    def action_reset_draft(self):
        self.write({'state': 'draft'})


class HseqMocLine(models.Model):
    _name = 'hseq.moc.line'
    _description = 'MOC Action Item'

    moc_id = fields.Many2one('hseq.moc', string='MOC', required=True, ondelete='cascade')
    sequence = fields.Integer(default=10)
    action = fields.Char(string='Action Required', required=True)
    responsible_id = fields.Many2one('hr.employee', string='Responsible')
    date_deadline = fields.Date(string='Due Date')
    status = fields.Selection([
        ('pending', 'Pending'), ('in_progress', 'In Progress'), ('done', 'Done'),
    ], string='Status', default='pending')
    notes = fields.Text(string='Notes')
