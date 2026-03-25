# -*- coding: utf-8 -*-
from odoo import api, fields, models, _


class HseqPpe(models.Model):
    _name = 'hseq.ppe'
    _description = 'PPE Issuance & Receipt'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'date desc, id desc'

    name = fields.Char(string='PPE Reference', required=True, copy=False,
                       readonly=True, default=lambda self: _('New'))
    state = fields.Selection([
        ('draft', 'Draft'),
        ('issued', 'Issued'),
        ('acknowledged', 'Acknowledged'),
        ('returned', 'Returned'),
        ('cancelled', 'Cancelled'),
    ], string='Status', default='draft', tracking=True, copy=False)

    date = fields.Date(string='Issue Date', default=fields.Date.today, required=True)
    date_deadline = fields.Date(string='PPE Expiry / Review Date')
    employee_id = fields.Many2one('hr.employee', string='Issued To', required=True, tracking=True)
    department_id = fields.Many2one('hr.department', string='Department',
                                    related='employee_id.department_id', store=True)
    issued_by_id = fields.Many2one('hr.employee', string='Issued By', tracking=True)
    responsible_id = fields.Many2one('hr.employee', string='Responsible', tracking=True)
    company_id = fields.Many2one('res.company', default=lambda self: self.env.company)

    line_ids = fields.One2many('hseq.ppe.line', 'ppe_id', string='PPE Items')
    notes = fields.Html(string='Notes / Acknowledgement')

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get('name', _('New')) == _('New'):
                vals['name'] = self.env['ir.sequence'].next_by_code('hseq.ppe') or _('New')
        return super().create(vals_list)

    def action_issue(self):
        self.write({'state': 'issued'})

    def action_acknowledge(self):
        self.write({'state': 'acknowledged'})

    def action_return(self):
        self.write({'state': 'returned'})

    def action_cancel(self):
        self.write({'state': 'cancelled'})

    def action_reset_draft(self):
        self.write({'state': 'draft'})


class HseqPpeLine(models.Model):
    _name = 'hseq.ppe.line'
    _description = 'PPE Item Line'

    ppe_id = fields.Many2one('hseq.ppe', string='PPE Record', required=True, ondelete='cascade')
    sequence = fields.Integer(default=10)
    ppe_type = fields.Selection([
        ('helmet', 'Safety Helmet'),
        ('gloves', 'Safety Gloves'),
        ('boots', 'Safety Boots'),
        ('vest', 'High-Vis Vest'),
        ('respirator', 'Respirator / Mask'),
        ('goggles', 'Safety Goggles'),
        ('harness', 'Safety Harness'),
        ('earmuffs', 'Ear Muffs / Plugs'),
        ('coverall', 'Coverall / Overall'),
        ('other', 'Other'),
    ], string='PPE Type', required=True)
    description = fields.Char(string='Description / Model')
    size = fields.Char(string='Size')
    quantity = fields.Float(string='Quantity', default=1.0)
    serial_no = fields.Char(string='Serial / Batch No.')
    condition = fields.Selection([
        ('new', 'New'), ('good', 'Good'), ('worn', 'Worn'), ('damaged', 'Damaged'),
    ], string='Condition', default='new')
    expiry_date = fields.Date(string='Expiry Date')
    returned = fields.Boolean(string='Returned')
