# -*- coding: utf-8 -*-
from odoo import api, fields, models, _
from odoo.exceptions import UserError


class CustomDocumentTransfer(models.Model):
    _name = 'custom.document.transfer'
    _description = 'Document Transfer Request'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'id desc'

    name = fields.Char('Reference', readonly=True, default='/', copy=False)
    holder_department = fields.Char('Document Holder Department', default='Administration Office')
    transfer_line_ids = fields.One2many('custom.document.transfer.line', 'transfer_id', 'Documents')
    total_documents = fields.Integer('Total Documents', compute='_compute_stats', store=True)
    returned_count = fields.Integer('Returned', compute='_compute_stats', store=True)
    pending_returns = fields.Integer('Pending Returns', compute='_compute_stats', store=True)
    company_id = fields.Many2one('res.company', default=lambda self: self.env.company)
    state = fields.Selection([
        ('draft', 'Draft'),
        ('active', 'Active'),
        ('closed', 'Closed'),
    ], default='draft', string='Status', tracking=True)

    @api.depends('transfer_line_ids.is_returned')
    def _compute_stats(self):
        for rec in self:
            lines = rec.transfer_line_ids
            rec.total_documents = len(lines)
            rec.returned_count = sum(1 for l in lines if l.is_returned)
            rec.pending_returns = rec.total_documents - rec.returned_count

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get('name', '/') == '/':
                vals['name'] = self.env['ir.sequence'].next_by_code('custom.document.transfer') or '/'
        return super().create(vals_list)

    def action_activate(self):
        self.write({'state': 'active'})

    def action_close(self):
        if self.pending_returns > 0:
            raise UserError(_('Cannot close. %d document(s) still pending return.') % self.pending_returns)
        self.write({'state': 'closed'})

    def action_reset_draft(self):
        self.write({'state': 'draft'})

    def action_print_report(self):
        return self.env.ref('hseq_management.action_report_document_transfer').report_action(self)


class CustomDocumentTransferLine(models.Model):
    _name = 'custom.document.transfer.line'
    _description = 'Document Transfer Line'
    _order = 'transfer_date, id'

    transfer_id = fields.Many2one('custom.document.transfer', required=True, ondelete='cascade')
    transfer_date = fields.Date('Transfer Date', required=True, default=fields.Date.today)
    document_name = fields.Char('Document Name', required=True)
    staff_id = fields.Many2one('res.users', 'Staff Member')
    staff_signature = fields.Char('Staff Signature')
    return_date = fields.Date('Return Date')
    return_signature = fields.Char('Return Signature')
    is_returned = fields.Boolean('Returned', compute='_compute_is_returned', store=True)

    @api.depends('return_date')
    def _compute_is_returned(self):
        for rec in self:
            rec.is_returned = bool(rec.return_date)
