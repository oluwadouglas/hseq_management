# -*- coding: utf-8 -*-
from odoo import api, fields, models, _


class HseqEmergencyContact(models.Model):
    _name = 'hseq.emergency.contact'
    _description = 'Emergency Contact'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'sequence, name'

    name = fields.Char(string='Contact Name / Organization', required=True, tracking=True)
    sequence = fields.Integer(default=10)
    contact_type = fields.Selection([
        ('internal', 'Internal'),
        ('ambulance', 'Ambulance / Medical'),
        ('fire', 'Fire Brigade'),
        ('police', 'Police'),
        ('hospital', 'Hospital'),
        ('environmental', 'Environmental Agency'),
        ('utility', 'Utility Provider'),
        ('other', 'Other'),
    ], string='Contact Type', required=True)

    phone = fields.Char(string='Primary Phone', required=True)
    phone2 = fields.Char(string='Alternative Phone')
    email = fields.Char(string='Email')
    address = fields.Text(string='Address')
    site = fields.Char(string='Site / Location')
    available_24h = fields.Boolean(string='Available 24/7', default=False)
    availability = fields.Char(string='Availability Hours')
    notes = fields.Text(string='Notes')
    active = fields.Boolean(default=True)
    company_id = fields.Many2one('res.company', default=lambda self: self.env.company)

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if not vals.get('name'):
                vals['name'] = self.env['ir.sequence'].next_by_code('hseq.emergency.contact') or _('New')
        return super().create(vals_list)


class HseqEmergencyPlan(models.Model):
    _name = 'hseq.emergency.plan'
    _description = 'Emergency Plan'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'date desc, id desc'

    name = fields.Char(string='Plan Reference', required=True, copy=False,
                       readonly=True, default=lambda self: _('New'))
    state = fields.Selection([
        ('draft', 'Draft'),
        ('in_review', 'In Review'),
        ('approved', 'Approved / Active'),
        ('obsolete', 'Obsolete'),
    ], string='Status', default='draft', tracking=True, copy=False)

    title = fields.Char(string='Plan Title', required=True)
    plan_type = fields.Selection([
        ('fire', 'Fire Emergency Plan'),
        ('medical', 'Medical Emergency Plan'),
        ('chemical', 'Chemical Spill Plan'),
        ('flood', 'Flood Response Plan'),
        ('evacuation', 'General Evacuation Plan'),
        ('business_continuity', 'Business Continuity Plan'),
        ('other', 'Other'),
    ], string='Plan Type', required=True)

    date = fields.Date(string='Issue Date', default=fields.Date.today, required=True)
    date_review = fields.Date(string='Next Review Date')
    revision = fields.Char(string='Revision No.', default='Rev 0')
    site = fields.Char(string='Site / Location Covered')

    owner_id = fields.Many2one('hr.employee', string='Plan Owner', tracking=True)
    responsible_id = fields.Many2one('hr.employee', string='Responsible', tracking=True)
    approved_id = fields.Many2one('hr.employee', string='Approved By', tracking=True)
    company_id = fields.Many2one('res.company', default=lambda self: self.env.company)

    scope = fields.Text(string='Scope')
    objectives = fields.Text(string='Objectives')
    line_ids = fields.One2many('hseq.emergency.plan.line', 'plan_id', string='Action Steps')
    notes = fields.Html(string='Notes')

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get('name', _('New')) == _('New'):
                vals['name'] = self.env['ir.sequence'].next_by_code('hseq.emergency.plan') or _('New')
        return super().create(vals_list)

    def action_submit_review(self):
        self.write({'state': 'in_review'})

    def action_approve(self):
        self.write({'state': 'approved', 'approved_id': self.env.user.employee_id.id})

    def action_obsolete(self):
        self.write({'state': 'obsolete'})

    def action_reset_draft(self):
        self.write({'state': 'draft'})


class HseqEmergencyPlanLine(models.Model):
    _name = 'hseq.emergency.plan.line'
    _description = 'Emergency Plan Action Step'

    plan_id = fields.Many2one('hseq.emergency.plan', string='Plan',
                              required=True, ondelete='cascade')
    sequence = fields.Integer(default=10)
    step_no = fields.Char(string='Step No.')
    action = fields.Text(string='Action / Response Step', required=True)
    responsible_role = fields.Char(string='Responsible Role')
    responsible_id = fields.Many2one('hr.employee', string='Responsible Person')
    time_frame = fields.Char(string='Time Frame')
    resources = fields.Text(string='Resources / Equipment Needed')
