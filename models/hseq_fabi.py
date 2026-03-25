# -*- coding: utf-8 -*-
from odoo import api, fields, models, _


class HseqFabi(models.Model):
    _name = 'hseq.fabi'
    _description = 'First Aid Box Inspection'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'date desc, id desc'

    name = fields.Char(string='FABI Reference', required=True, copy=False,
                       readonly=True, default=lambda self: _('New'))
    state = fields.Selection([
        ('draft', 'Draft'),
        ('pass', 'Passed'),
        ('fail', 'Failed - Restock Required'),
        ('closed', 'Closed'),
    ], string='Status', default='draft', tracking=True, copy=False)

    location = fields.Char(string='First Aid Box Location', required=True)
    box_id = fields.Char(string='Box ID / Label')
    date = fields.Date(string='Inspection Date', default=fields.Date.today, required=True)
    date_deadline = fields.Date(string='Next Inspection Due')

    inspector_id = fields.Many2one('hr.employee', string='Inspector', tracking=True)
    responsible_id = fields.Many2one('hr.employee', string='Responsible', tracking=True)
    company_id = fields.Many2one('res.company', default=lambda self: self.env.company)

    overall_result = fields.Selection([
        ('pass', 'Pass - All Items Present'),
        ('partial', 'Partial - Restock Needed'),
        ('fail', 'Fail - Immediate Restock'),
    ], string='Overall Result', tracking=True)

    line_ids = fields.One2many('hseq.fabi.line', 'fabi_id', string='Contents Check')
    notes = fields.Html(string='Notes')

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get('name', _('New')) == _('New'):
                vals['name'] = self.env['ir.sequence'].next_by_code('hseq.fabi') or _('New')
        return super().create(vals_list)

    def action_pass(self):
        self.write({'state': 'pass', 'overall_result': 'pass'})

    def action_fail(self):
        self.write({'state': 'fail', 'overall_result': 'fail'})

    def action_close(self):
        self.write({'state': 'closed'})

    def action_reset_draft(self):
        self.write({'state': 'draft'})


class HseqFabiLine(models.Model):
    _name = 'hseq.fabi.line'
    _description = 'First Aid Box Item Check'

    fabi_id = fields.Many2one('hseq.fabi', string='Inspection', required=True, ondelete='cascade')
    sequence = fields.Integer(default=10)
    item = fields.Char(string='Item', required=True)
    required_qty = fields.Float(string='Required Qty', default=1.0)
    actual_qty = fields.Float(string='Actual Qty', default=0.0)
    expiry_date = fields.Date(string='Expiry Date')
    status = fields.Selection([
        ('ok', 'OK'), ('restock', 'Restock Needed'), ('expired', 'Expired'), ('missing', 'Missing'),
    ], string='Status', default='ok')
    remarks = fields.Char(string='Remarks')
