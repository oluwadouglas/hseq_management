# -*- coding: utf-8 -*-
from odoo import api, fields, models, _


class HseqFacr(models.Model):
    _name = 'hseq.facr'
    _description = 'First Aid Case Record'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'date desc, id desc'

    name = fields.Char(string='FACR Reference', required=True, copy=False,
                       readonly=True, default=lambda self: _('New'))
    state = fields.Selection([
        ('draft', 'Draft'),
        ('open', 'Open'),
        ('treated', 'Treated'),
        ('referred', 'Referred to Hospital'),
        ('closed', 'Closed'),
    ], string='Status', default='draft', tracking=True, copy=False)

    casualty_id = fields.Many2one('hr.employee', string='Casualty / Patient', tracking=True)
    casualty_name = fields.Char(string='Casualty Name (if non-employee)')
    date = fields.Datetime(string='Date & Time of Incident', default=fields.Datetime.now, required=True)
    date_deadline = fields.Date(string='Report Due Date')
    location = fields.Char(string='Location / Site', required=True)

    injury_type = fields.Selection([
        ('cut', 'Cut / Laceration'),
        ('burn', 'Burn'),
        ('fracture', 'Fracture'),
        ('sprain', 'Sprain / Strain'),
        ('eye', 'Eye Injury'),
        ('chemical', 'Chemical Exposure'),
        ('head', 'Head Injury'),
        ('collapse', 'Collapse / Unconscious'),
        ('other', 'Other'),
    ], string='Nature of Injury', required=True)

    body_part = fields.Char(string='Body Part Affected')
    description = fields.Text(string='Description of Incident')
    first_aider_id = fields.Many2one('hr.employee', string='First Aider', tracking=True)
    responsible_id = fields.Many2one('hr.employee', string='Responsible', tracking=True)
    company_id = fields.Many2one('res.company', default=lambda self: self.env.company)

    referred_hospital = fields.Char(string='Hospital / Clinic (if referred)')
    lost_time = fields.Boolean(string='Lost Time Incident?')
    lost_days = fields.Integer(string='Days Lost')

    treatment_ids = fields.One2many('hseq.facr.treatment', 'facr_id', string='Treatment Log')
    notes = fields.Html(string='Notes')

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get('name', _('New')) == _('New'):
                vals['name'] = self.env['ir.sequence'].next_by_code('hseq.facr') or _('New')
        return super().create(vals_list)

    def action_open(self):
        self.write({'state': 'open'})

    def action_treated(self):
        self.write({'state': 'treated'})

    def action_refer(self):
        self.write({'state': 'referred'})

    def action_close(self):
        self.write({'state': 'closed'})

    def action_reset_draft(self):
        self.write({'state': 'draft'})


class HseqFacrTreatment(models.Model):
    _name = 'hseq.facr.treatment'
    _description = 'First Aid Treatment Log'

    facr_id = fields.Many2one('hseq.facr', string='Case', required=True, ondelete='cascade')
    sequence = fields.Integer(default=10)
    date = fields.Datetime(string='Treatment Date/Time', default=fields.Datetime.now)
    treatment = fields.Text(string='Treatment Given', required=True)
    administered_by_id = fields.Many2one('hr.employee', string='Administered By')
    outcome = fields.Selection([
        ('improved', 'Improved'), ('referred', 'Referred'), ('monitoring', 'Monitoring'),
    ], string='Outcome')
    notes = fields.Char(string='Notes')
