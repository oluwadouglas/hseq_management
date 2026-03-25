# -*- coding: utf-8 -*-
from odoo import api, fields, models, _
from odoo.exceptions import UserError


class CustomVehicleRequisition(models.Model):
    _name = 'custom.vehicle.requisition'
    _description = 'Vehicle Requisition Form'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'date_required desc, id desc'

    name = fields.Char('Reference', readonly=True, default='/', copy=False)
    requested_by = fields.Many2one('res.users', 'Requested By', required=True,
                                    default=lambda self: self.env.user)
    department_id = fields.Many2one('hr.department', 'Department')
    vehicle_type = fields.Selection([
        ('double_cabin', 'Double Cabin'),
        ('saloon', 'Saloon'),
        ('van', 'Van'),
    ], string='Vehicle Type', required=True, tracking=True)
    number_plate = fields.Char('Number Plate')
    journey_from = fields.Char('Journey From', required=True)
    journey_to = fields.Char('Journey To', required=True)
    expected_km = fields.Float('Expected KM')
    purpose = fields.Text('Purpose/Description', required=True)
    date_required = fields.Datetime('Date & Time Required', required=True)
    fleet_approver_id = fields.Many2one('res.users', 'Fleet Approver')
    fleet_approved_date = fields.Datetime('Fleet Approved Date', readonly=True)
    fleet_remarks = fields.Text('Fleet Remarks')
    md_approver_id = fields.Many2one('res.users', 'MD / Head of Operations')
    md_approved = fields.Boolean('MD Approved')
    md_approved_date = fields.Datetime('MD Approved Date', readonly=True)
    rejection_reason = fields.Text('Rejection Reason')
    company_id = fields.Many2one('res.company', default=lambda self: self.env.company)
    state = fields.Selection([
        ('draft', 'Draft'),
        ('submitted', 'Submitted'),
        ('fleet_approved', 'Fleet Approved'),
        ('md_approved', 'MD Approved'),
        ('rejected', 'Rejected'),
        ('completed', 'Completed'),
    ], default='draft', string='Status', tracking=True)

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get('name', '/') == '/':
                vals['name'] = self.env['ir.sequence'].next_by_code('custom.vehicle.requisition') or '/'
        return super().create(vals_list)

    def action_submit(self):
        self.write({'state': 'submitted'})

    def action_fleet_approve(self):
        self.write({'state': 'fleet_approved',
                    'fleet_approver_id': self.env.user.id,
                    'fleet_approved_date': fields.Datetime.now()})

    def action_md_approve(self):
        self.write({'state': 'md_approved',
                    'md_approver_id': self.env.user.id,
                    'md_approved': True,
                    'md_approved_date': fields.Datetime.now()})

    def action_complete(self):
        self.write({'state': 'completed'})

    def action_reject(self):
        self.write({'state': 'rejected'})

    def action_reset_draft(self):
        self.write({'state': 'draft'})

    def action_print_report(self):
        return self.env.ref('hseq_management.action_report_vehicle_requisition').report_action(self)
