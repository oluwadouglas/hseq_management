# -*- coding: utf-8 -*-
from odoo import api, fields, models, _
from odoo.exceptions import UserError


class HseqInspection(models.Model):
    _name = 'hseq.inspection'
    _description = 'HSE Site Inspection'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'date desc, id desc'

    name = fields.Char(string='Inspection Reference', required=True, copy=False,
                       readonly=True, default=lambda self: _('New'))
    state = fields.Selection([
        ('draft', 'Draft'),
        ('in_progress', 'In Progress'),
        ('completed', 'Completed'),
        ('closed', 'Closed'),
    ], string='Status', default='draft', tracking=True, copy=False)

    inspection_type = fields.Selection([
        ('routine', 'Routine Site Inspection'),
        ('fire', 'Fire Safety Inspection'),
        ('electrical', 'Electrical Inspection'),
        ('environmental', 'Environmental Inspection'),
        ('general', 'General HSE Walk'),
        ('other', 'Other'),
    ], string='Inspection Type', required=True)

    title = fields.Char(string='Inspection Title', required=True)
    site = fields.Char(string='Site / Area Inspected', required=True)
    date = fields.Date(string='Inspection Date', default=fields.Date.today, required=True)
    date_deadline = fields.Date(string='Action Due Date')

    inspector_id = fields.Many2one('hr.employee', string='Lead Inspector', tracking=True)
    responsible_id = fields.Many2one('hr.employee', string='Responsible Person', tracking=True)
    approved_id = fields.Many2one('hr.employee', string='Reviewed By', tracking=True)
    company_id = fields.Many2one('res.company', default=lambda self: self.env.company)

    summary = fields.Text(string='Inspection Summary')
    line_ids = fields.One2many('hseq.inspection.line', 'inspection_id', string='Findings')
    notes = fields.Html(string='Notes')

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get('name', _('New')) == _('New'):
                vals['name'] = self.env['ir.sequence'].next_by_code('hseq.inspection') or _('New')
        return super().create(vals_list)

    def action_start(self):
        self.write({'state': 'in_progress'})

    def action_complete(self):
        self.write({'state': 'completed'})

    def action_close(self):
        self.write({'state': 'closed', 'approved_id': self.env.user.employee_id.id})

    def action_reset_draft(self):
        self.write({'state': 'draft'})


class HseqInspectionLine(models.Model):
    _name = 'hseq.inspection.line'
    _description = 'Inspection Finding'

    inspection_id = fields.Many2one('hseq.inspection', string='Inspection',
                                    required=True, ondelete='cascade')
    sequence = fields.Integer(default=10)
    item = fields.Char(string='Inspection Item / Area', required=True)
    category = fields.Selection([
        ('housekeeping', 'Housekeeping'),
        ('fire', 'Fire Safety'),
        ('electrical', 'Electrical'),
        ('ppe', 'PPE'),
        ('machinery', 'Machinery / Equipment'),
        ('chemicals', 'Chemicals'),
        ('ergonomics', 'Ergonomics'),
        ('environmental', 'Environmental'),
        ('other', 'Other'),
    ], string='Category')
    result = fields.Selection([
        ('satisfactory', 'Satisfactory'),
        ('observation', 'Observation'),
        ('minor', 'Minor Non-Conformance'),
        ('major', 'Major Non-Conformance'),
        ('na', 'N/A'),
    ], string='Result', default='satisfactory')
    finding = fields.Text(string='Finding / Observation')
    action_required = fields.Text(string='Action Required')
    responsible_id = fields.Many2one('hr.employee', string='Responsible')
    date_deadline = fields.Date(string='Due Date')
    status = fields.Selection([
        ('open', 'Open'), ('in_progress', 'In Progress'), ('closed', 'Closed'),
    ], string='Status', default='open')
