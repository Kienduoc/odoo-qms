from odoo import api, fields, models


class QmsRisk(models.Model):
    _name = "qms.risk"
    _description = "Rủi ro và cơ hội (ISO 9001 mục 6.1)"
    _inherit = ["mail.thread", "mail.activity.mixin"]
    _order = "score desc, id desc"

    name = fields.Char("Mô tả", required=True, tracking=True)
    kind = fields.Selection([("risk", "Rủi ro"), ("opportunity", "Cơ hội")], "Loại", required=True, default="risk")
    process_id = fields.Many2one("qms.process", "Quá trình")
    context_issue = fields.Text("Vấn đề bối cảnh / yêu cầu bên quan tâm", help="Liên hệ mục 4.1 và 4.2")
    probability_id = fields.Many2one("mgmtsystem.risk.probability", "Khả năng xảy ra", required=True, tracking=True)
    severity_id = fields.Many2one("mgmtsystem.risk.severity", "Mức độ tác động", required=True, tracking=True)
    score = fields.Integer("Điểm", compute="_compute_score", store=True)
    level = fields.Selection(
        [("low", "Thấp"), ("medium", "Trung bình"), ("high", "Cao")],
        "Mức", compute="_compute_score", store=True,
    )
    treatment = fields.Text("Biện pháp xử lý", tracking=True)
    user_id = fields.Many2one("res.users", "Người phụ trách", default=lambda s: s.env.user, tracking=True)
    review_date = fields.Date("Ngày xem lại", tracking=True)
    state = fields.Selection(
        [("open", "Mở"), ("treating", "Đang xử lý"), ("controlled", "Đã kiểm soát"), ("closed", "Đóng")],
        "Trạng thái", default="open", required=True, tracking=True,
    )
    action_ids = fields.Many2many("mgmtsystem.action", string="Hành động liên quan")
    system_id = fields.Many2one("mgmtsystem.system", "Hệ thống")
    company_id = fields.Many2one("res.company", default=lambda s: s.env.company)
    color = fields.Integer(compute="_compute_score", store=True)

    @api.depends("probability_id.value", "severity_id.value")
    def _compute_score(self):
        """Ngưỡng mặc định: ≥ 15 cao, 8–14 trung bình, ≤ 7 thấp (doanh nghiệp tự điều chỉnh)."""
        for r in self:
            r.score = (r.probability_id.value or 0) * (r.severity_id.value or 0)
            r.level = "high" if r.score >= 15 else "medium" if r.score >= 8 else "low"
            r.color = {"high": 1, "medium": 3, "low": 10}[r.level]
