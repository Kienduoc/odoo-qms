#!/usr/bin/env python3
"""Kiểm thử nghiệm thu theo chuẩn đầu ra trong docs/*Ke_hoach_trien_khai_Odoo_QMS.md.

Chạy sau `make up seed`. Mỗi kiểm tra in ĐẠT/KHÔNG ĐẠT; mã thoát 1 nếu có mục không đạt.
Bản ghi tạo ra khi kiểm thử luồng nghiệp vụ được xóa lại ở cuối.
"""
import argparse
import re
import subprocess
import sys
import xmlrpc.client

P = argparse.ArgumentParser()
P.add_argument("--url", default="http://localhost:8069")
P.add_argument("--db", default="qms")
P.add_argument("--password", default="admin")
P.add_argument("--demo-password", default="demo")
A = P.parse_args()

COMMON = xmlrpc.client.ServerProxy(f"{A.url}/xmlrpc/2/common")
OBJ = xmlrpc.client.ServerProxy(f"{A.url}/xmlrpc/2/object", allow_none=True)
RESULTS = []


class As:
    def __init__(self, login, pwd):
        self.uid = COMMON.authenticate(A.db, login, pwd, {})
        assert self.uid, f"không đăng nhập được: {login}"
        self.pwd = pwd

    def __call__(self, model, method, *args, lang="vi_VN", **kw):
        kw.setdefault("context", {"lang": lang})
        return OBJ.execute_kw(A.db, self.uid, self.pwd, model, method, list(args), kw)


admin = As("admin", A.password)


def check(code, label, ok, detail=""):
    RESULTS.append(ok)
    print(f"[{'ĐẠT' if ok else 'KHÔNG ĐẠT'}] {code} {label}" + (f" – {detail}" if detail else ""))


def denied(fn):
    try:
        fn()
    except xmlrpc.client.Fault as e:
        return "AccessError" in e.faultString or "không được phép" in e.faultString or "not allowed" in e.faultString
    return False


def ref(xmlid):
    mod, name = xmlid.split(".")
    return admin("ir.model.data", "search_read", [("module", "=", mod), ("name", "=", name)], fields=["res_id"])[0]["res_id"]


# ---- 2. Module cài đủ, không lỗi
NEED = ["mgmtsystem", "mgmtsystem_action", "mgmtsystem_nonconformity", "mgmtsystem_audit", "mgmtsystem_review",
        "mgmtsystem_manual", "mgmtsystem_quality", "mgmtsystem_risk", "document_page", "document_page_procedure",
        "document_page_work_instruction", "document_page_quality_manual", "qms_nha_may"]
mods = admin("ir.module.module", "search_read", [("name", "in", NEED)], fields=["name", "state"])
bad = [m["name"] for m in mods if m["state"] != "installed"] + sorted(set(NEED) - {m["name"] for m in mods})
check("TC2", "Cài đủ module", not bad, f"{len(NEED) - len(bad)}/{len(NEED)} đã cài" + (f"; thiếu {bad}" if bad else ""))

# ---- 3. Tiếng Việt
root = ref("mgmtsystem.menu_mgmtsystem_root")
menus_vi = admin("ir.ui.menu", "search_read", [("id", "child_of", root)], fields=["id", "name"])
menus_en = {m["id"]: m["name"] for m in admin("ir.ui.menu", "search_read", [("id", "child_of", root)], fields=["id", "name"], lang="en_US")}
untrans_menu = [m["name"] for m in menus_vi if m["name"] == menus_en[m["id"]] and re.search(r"[a-zA-Z]{3}", m["name"])
                and not re.search(r"[àáảãạăâđèéêìíòóôơùúưỳýộệắấầềếểễốồổỗớờởỡợứừửữựẩẫậặẳẵằ]", m["name"].lower())]
check("TC3a", "Menu quản lý chất lượng bằng tiếng Việt", not untrans_menu,
      f"{len(menus_vi) - len(untrans_menu)}/{len(menus_vi)} menu" + (f"; chưa dịch: {untrans_menu}" if untrans_menu else ""))

MODELS = ["mgmtsystem.nonconformity", "mgmtsystem.action", "mgmtsystem.audit", "mgmtsystem.verification.line",
          "mgmtsystem.review", "mgmtsystem.review.line", "mgmtsystem.system", "document.page", "qms.risk", "qms.objective"]
SKIP = {"id", "create_uid", "create_date", "write_uid", "write_date", "display_name", "__last_update"}
fv = admin("ir.model.fields", "search_read", [("model", "in", MODELS)], fields=["id", "name", "field_description"])
fe = {f["id"]: f["field_description"] for f in admin("ir.model.fields", "search_read", [("model", "in", MODELS)],
                                                       fields=["id", "field_description"], lang="en_US")}
# chỉ tính nhãn của chính các module QMS (bỏ trường kế thừa từ mail/base như Người theo dõi, Tin nhắn…)
own = [f for f in fv if f["name"] not in SKIP and not f["name"].startswith(("message_", "activity_", "website_", "rating_", "has_message"))]
same = [f"{f['name']}={f['field_description']}" for f in own if f["field_description"] == fe[f["id"]]
        and re.fullmatch(r"[A-Za-z0-9 ()/'.,-]+", f["field_description"] or "")]
pct = 100 * (len(own) - len(same)) / len(own)
check("TC3b", "Nhãn trường đã dịch ≥ 95%", pct >= 95, f"{pct:.1f}% ({len(own) - len(same)}/{len(own)})"
      + (f"; còn tiếng Anh: {same[:8]}" if same else ""))

# ---- 7. Ngân hàng câu hỏi
qs = admin("qms.audit.question", "search_read", [], fields=["clause", "process_id", "evidence", "name"])
procs = admin("qms.process", "search_read", [], fields=["id", "name"])
per_proc = {p["id"]: 0 for p in procs}
for q in qs:
    per_proc[q["process_id"][0]] += 1
clauses = {int(q["clause"].split(".")[0]) for q in qs if q["clause"]}
incomplete = [q["name"][:40] for q in qs if not (q["clause"] and q["evidence"] and q["process_id"])]
check("TC7", "Ngân hàng câu hỏi ≥ 60, phủ điều 4–10 và 10 quá trình",
      len(qs) >= 60 and set(range(4, 11)) <= clauses and len(procs) >= 10 and min(per_proc.values()) > 0 and not incomplete,
      f"{len(qs)} câu, điều khoản {sorted(clauses)}, {len(procs)} quá trình, ít nhất {min(per_proc.values())} câu/quá trình"
      + (f"; thiếu thông tin: {incomplete}" if incomplete else ""))

# ---- 8. Dữ liệu mẫu
cnt = lambda m, d=(): admin(m, "search_count", list(d))  # noqa: E731
manual_cat = ref("document_page_quality_manual.document_page_quality_manual")
proc_cat = ref("document_page_procedure.document_page_group_procedure")
wi_cat = ref("document_page_work_instruction.document_page_group_work_instructions")
nc_states = {r["state"] for r in admin("mgmtsystem.nonconformity", "search_read", [], fields=["state"])}
counts = {
    "sổ tay": (cnt("document.page", [("parent_id", "=", manual_cat)]), 1),
    "quy trình": (cnt("document.page", [("parent_id", "=", proc_cat)]), 8),
    "hướng dẫn": (cnt("document.page", [("parent_id", "=", wi_cat)]), 4),
    "đánh giá": (cnt("mgmtsystem.audit"), 2),
    "KPH": (cnt("mgmtsystem.nonconformity"), 6),
    "trạng thái KPH": (len(nc_states), 4),
    "hành động": (cnt("mgmtsystem.action"), 8),
    "xem xét lãnh đạo": (cnt("mgmtsystem.review"), 1),
    "rủi ro – cơ hội": (cnt("qms.risk"), 10),
    "mục tiêu": (cnt("qms.objective"), 5),
}
short = {k: v for k, v in counts.items() if v[0] < v[1]}
check("TC8", "Dữ liệu mẫu đủ số lượng", not short, ", ".join(f"{k} {v[0]}/{v[1]}" for k, v in counts.items()))

# ---- 5. Xem xét của lãnh đạo có liên kết
rv = admin("mgmtsystem.review", "search_read", [], fields=["line_ids", "qms_audit_ids", "qms_objective_ids", "qms_risk_ids"], limit=1)[0]
lines = admin("mgmtsystem.review.line", "read", rv["line_ids"], fields=["type", "action_id", "nonconformity_id"])
has_nc = any(l["nonconformity_id"] for l in lines)
has_ac = any(l["action_id"] for l in lines)
check("TC5", "Xem xét lãnh đạo liên kết KPH, hành động, đánh giá, mục tiêu, rủi ro",
      bool(has_nc and has_ac and rv["qms_audit_ids"] and rv["qms_objective_ids"] and rv["qms_risk_ids"]),
      f"{len(lines)} dòng, {len(rv['qms_audit_ids'])} đánh giá, {len(rv['qms_objective_ids'])} mục tiêu, {len(rv['qms_risk_ids'])} rủi ro")

# ---- 4. Luồng đánh giá → KPH → hành động → đóng (bằng tài khoản theo vai trò)
auditor, user, viewer = As("danhgia", A.demo_password), As("xuong", A.demo_password), As("xem", A.demo_password)
iso = As("iso", A.demo_password)
created = {"mgmtsystem.audit": [], "mgmtsystem.nonconformity": [], "mgmtsystem.action": []}
flow_ok, detail = False, ""
try:
    p_sx = ref("qms_nha_may.process_san_xuat")
    au = iso("mgmtsystem.audit", "create", {"name": "[KIỂM THỬ] Đánh giá luồng", "date": "2026-12-11 02:00:00",
                                            "user_id": iso.uid, "auditor_user_ids": [(6, 0, [auditor.uid])],
                                            "qms_process_ids": [(6, 0, [p_sx])]})
    created["mgmtsystem.audit"].append(au)
    auditor("mgmtsystem.audit", "action_load_questions", [au])
    auditor("mgmtsystem.audit", "action_load_questions", [au])  # lần 2 không được nhân đôi
    ln = auditor("mgmtsystem.verification.line", "search_read", [("audit_id", "=", au)], fields=["id"])
    n_expected = cnt("qms.audit.question", [("process_id", "=", p_sx)])
    assert len(ln) == n_expected, f"nạp {len(ln)} câu, mong đợi {n_expected}"
    auditor("mgmtsystem.verification.line", "write", [ln[0]["id"]], {"is_conformed": False, "comments": "Không đạt"})
    partner = admin("res.users", "read", [user.uid], fields=["partner_id"])[0]["partner_id"][0]
    nc = user("mgmtsystem.nonconformity", "create", {"name": "[KIỂM THỬ] KPH", "description": "Kiểm thử",
                                                     "partner_id": partner, "responsible_user_id": user.uid,
                                                     "manager_user_id": iso.uid})
    created["mgmtsystem.nonconformity"].append(nc)
    ac = user("mgmtsystem.action", "create", {"name": "[KIỂM THỬ] Hành động", "type_action": "correction",
                                              "user_id": user.uid})
    created["mgmtsystem.action"].append(ac)
    auditor("mgmtsystem.audit", "write", [au], {"nonconformity_ids": [(4, nc)]})
    stage = lambda s: ref(f"mgmtsystem_nonconformity.stage_{s}")  # noqa: E731
    # Chặn đúng: chưa có kế hoạch thì không được chuyển "Đang thực hiện"
    blocked = False
    try:
        user("mgmtsystem.nonconformity", "write", [nc], {"action_ids": [(6, 0, [ac])], "stage_id": stage("open")})
    except xmlrpc.client.Fault:
        blocked = True
    assert blocked, "không chặn chuyển trạng thái khi thiếu kế hoạch hành động"
    user("mgmtsystem.nonconformity", "write", [nc], {"action_ids": [(6, 0, [ac])], "action_comments": "Kế hoạch",
                                                     "stage_id": stage("open")})
    st = admin("mgmtsystem.action", "read", [ac], fields=["stage_id"])[0]["stage_id"][0]
    assert st == ref("mgmtsystem_action.stage_open"), "hành động không tự mở khi KPH chuyển Đang thực hiện"
    user("mgmtsystem.action", "write", [ac], {"stage_id": ref("mgmtsystem_action.stage_close")})
    user("mgmtsystem.nonconformity", "write", [nc], {"evaluation_comments": "Có hiệu lực", "stage_id": stage("done")})
    r = admin("mgmtsystem.nonconformity", "read", [nc], fields=["state", "closing_date"])[0]
    assert r["state"] == "done" and r["closing_date"], "KPH không đóng"
    iso("mgmtsystem.audit", "button_close", [au])
    assert admin("mgmtsystem.audit", "read", [au], fields=["state"])[0]["state"] == "done"
    blocked = False
    try:
        auditor("mgmtsystem.audit", "action_load_questions", [au])
    except xmlrpc.client.Fault:
        blocked = True
    assert blocked, "vẫn nạp được câu hỏi sau khi đóng đánh giá"
    flow_ok, detail = True, f"nạp {len(ln)} câu (không nhân đôi), KPH đóng, hành động tự mở rồi đóng, đánh giá đóng"
except (AssertionError, xmlrpc.client.Fault) as e:
    detail = str(e)[:300]
check("TC4", "Luồng đánh giá → KPH → hành động → đóng", flow_ok, detail)

# ---- 6. Phân quyền
nc_any = admin("mgmtsystem.nonconformity", "search", [], limit=1)
risk_any = admin("qms.risk", "search", [], limit=1)
ac_any = admin("mgmtsystem.action", "search", [], limit=1)
perm = {
    "Người xem đọc được KPH": not denied(lambda: viewer("mgmtsystem.nonconformity", "read", nc_any, fields=["name"])) and
                              bool(viewer("mgmtsystem.nonconformity", "read", nc_any, fields=["name"])),
    "Người xem KHÔNG sửa được KPH": denied(lambda: viewer("mgmtsystem.nonconformity", "write", nc_any, {"name": "x"})),
    "Người xem KHÔNG tạo được rủi ro": denied(lambda: viewer("qms.risk", "create", {"name": "x", "probability_id": ref("qms_nha_may.prob_1"),
                                                                                   "severity_id": ref("qms_nha_may.sev_1")})),
    "Người dùng sửa được rủi ro": not denied(lambda: user("qms.risk", "write", risk_any, {"review_date": "2027-03-31"})),
    "Người dùng KHÔNG xóa được KPH": denied(lambda: user("mgmtsystem.nonconformity", "unlink", nc_any)),
    "Người dùng KHÔNG xóa được hành động": denied(lambda: user("mgmtsystem.action", "unlink", ac_any)),
    "Người dùng KHÔNG xóa được rủi ro": denied(lambda: user("qms.risk", "unlink", risk_any)),
    "Người xem đọc được quy trình": not denied(lambda: viewer("document.page", "search_read", [("parent_id", "=", proc_cat)], fields=["name"], limit=1)),
    "Người dùng KHÔNG sửa được quy trình": denied(lambda: user("document.page", "write", admin("document.page", "search", [("parent_id", "=", proc_cat)], limit=1), {"name": "x"})),
    "Ban ISO sửa được quy trình": not denied(lambda: iso("document.page", "write", admin("document.page", "search", [("parent_id", "=", proc_cat)], limit=1), {"draft_summary": "Rà soát"})),
    "Người dùng KHÔNG sửa được ngân hàng câu hỏi": denied(lambda: user("qms.audit.question", "write", [qs and admin("qms.audit.question", "search", [], limit=1)[0]], {"clause": "x"})),
}
fail = [k for k, v in perm.items() if not v]
check("TC6", "Phân quyền theo vai trò", not fail, f"{len(perm) - len(fail)}/{len(perm)} quy tắc" + (f"; sai: {fail}" if fail else ""))

# ---- dọn dữ liệu kiểm thử
# OCA không cho ai xóa KPH/hành động/đánh giá qua giao diện (giữ truy vết), nên dọn thẳng trong CSDL,
# chỉ các bản ghi mang nhãn [KIỂM THỬ] do script này tạo.
SQL = """
DELETE FROM mail_message WHERE model IN ('mgmtsystem.audit','mgmtsystem.nonconformity','mgmtsystem.action')
  AND res_id IN (SELECT id FROM mgmtsystem_audit WHERE name LIKE '[KIỂM THỬ]%%'
                 UNION SELECT id FROM mgmtsystem_nonconformity WHERE name LIKE '[KIỂM THỬ]%%'
                 UNION SELECT id FROM mgmtsystem_action WHERE name LIKE '[KIỂM THỬ]%%');
DELETE FROM mgmtsystem_nonconformity WHERE name LIKE '[KIỂM THỬ]%%';
DELETE FROM mgmtsystem_action WHERE name LIKE '[KIỂM THỬ]%%';
DELETE FROM mgmtsystem_audit WHERE name LIKE '[KIỂM THỬ]%%';
""".replace("%%", "%")
r = subprocess.run(["docker", "compose", "exec", "-T", "db", "psql", "-q", "-v", "ON_ERROR_STOP=1", "-U", "odoo", "-d", A.db],
                   input=SQL, text=True, capture_output=True)
print("  Đã dọn bản ghi kiểm thử." if r.returncode == 0 else f"  (không dọn được bản ghi kiểm thử: {r.stderr.strip()[:200]})")

print(f"\nKết quả: {sum(RESULTS)}/{len(RESULTS)} mục đạt")
sys.exit(0 if all(RESULTS) else 1)
