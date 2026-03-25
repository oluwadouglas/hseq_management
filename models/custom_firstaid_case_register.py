# -*- coding: utf-8 -*-
from odoo import api, fields, models, _


class CustomFirstaidCaseRegister(models.Model):
    _name = 'custom.firstaid.case.register'
    _description = 'First Aid Cases Register'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'report_date desc, id desc'

    name = fields.Char('Reference', readonly=True, default='/', copy=False)
    report_date = fields.Date('Report Date', required=True, default=fields.Date.today)
    location = fields.Char('Location', required=True)
    medic_id = fields.Many2one('res.users', 'Medic / First Aider', required=True,
                                default=lambda self: self.env.user)
    report_month = fields.Char('Report Month', required=True)
    case_line_ids = fields.One2many('custom.firstaid.case.line', 'register_id', 'Cases')
    reviewed_by = fields.Many2one('res.users', 'Reviewed By (HR Manager)')
    company_id = fields.Many2one('res.company', default=lambda self: self.env.company)
    state = fields.Selection([
        ('draft', 'Draft'),
        ('submitted', 'Submitted to HR'),
        ('reviewed', 'Reviewed'),
    ], default='draft', string='Status', tracking=True)

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get('name', '/') == '/':
                vals['name'] = self.env['ir.sequence'].next_by_code('custom.firstaid.case.register') or '/'
        return super().create(vals_list)

    def action_submit(self):
        self.write({'state': 'submitted'})

    def action_mark_reviewed(self):
        self.write({'state': 'reviewed', 'reviewed_by': self.env.user.id})

    def action_reset_draft(self):
        self.write({'state': 'draft'})

    def action_print_report(self):
        return self.env.ref('hseq_management.action_report_firstaid_case_register').report_action(self)


class CustomFirstaidCaseLine(models.Model):
    _name = 'custom.firstaid.case.line'
    _description = 'First Aid Case Line'
    _order = 'sequence, id'

    register_id = fields.Many2one('custom.firstaid.case.register', required=True, ondelete='cascade')
    sequence = fields.Integer('No.', default=10)
    employee_id = fields.Many2one('hr.employee', 'Employee Name')
    department_id = fields.Many2one('hr.department', 'Department')
    nature_of_injury = fields.Text('Nature of Injury', required=True)
