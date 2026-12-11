from odoo import fields, models


class QmsAuditQuestion(models.Model):
    _name = "qms.audit.question"
    _description = "Ngân hàng câu hỏi đánh giá nội bộ"
    _order = "process_id, sequence, id"

    name = fields.Text("Câu hỏi", required=True)
    clause = fields.Char("Điều khoản", required=True, help="Số điều khoản ISO 9001:2015 để tra cứu")
    process_id = fields.Many2one("qms.process", "Quá trình", required=True, ondelete="restrict")
    evidence = fields.Text("Bằng chứng cần xem")
    sequence = fields.Integer("Thứ tự", default=10)
    active = fields.Boolean("Đang dùng", default=True)
