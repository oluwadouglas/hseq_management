# -*- coding: utf-8 -*-
from odoo import api, fields, models, _


class HseqVehicleCheck(models.Model):
    _name = 'hseq.vehicle.check'
    _description = 'Vehicle Before-Use Check'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'date desc, id desc'

    name = fields.Char(string='VIC Reference', required=True, copy=False,
                       readonly=True, default=lambda self: _('New'))
    state = fields.Selection([
        ('draft', 'Draft'),
        ('pass', 'Passed'),
        ('fail', 'Failed - Action Required'),
        ('closed', 'Closed'),
    ], string='Status', default='draft', tracking=True, copy=False)

    vehicle_reg = fields.Char(string='Vehicle Registration', required=True)
    vehicle_type = fields.Selection([
        ('car', 'Car / Van'),
        ('truck', 'Truck / HGV'),
        ('forklift', 'Forklift'),
        ('plant', 'Plant Equipment'),
        ('other', 'Other'),
    ], string='Vehicle Type', required=True)

    date = fields.Date(string='Check Date', default=fields.Date.today, required=True)
    mileage = fields.Float(string='Mileage / Hours')
    driver_id = fields.Many2one('hr.employee', string='Driver / Operator', required=True)
    responsible_id = fields.Many2one('hr.employee', string='Verified By', tracking=True)
    company_id = fields.Many2one('res.company', default=lambda self: self.env.company)

    check_ids = fields.One2many('hseq.vehicle.check.line', 'check_id', string='Check Items')
    notes = fields.Html(string='Notes')
    overall_result = fields.Selection([
        ('pass', 'Pass'), ('fail', 'Fail'), ('conditional', 'Conditional'),
    ], string='Overall Result', tracking=True)

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get('name', _('New')) == _('New'):
                vals['name'] = self.env['ir.sequence'].next_by_code('hseq.vehicle.check') or _('New')
        return super().create(vals_list)

    def action_pass(self):
        self.write({'state': 'pass', 'overall_result': 'pass'})

    def action_fail(self):
        self.write({'state': 'fail', 'overall_result': 'fail'})

    def action_close(self):
        self.write({'state': 'closed'})

    def action_reset_draft(self):
        self.write({'state': 'draft'})


class HseqVehicleCheckLine(models.Model):
    _name = 'hseq.vehicle.check.line'
    _description = 'Vehicle Check Item'

    check_id = fields.Many2one('hseq.vehicle.check', string='Check', required=True, ondelete='cascade')
    sequence = fields.Integer(default=10)
    item = fields.Char(string='Check Item', required=True)
    category = fields.Selection([
        ('lights', 'Lights & Indicators'),
        ('tyres', 'Tyres & Wheels'),
        ('brakes', 'Brakes'),
        ('fluids', 'Fluids & Fuel'),
        ('body', 'Body & Mirrors'),
        ('safety', 'Safety Equipment'),
        ('engine', 'Engine'),
        ('other', 'Other'),
    ], string='Category')
    result = fields.Selection([
        ('ok', 'OK'), ('defect', 'Defect'), ('na', 'N/A'),
    ], string='Result', default='ok')
    remarks = fields.Char(string='Remarks')
