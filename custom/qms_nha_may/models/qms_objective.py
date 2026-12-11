from odoo import api, fields, models


class QmsObjective(models.Model):
    _name = "qms.objective"
    _description = "Mục tiêu chất lượng (ISO 9001 mục 6.2, 9.1)"
    _inherit = ["mail.thread"]
    _order = "year desc, sequence, id"

    name = fields.Char("Mục tiêu", required=True, tracking=True)
    sequence = fields.Integer(default=10)
    metric = fields.Char("Chỉ số đo", required=True)
    unit = fields.Char("Đơn vị")
    direction = fields.Selection([("gte", "≥ (càng cao càng tốt)"), ("lte", "≤ (càng thấp càng tốt)")], "Hướng", required=True, default="gte")
    target = fields.Float("Chỉ tiêu", required=True, tracking=True)
    frequency = fields.Selection([("month", "Hằng tháng"), ("quarter", "Hằng quý"), ("year", "Hằng năm")], "Tần suất đo", default="month", required=True)
    year = fields.Integer("Năm", required=True, default=lambda s: fields.Date.today().year)
    process_id = fields.Many2one("qms.process", "Quá trình")
    user_id = fields.Many2one("res.users", "Người phụ trách", default=lambda s: s.env.user)
    plan = fields.Text("Kế hoạch đạt mục tiêu", help="Làm gì, nguồn lực, ai chịu trách nhiệm, khi nào xong, đánh giá kết quả thế nào (6.2.2)")
    measure_ids = fields.One2many("qms.objective.measure", "objective_id", "Kết quả đo")
    last_value = fields.Float("Kết quả kỳ gần nhất", compute="_compute_status", store=True)
    last_period = fields.Date("Kỳ gần nhất", compute="_compute_status", store=True)
    status = fields.Selection(
        [("none", "Chưa có số liệu"), ("met", "Đạt"), ("not_met", "Chưa đạt")],
        "Tình trạng", compute="_compute_status", store=True,
    )
    company_id = fields.Many2one("res.company", default=lambda s: s.env.company)

    @api.depends("measure_ids.value", "measure_ids.period", "target", "direction")
    def _compute_status(self):
        for o in self:
            last = o.measure_ids.sorted("period")[-1:] if o.measure_ids else False
            if not last:
                o.last_value, o.last_period, o.status = 0.0, False, "none"
                continue
            o.last_value, o.last_period = last.value, last.period
            ok = last.value >= o.target if o.direction == "gte" else last.value <= o.target
            o.status = "met" if ok else "not_met"


class QmsObjectiveMeasure(models.Model):
    _name = "qms.objective.measure"
    _description = "Kết quả đo mục tiêu chất lượng"
    _order = "period"

    objective_id = fields.Many2one("qms.objective", required=True, ondelete="cascade")
    period = fields.Date("Kỳ", required=True)
    value = fields.Float("Giá trị", required=True)
    note = fields.Char("Ghi chú")
    met = fields.Boolean("Đạt", compute="_compute_met", store=True)

    @api.depends("value", "objective_id.target", "objective_id.direction")
    def _compute_met(self):
        for m in self:
            o = m.objective_id
            m.met = m.value >= o.target if o.direction == "gte" else m.value <= o.target
