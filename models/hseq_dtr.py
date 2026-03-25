# -*- coding: utf-8 -*-
from odoo import api, fields, models, _


class HseqDtr(models.Model):
    _name = 'hseq.dtr'
    _description = 'Document Transfer Request'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'date desc, id desc'

    name = fields.Char(string='DTR Reference', required=True, copy=False,
                       readonly=True, default=lambda self: _('New'))
    state = fields.Selection([
        ('draft', 'Draft'),
        ('submitted', 'Submitted'),
        ('in_transit', 'In Transit'),
        ('delivered', 'Delivered'),
        ('acknowledged', 'Acknowledged'),
        ('cancelled', 'Cancelled'),
    ], string='Status', default='draft', tracking=True, copy=False)

    title = fields.Char(string='Transfer Title', required=True)
    transfer_type = fields.Selection([
        ('incoming', 'Incoming'), ('outgoing', 'Outgoing'), ('internal', 'Internal'),
    ], string='Transfer Type', required=True, default='outgoing')

    date = fields.Date(string='Request Date', default=fields.Date.today, required=True)
    date_required = fields.Date(string='Required By Date')
    date_sent = fields.Date(string='Date Sent / Dispatched')
    date_received = fields.Date(string='Date Received')

    from_party = fields.Char(string='From (Department / Company)')
    to_party = fields.Char(string='To (Department / Company)')
    sent_by_id = fields.Many2one('hr.employee', string='Sent By', tracking=True)
    received_by_id = fields.Many2one('hr.employee', string='Received By', tracking=True)
    responsible_id = fields.Many2one('hr.employee', string='Responsible', tracking=True)
    company_id = fields.Many2one('res.company', default=lambda self: self.env.company)

    line_ids = fields.One2many('hseq.dtr.line', 'dtr_id', string='Documents')
    notes = fields.Html(string='Notes')

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get('name', _('New')) == _('New'):
                vals['name'] = self.env['ir.sequence'].next_by_code('hseq.dtr') or _('New')
        return super().create(vals_list)

    def action_submit(self):
        self.write({'state': 'submitted'})

    def action_in_transit(self):
        self.write({'state': 'in_transit', 'date_sent': fields.Date.today()})

    def action_deliver(self):
        self.write({'state': 'delivered', 'date_received': fields.Date.today()})

    def action_acknowledge(self):
        self.write({'state': 'acknowledged'})

    def action_cancel(self):
        self.write({'state': 'cancelled'})

    def action_reset_draft(self):
        self.write({'state': 'draft'})


class HseqDtrLine(models.Model):
    _name = 'hseq.dtr.line'
    _description = 'DTR Document Line'

    dtr_id = fields.Many2one('hseq.dtr', string='DTR', required=True, ondelete='cascade')
    sequence = fields.Integer(default=10)
    document_title = fields.Char(string='Document Title', required=True)
    document_no = fields.Char(string='Document No. / Rev.')
    document_type = fields.Selection([
        ('procedure', 'Procedure'), ('form', 'Form'), ('drawing', 'Drawing'),
        ('specification', 'Specification'), ('report', 'Report'), ('certificate', 'Certificate'),
        ('other', 'Other'),
    ], string='Document Type')
    quantity = fields.Integer(string='Quantity', default=1)
    format = fields.Selection([
        ('hard_copy', 'Hard Copy'), ('electronic', 'Electronic'), ('both', 'Both'),
    ], string='Format', default='electronic')
    received = fields.Boolean(string='Received')
    remarks = fields.Char(string='Remarks')
