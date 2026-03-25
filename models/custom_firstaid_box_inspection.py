# -*- coding: utf-8 -*-
from odoo import api, fields, models, _


class CustomFirstaidBoxInspection(models.Model):
    _name = 'custom.firstaid.box.inspection'
    _description = 'First Aid Box Inspection'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'inspection_date desc, id desc'

    name = fields.Char('Reference', readonly=True, default='/', copy=False)
    inspection_date = fields.Date('Inspection Date', required=True, default=fields.Date.today)
    location = fields.Char('Location')
    inspected_by = fields.Many2one('res.users', 'Inspected By', required=True,
                                    default=lambda self: self.env.user)
    approved_by = fields.Many2one('res.users', 'Approved By', required=True)
    item_line_ids = fields.One2many('custom.firstaid.box.item', 'inspection_id', 'Items')
    company_id = fields.Many2one('res.company', default=lambda self: self.env.company)
    state = fields.Selection([
        ('draft', 'Draft'),
        ('inspected', 'Inspected'),
        ('approved', 'Approved'),
    ], default='draft', string='Status', tracking=True)

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get('name', '/') == '/':
                vals['name'] = self.env['ir.sequence'].next_by_code('custom.firstaid.box.inspection') or '/'
        return super().create(vals_list)

    def action_submit(self):
        self.write({'state': 'inspected'})

    def action_approve(self):
        self.write({'state': 'approved'})

    def action_reset_draft(self):
        self.write({'state': 'draft'})

    def action_print_report(self):
        return self.env.ref('hseq_management.action_report_firstaid_box_inspection').report_action(self)


class CustomFirstaidBoxItem(models.Model):
    _name = 'custom.firstaid.box.item'
    _description = 'First Aid Box Item'
    _order = 'id'

    inspection_id = fields.Many2one('custom.firstaid.box.inspection', required=True, ondelete='cascade')
    item_name = fields.Char('Item', required=True)
    uom = fields.Char('UOM')
    quantity = fields.Float('Qty')
    item_date = fields.Date('Date')
    is_ok = fields.Boolean('OK', default=False)
