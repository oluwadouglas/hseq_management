# -*- coding: utf-8 -*-
from odoo import http, fields
from odoo.http import request
from datetime import date, timedelta


class HseqDashboardController(http.Controller):

    @http.route('/hseq/dashboard/data', type='json', auth='user')
    def get_dashboard_data(self):
        env = request.env
        today = date.today()
        first_of_month = today.replace(day=1)
        three_months_ago = today - timedelta(days=90)

        # 1. Open Permits to Work
        open_ptw = env['hseq.ptw'].search_count([
            ('state', 'in', ['draft', 'submitted', 'approved', 'active'])
        ])

        # 2. Overdue Corrective Actions (NC)
        overdue_nc = env['hseq.nc'].search_count([
            ('is_overdue', '=', True)
        ])

        # 3. Emergency Drills last 3 months
        drills_last_3m = env['hseq.drill'].search_count([
            ('date', '>=', fields.Datetime.to_string(
                fields.Datetime.now() - timedelta(days=90)
            ))
        ])

        # 4. First Aid Cases this month
        facr_this_month = env['hseq.facr'].search_count([
            ('date', '>=', fields.Datetime.to_string(
                fields.Datetime.now().replace(day=1, hour=0, minute=0, second=0)
            ))
        ])

        # 5. MOC Pending Approval
        moc_pending = env['hseq.moc'].search_count([
            ('state', '=', 'in_review')
        ])

        # 6. Days since last HSE Inspection
        last_inspection = env['hseq.inspection'].search(
            [('state', '=', 'closed')],
            order='date desc',
            limit=1
        )
        days_since_inspection = None
        if last_inspection:
            delta = today - last_inspection.date
            days_since_inspection = delta.days

        # 7. PPE items issued this month (count of PPE line items)
        ppe_records = env['hseq.ppe'].search([
            ('date', '>=', first_of_month.isoformat()),
            ('state', 'in', ['issued', 'acknowledged', 'returned']),
        ])
        ppe_issued_this_month = sum(
            len(r.line_ids) for r in ppe_records
        )

        # 8. Latest IMS Compliance % (from last approved assessment)
        last_ims = env['hseq.ims'].search(
            [('state', '=', 'approved')],
            order='date desc',
            limit=1
        )
        ims_compliance = last_ims.compliance_score if last_ims else None

        return {
            'open_ptw': open_ptw,
            'overdue_nc': overdue_nc,
            'drills_last_3m': drills_last_3m,
            'facr_this_month': facr_this_month,
            'moc_pending': moc_pending,
            'days_since_inspection': days_since_inspection,
            'ppe_issued_this_month': ppe_issued_this_month,
            'ims_compliance': ims_compliance,
        }
