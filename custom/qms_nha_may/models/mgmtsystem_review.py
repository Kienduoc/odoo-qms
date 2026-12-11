from odoo import fields, models


class MgmtsystemReview(models.Model):
    _inherit = "mgmtsystem.review"

    qms_audit_ids = fields.Many2many(
        "mgmtsystem.audit", string="Kết quả đánh giá nội bộ được xem xét",
        help="Đầu vào 9.3.2: kết quả đánh giá",
    )
    qms_objective_ids = fields.Many2many(
        "qms.objective", string="Mục tiêu chất lượng được xem xét",
    )
    qms_risk_ids = fields.Many2many(
        "qms.risk", string="Rủi ro và cơ hội được xem xét",
    )
