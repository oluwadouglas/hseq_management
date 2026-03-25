# -*- coding: utf-8 -*-
from odoo import api, fields, models, _
from odoo.exceptions import UserError


class HseqPtw(models.Model):
    _name = 'hseq.ptw'
    _description = 'Permit to Work'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'date desc, id desc'

    name = fields.Char(string='PTW Reference', required=True, copy=False,
                       readonly=True, default=lambda self: _('New'))
    state = fields.Selection([
        ('draft', 'Draft'),
        ('submitted', 'Submitted'),
        ('approved', 'Approved'),
        ('active', 'Active'),
        ('closed', 'Closed'),
        ('cancelled', 'Cancelled'),
    ], string='Status', default='draft', tracking=True, copy=False)

    permit_type = fields.Selection([
        ('hot_work', 'Hot Work'),
        ('confined_space', 'Confined Space Entry'),
        ('electrical', 'Electrical Isolation'),
        ('working_at_height', 'Working at Height'),
        ('excavation', 'Excavation'),
        ('general', 'General'),
    ], string='Permit Type', required=True)

    location = fields.Char(string='Work Location', required=True)
    description = fields.Text(string='Work Description')
    date = fields.Date(string='Issue Date', default=fields.Date.today, required=True)
    date_start = fields.Datetime(string='Work Start Time', required=True)
    date_end = fields.Datetime(string='Work End Time', required=True)
    date_deadline = fields.Date(string='Expiry Date')

    responsible_id = fields.Many2one('hr.employee', string='Responsible Person',
                                     tracking=True)
    issuer_id = fields.Many2one('hr.employee', string='Issued By', tracking=True)
    approved_id = fields.Many2one('hr.employee', string='Approved By', tracking=True)
    company_id = fields.Many2one('res.company', string='Company',
                                 default=lambda self: self.env.company)

    hazard_ids = fields.One2many('hseq.ptw.line', 'ptw_id', string='Hazards & Controls')
    notes = fields.Html(string='Additional Notes')

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get('name', _('New')) == _('New'):
                vals['name'] = self.env['ir.sequence'].next_by_code('hseq.ptw') or _('New')
        return super().create(vals_list)

    def action_submit(self):
        self.write({'state': 'submitted'})

    def action_approve(self):
        self.ensure_one()
        self.write({'state': 'approved', 'approved_id': self.env.user.employee_id.id})

    def action_activate(self):
        self.write({'state': 'active'})

    def action_close(self):
        self.write({'state': 'closed'})

    def action_cancel(self):
        self.write({'state': 'cancelled'})

    def action_reset_draft(self):
        self.write({'state': 'draft'})


class HseqPtwLine(models.Model):
    _name = 'hseq.ptw.line'
    _description = 'PTW Hazard & Control Line'

    ptw_id = fields.Many2one('hseq.ptw', string='Permit', required=True, ondelete='cascade')
    sequence = fields.Integer(string='Seq', default=10)
    hazard = fields.Char(string='Hazard Identified', required=True)
    risk_level = fields.Selection([
        ('low', 'Low'), ('medium', 'Medium'), ('high', 'High'), ('critical', 'Critical'),
    ], string='Risk Level', default='medium')
    control_measure = fields.Text(string='Control Measure')
    responsible_id = fields.Many2one('hr.employee', string='Responsible')
