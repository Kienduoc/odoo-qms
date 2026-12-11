from odoo import _, fields, models
from odoo.exceptions import UserError


class MgmtsystemVerificationLine(models.Model):
    _inherit = "mgmtsystem.verification.line"

    clause = fields.Char("Điều khoản")
    process_id = fields.Many2one("qms.process", "Quá trình")
    evidence = fields.Text("Bằng chứng cần xem")
    question_id = fields.Many2one("qms.audit.question", "Câu hỏi gốc", ondelete="set null")


class MgmtsystemAudit(models.Model):
    _inherit = "mgmtsystem.audit"

    qms_process_ids = fields.Many2many(
        "qms.process",
        string="Quá trình được đánh giá",
        help="Để trống để nạp câu hỏi của mọi quá trình",
    )

    def action_load_questions(self):
        """Nạp câu hỏi từ ngân hàng vào danh mục kiểm tra, bỏ qua câu đã có."""
        for audit in self:
            if audit.state == "done":
                raise UserError(_("Cuộc đánh giá đã kết thúc, không nạp thêm câu hỏi."))
            domain = [("active", "=", True)]
            if audit.qms_process_ids:
                domain.append(("process_id", "in", audit.qms_process_ids.ids))
            questions = self.env["qms.audit.question"].search(domain)
            existing = set(audit.line_ids.mapped("question_id").ids)
            seq = max(audit.line_ids.mapped("seq") or [0])
            vals = []
            for q in questions:
                if q.id in existing:
                    continue
                seq += 1
                vals.append({
                    "audit_id": audit.id,
                    "name": q.name,
                    "clause": q.clause,
                    "process_id": q.process_id.id,
                    "evidence": q.evidence,
                    "question_id": q.id,
                    "seq": seq,
                })
            self.env["mgmtsystem.verification.line"].create(vals)
            audit.message_post(body=_("Đã nạp %s câu hỏi từ ngân hàng câu hỏi.", len(vals)))
        return True
