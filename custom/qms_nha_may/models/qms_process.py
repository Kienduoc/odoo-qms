from odoo import fields, models


class QmsProcess(models.Model):
    _name = "qms.process"
    _description = "Quá trình của nhà máy"
    _order = "sequence, id"

    name = fields.Char("Quá trình", required=True)
    code = fields.Char("Mã", required=True)
    sequence = fields.Integer("Thứ tự", default=10)
    clause_hint = fields.Char("Điều khoản chính", help="Điều khoản ISO 9001:2015 thường gắn với quá trình này")
    active = fields.Boolean("Đang dùng", default=True)
