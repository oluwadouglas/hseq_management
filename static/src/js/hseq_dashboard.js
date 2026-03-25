/** @odoo-module **/
import { registry } from "@web/core/registry";
import { useService } from "@web/core/utils/hooks";
import { rpc } from "@web/core/network/rpc";
import { Component, useState, onWillStart } from "@odoo/owl";

class HseqDashboard extends Component {
    static template = "hseq_management.Dashboard";
    static props = ["*"];

    setup() {
        this.action = useService("action");
        this.state = useState({
            loading: true,
            open_ptw: 0,
            overdue_nc: 0,
            drills_last_3m: 0,
            facr_this_month: 0,
            moc_pending: 0,
            days_since_inspection: null,
            ppe_issued_this_month: 0,
            ims_compliance: null,
        });

        onWillStart(async () => {
            await this._loadDashboardData();
        });
    }

    async _loadDashboardData() {
        try {
            const data = await rpc("/hseq/dashboard/data", {});
            Object.assign(this.state, data, { loading: false });
        } catch (e) {
            console.error("HSEQ Dashboard load error:", e);
            this.state.loading = false;
        }
    }

    openModel(model, domain) {
        this.action.doAction({
            type: "ir.actions.act_window",
            name: model,
            res_model: model,
            view_mode: "list,form",
            views: [[false, "list"], [false, "form"]],
            domain: domain || [],
        });
    }
}

registry.category("actions").add("hseq_management.Dashboard", HseqDashboard);
