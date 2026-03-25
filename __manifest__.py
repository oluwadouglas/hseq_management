# -*- coding: utf-8 -*-
{
    'name': 'HSEQ Management',
    'version': '18.0.2.0.0',
    'summary': 'Health, Safety, Environment & Quality Management',
    'category': 'Health and Safety',
    'author': 'HSEQ Team',
    'depends': ['base', 'mail', 'hr'],
    'data': [
        # Security
        'security/groups.xml',
        'security/ir.model.access.csv',
        # Sequences
        'data/sequences.xml',
        # Core hseq.* views
        'views/ptw_views.xml',
        'views/moc_views.xml',
        'views/training_views.xml',
        'views/vehicle_check_views.xml',
        'views/drill_views.xml',
        'views/nc_views.xml',
        'views/inspection_views.xml',
        'views/ims_views.xml',
        'views/audit_views.xml',
        'views/ppe_views.xml',
        'views/fabi_views.xml',
        'views/facr_views.xml',
        'views/dtr_views.xml',
        'views/emergency_contact_views.xml',
        'views/emergency_plan_views.xml',
        'views/cleaning_rota_views.xml',
        # New custom.* views
        'views/custom_vehicle_requisition_views.xml',
        'views/custom_firstaid_views.xml',
        'views/custom_emergency_views.xml',
        'views/custom_ims_assessment_views.xml',
        'views/custom_audit_rota_dtr_views.xml',
        # Reports
        'reports/custom_reports.xml',
        # Dashboard + Menu (must be last)
        'views/hseq_dashboard.xml',
        'views/menu.xml',
    ],
    'assets': {
        'web.assets_backend': [
            'hseq_management/static/src/js/hseq_dashboard.js',
            'hseq_management/static/src/xml/hseq_dashboard.xml',
        ],
    },
    'installable': True,
    'application': True,
    'auto_install': False,
    'license': 'LGPL-3',
}
