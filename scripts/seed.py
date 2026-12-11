#!/usr/bin/env python3
"""Nạp dữ liệu mẫu cho nhà máy GIẢ LẬP "Công ty CP Sản xuất Mẫu".

Mọi tên người, khách hàng, nhà cung cấp, số liệu ở đây đều là bịa để minh họa,
không lấy từ doanh nghiệp thật. Chỉ chạy trên CSDL mới (sau `make reset up`).

Dùng: python3 scripts/seed.py --url http://localhost:8069 --db qms
"""
import argparse
import sys
import xmlrpc.client

P = argparse.ArgumentParser()
P.add_argument("--url", default="http://localhost:8069")
P.add_argument("--db", default="qms")
P.add_argument("--login", default="admin")
P.add_argument("--password", default="admin")
P.add_argument("--demo-password", default="demo", help="Mật khẩu cho các tài khoản mẫu")
A = P.parse_args()

common = xmlrpc.client.ServerProxy(f"{A.url}/xmlrpc/2/common")
UID = common.authenticate(A.db, A.login, A.password, {})
if not UID:
    sys.exit("Không đăng nhập được bằng tài khoản quản trị.")
M = xmlrpc.client.ServerProxy(f"{A.url}/xmlrpc/2/object", allow_none=True)
CTX = {"lang": "vi_VN", "tz": "Asia/Ho_Chi_Minh", "mail_create_nosubscribe": True, "tracking_disable": False}


def call(model, method, *args, **kw):
    kw.setdefault("context", CTX)
    return M.execute_kw(A.db, UID, A.password, model, method, list(args), kw)


def create(model, vals):
    return call(model, "create", vals)


def write(model, ids, vals):
    return call(model, "write", ids if isinstance(ids, list) else [ids], vals)


def ref(xmlid):
    module, name = xmlid.split(".")
    r = call("ir.model.data", "search_read", [("module", "=", module), ("name", "=", name)], fields=["res_id"])
    if not r:
        raise KeyError(xmlid)
    return r[0]["res_id"]


if call("ir.config_parameter", "get_param", "qms.seeded"):
    sys.exit("CSDL đã có dữ liệu mẫu (qms.seeded). Muốn nạp lại: make reset up seed")

# ---------------------------------------------------------------- công ty, người dùng
print("1/7 Công ty và người dùng...", flush=True)
company_id = call("res.company", "search", [], limit=1)[0]
write("res.company", company_id, {"name": "Công ty CP Sản xuất Mẫu (dữ liệu giả lập)", "city": "Hưng Yên"})
write("res.users", UID, {"name": "Quản trị hệ thống", "lang": "vi_VN", "tz": "Asia/Ho_Chi_Minh"})

G = {k: ref(f"mgmtsystem.group_mgmtsystem_{k}") for k in ("viewer", "user", "auditor", "user_manager", "manager")}
BASE_USER = ref("base.group_user")
write("res.users", UID, {"group_ids": [(4, G["manager"])]})

USERS = {}
for login, name, job, groups in [
    ("giamdoc", "Nguyễn Văn An", "Giám đốc nhà máy", ["manager"]),
    ("iso", "Trần Thị Bình", "Trưởng ban ISO", ["manager"]),
    ("danhgia", "Lê Văn Cường", "Đánh giá viên nội bộ", ["auditor"]),
    ("xuong", "Phạm Văn Dũng", "Quản đốc xưởng", ["user"]),
    ("kho", "Hoàng Thị Em", "Thủ kho", ["user"]),
    ("xem", "Đỗ Văn Giang", "Nhân viên (chỉ xem)", ["viewer"]),
]:
    USERS[login] = create("res.users", {
        "name": name, "login": login, "password": A.demo_password,
        "lang": "vi_VN", "tz": "Asia/Ho_Chi_Minh", "function": job,
        "group_ids": [(6, 0, [BASE_USER] + [G[g] for g in groups])],
    })

customer = create("res.partner", {"name": "Khách hàng Điện lực X (giả lập)", "is_company": True})
supplier = create("res.partner", {"name": "Nhà cung cấp Thép Y (giả lập)", "is_company": True})
own = call("res.company", "read", [company_id], fields=["partner_id"])[0]["partner_id"][0]

SYSTEM = ref("mgmtsystem_quality.system_quality")
write("mgmtsystem.system", SYSTEM, {"name": "ISO 9001:2015 – Nhà máy"})

# ---------------------------------------------------------------- tài liệu
print("2/7 Sổ tay, quy trình, hướng dẫn...", flush=True)
CAT_MANUAL = ref("document_page_quality_manual.document_page_quality_manual")
CAT_PROC = ref("document_page_procedure.document_page_group_procedure")
CAT_WI = ref("document_page_work_instruction.document_page_group_work_instructions")


def page(name, parent, body):
    return create("document.page", {
        "name": name, "parent_id": parent, "type": "content",
        "draft_name": "1.0", "draft_summary": "Ban hành lần đầu", "content": body,
    })


def sections(purpose, scope, steps, records):
    li = "".join(f"<li>{s}</li>" for s in steps)
    rec = "".join(f"<li>{r}</li>" for r in records)
    return (f"<h2>1. Mục đích</h2><p>{purpose}</p><h2>2. Phạm vi</h2><p>{scope}</p>"
            f"<h2>3. Nội dung</h2><ol>{li}</ol><h2>4. Hồ sơ</h2><ul>{rec}</ul>"
            "<p><em>Tài liệu mẫu cho nhà máy giả lập, cần sửa theo thực tế trước khi dùng.</em></p>")


page("ST-01 Sổ tay chất lượng", CAT_MANUAL,
     "<h2>1. Giới thiệu</h2><p>Công ty CP Sản xuất Mẫu sản xuất vỏ tủ điện và chi tiết cơ khí tấm.</p>"
     "<h2>2. Phạm vi hệ thống</h2><p>Sản xuất và cung cấp vỏ tủ điện, chi tiết cơ khí tấm theo bản vẽ khách hàng "
     "tại nhà máy Hưng Yên. Không áp dụng 8.3 (thiết kế) vì sản phẩm làm theo bản vẽ do khách hàng cung cấp.</p>"
     "<h2>3. Chính sách chất lượng</h2><p>Giao đúng hàng, đúng hạn; giảm lỗi mỗi năm; tuân thủ yêu cầu khách hàng và pháp luật.</p>"
     "<h2>4. Sơ đồ quá trình</h2><p>Bán hàng → Mua hàng → Sản xuất → Kiểm tra → Kho, giao hàng; "
     "hỗ trợ: Thiết bị, Nhân sự, Tài liệu; đo lường và cải tiến xuyên suốt.</p>"
     "<p><em>Nội dung mẫu, không phải văn bản tiêu chuẩn.</em></p>")

PROC = {}
for code, name, purpose, steps, records in [
    ("QT-01", "Kiểm soát thông tin dạng văn bản", "Bảo đảm tài liệu đúng phiên bản và hồ sơ được lưu giữ.",
     ["Soạn thảo, xem xét, phê duyệt", "Đánh mã, ban hành, phân phối", "Thu hồi tài liệu lỗi thời", "Lưu và hủy hồ sơ"],
     ["Danh mục tài liệu", "Bảng kiểm soát hồ sơ"]),
    ("QT-02", "Đánh giá nội bộ", "Xác định hệ thống có phù hợp và được duy trì hiệu lực.",
     ["Lập chương trình đánh giá năm", "Chọn đánh giá viên độc lập", "Nạp câu hỏi, thực hiện đánh giá",
      "Báo cáo, mở phiếu KPH", "Theo dõi đến khi đóng"], ["Chương trình đánh giá", "Báo cáo đánh giá"]),
    ("QT-03", "Kiểm soát đầu ra không phù hợp", "Tránh sử dụng hoặc giao nhầm sản phẩm lỗi.",
     ["Nhận biết và gắn nhãn", "Cách ly", "Quyết định xử lý", "Kiểm tra lại sau sửa"], ["Phiếu xử lý hàng lỗi"]),
    ("QT-04", "Sự không phù hợp và hành động khắc phục", "Loại bỏ nguyên nhân gốc để không tái diễn.",
     ["Ghi nhận KPH", "Phân tích nguyên nhân (5 Why, xương cá)", "Lập kế hoạch hành động", "Thực hiện",
      "Kiểm tra hiệu lực, đóng"], ["Phiếu KPH", "Phiếu hành động"]),
    ("QT-05", "Mua hàng và đánh giá nhà cung cấp", "Bảo đảm hàng mua đáp ứng yêu cầu.",
     ["Lựa chọn nhà cung cấp theo tiêu chí", "Lập đơn đặt hàng đủ yêu cầu", "Kiểm tra đầu vào", "Đánh giá lại hằng năm"],
     ["Danh sách nhà cung cấp được duyệt", "Phiếu đánh giá nhà cung cấp"]),
    ("QT-06", "Xem xét yêu cầu khách hàng", "Chỉ cam kết những gì đáp ứng được.",
     ["Tiếp nhận yêu cầu", "Xem xét năng lực", "Giải quyết khác biệt", "Xác nhận đơn hàng"], ["Phiếu xem xét đơn hàng"]),
    ("QT-07", "Kiểm soát sản xuất", "Sản xuất trong điều kiện được kiểm soát.",
     ["Lập kế hoạch sản xuất", "Cấp phát hướng dẫn, bản vẽ hiện hành", "Theo dõi thông số", "Nhận biết, truy vết lô"],
     ["Lệnh sản xuất", "Phiếu theo dõi thông số"]),
    ("QT-08", "Kiểm soát thiết bị đo", "Bảo đảm kết quả đo tin cậy.",
     ["Lập danh sách thiết bị đo", "Lập kế hoạch hiệu chuẩn", "Xác nhận kết quả hiệu chuẩn", "Xử lý thiết bị sai"],
     ["Danh sách thiết bị đo", "Giấy chứng nhận hiệu chuẩn"]),
    ("QT-09", "Đào tạo và năng lực", "Bảo đảm người làm việc có đủ năng lực.",
     ["Xác định yêu cầu năng lực", "Lập kế hoạch đào tạo", "Đào tạo, kèm cặp", "Đánh giá hiệu quả"],
     ["Ma trận kỹ năng", "Hồ sơ đào tạo"]),
    ("QT-10", "Quản lý rủi ro và cơ hội", "Chủ động xử lý rủi ro và tận dụng cơ hội.",
     ["Nhận diện theo quá trình", "Chấm điểm khả năng × tác động", "Lập biện pháp xử lý", "Xem lại định kỳ"],
     ["Sổ rủi ro – cơ hội"]),
]:
    PROC[code] = page(f"{code} {name}", CAT_PROC, sections(purpose, "Toàn bộ nhà máy.", steps, records))

WI = {}
for code, name, steps in [
    ("HD-01", "Vận hành máy chấn tôn CNC", ["Kiểm tra máy đầu ca", "Gọi chương trình theo mã bản vẽ", "Chấn mẫu đầu, đo kích thước",
                                           "Sản xuất hàng loạt, đo theo tần suất quy định", "Vệ sinh, ghi sổ máy cuối ca"]),
    ("HD-02", "Kiểm tra đầu vào tôn thép", ["Đối chiếu đơn hàng và chứng chỉ vật liệu", "Đo chiều dày theo kế hoạch lấy mẫu",
                                            "Kiểm tra bề mặt", "Gắn nhãn trạng thái đạt/không đạt"]),
    ("HD-03", "Kiểm tra cuối vỏ tủ điện trước xuất xưởng", ["Kiểm tra kích thước theo bản vẽ", "Kiểm tra lớp sơn bằng mẫu chuẩn",
                                                          "Kiểm tra phụ kiện, nhãn mác", "Ghi phiếu kiểm tra, ký thông qua"]),
    ("HD-04", "Đóng gói và giao hàng", ["Bọc chống trầy", "Đóng kiện theo quy cách khách hàng", "Dán nhãn mã lô", "Lập phiếu giao hàng"]),
    ("HD-05", "Kiểm tra nội bộ thước cặp", ["Vệ sinh thước", "Đo căn mẫu chuẩn ở 3 điểm", "So với sai số cho phép trong danh sách thiết bị đo",
                                            "Dán tem trạng thái, ghi hồ sơ"]),
]:
    li = "".join(f"<li>{s}</li>" for s in steps)
    WI[code] = page(f"{code} {name}", CAT_WI, f"<h2>Các bước</h2><ol>{li}</ol><p><em>Hướng dẫn mẫu.</em></p>")

# ---------------------------------------------------------------- hành động
STAGE_A = {k: ref(f"mgmtsystem_action.stage_{k}") for k in ("draft", "open", "close", "cancel")}


def action(name, kind, user, deadline, desc, prio="1"):
    return create("mgmtsystem.action", {
        "name": name, "type_action": kind, "user_id": USERS[user], "date_deadline": deadline,
        "description": f"<p>{desc}</p>", "system_id": SYSTEM, "priority": prio,
    })


# ---------------------------------------------------------------- đánh giá nội bộ
print("3/7 Đánh giá nội bộ...", flush=True)
Q = lambda code: ref(f"qms_nha_may.process_{code}")  # noqa: E731

audit1 = create("mgmtsystem.audit", {
    "name": "Đánh giá nội bộ đợt 1/2026 – toàn hệ thống",
    "date": "2026-06-15 01:30:00", "user_id": USERS["iso"], "system_id": SYSTEM,
    "auditor_user_ids": [(6, 0, [USERS["danhgia"], USERS["iso"]])],
    "auditee_user_ids": [(6, 0, [USERS["xuong"], USERS["kho"], USERS["giamdoc"]])],
    "strong_points": "<ul><li>Lãnh đạo tham gia đầy đủ, mục tiêu chất lượng có số liệu hằng tháng.</li>"
                     "<li>Truy vết lô thành phẩm về nguyên liệu trong 10 phút.</li></ul>",
    "to_improve_points": "<ul><li>Kiểm soát hạn hiệu chuẩn thiết bị đo tại xưởng.</li>"
                         "<li>Phiên bản hướng dẫn công việc tại máy.</li></ul>",
})
call("mgmtsystem.audit", "action_load_questions", [audit1])
lines = call("mgmtsystem.verification.line", "search_read", [("audit_id", "=", audit1)],
             fields=["id", "process_id", "seq"], order="seq")
# Đánh dấu phù hợp toàn bộ, trừ các câu sinh ra phát hiện
FAIL = {"thiet_bi": 1, "tai_lieu": 2, "mua_hang": 1, "nhan_su": 3}
proc_ids = {c: Q(c) for c in FAIL}
seen, ok_ids, nok_ids = {}, [], []
for ln in lines:
    pid = ln["process_id"][0] if ln["process_id"] else None
    seen[pid] = seen.get(pid, 0) + 1
    code = next((c for c, i in proc_ids.items() if i == pid), None)
    (nok_ids if code and seen[pid] == FAIL[code] else ok_ids).append(ln["id"])
# ghi theo lô: 2 lần gọi thay vì 72
write("mgmtsystem.verification.line", nok_ids, {"is_conformed": False, "comments": "Không phù hợp – xem phiếu KPH"})
write("mgmtsystem.verification.line", ok_ids, {"is_conformed": True, "comments": "Đạt"})

audit2 = create("mgmtsystem.audit", {
    "name": "Đánh giá nội bộ đợt 2/2026 – Sản xuất, Kho, Thiết bị",
    "date": "2026-12-16 01:30:00", "user_id": USERS["iso"], "system_id": SYSTEM,
    "auditor_user_ids": [(6, 0, [USERS["danhgia"]])],
    "auditee_user_ids": [(6, 0, [USERS["xuong"], USERS["kho"]])],
    "qms_process_ids": [(6, 0, [Q("san_xuat"), Q("kho"), Q("thiet_bi")])],
})
call("mgmtsystem.audit", "action_load_questions", [audit2])

# ---------------------------------------------------------------- sự không phù hợp
print("4/7 Sự không phù hợp và hành động...", flush=True)
ST = {k: ref(f"mgmtsystem_nonconformity.stage_{k}") for k in ("draft", "analysis", "pending", "open", "done", "cancel")}
ORI = {k: ref(f"mgmtsystem_nonconformity.nc_origin_{k}") for k in ("internal_audit", "external_client", "qc", "process")}
SEV = {k: ref(f"mgmtsystem_nonconformity.nonconformity_severity_{k}") for k in ("maj", "min")}
CAU = {k: ref(f"mgmtsystem_nonconformity.{k}") for k in ("procedure_not_respected", "instruction_not_respected",
                                                          "information_not_available", "technical_failure", "bad_partner_relation")}


def nc(name, desc, origin, sev, proc, cause=None, analysis=None, partner=None, resp="iso", mgr="giamdoc"):
    vals = {
        "name": name, "description": desc, "partner_id": partner or own, "system_id": SYSTEM,
        "origin_ids": [(6, 0, [ORI[origin]])], "severity_id": SEV[sev],
        "procedure_ids": [(6, 0, proc)], "responsible_user_id": USERS[resp], "manager_user_id": USERS[mgr],
        "user_id": USERS["iso"],
    }
    if cause:
        vals["cause_ids"] = [(6, 0, [CAU[c] for c in cause])]
    if analysis:
        vals["analysis"] = analysis
    return create("mgmtsystem.nonconformity", vals)


def nc_to(ncid, stage, actions=(), plan=None, evaluation=None, close_actions=False):
    if actions:
        write("mgmtsystem.nonconformity", ncid, {"action_ids": [(6, 0, list(actions))]})
    vals = {}
    if plan:
        vals["action_comments"] = plan
    if evaluation:
        vals["evaluation_comments"] = evaluation
    if stage in ("open", "done"):
        write("mgmtsystem.nonconformity", ncid, dict(vals, stage_id=ST["open"]))
        vals = {}
    if close_actions:
        write("mgmtsystem.action", list(actions), {"stage_id": STAGE_A["close"]})
    write("mgmtsystem.nonconformity", ncid, dict(vals, stage_id=ST[stage]))


n1 = nc("Thước cặp tại kiểm tra cuối quá hạn hiệu chuẩn",
        "Thước cặp mã TC-07 dùng để thông qua vỏ tủ có tem hiệu chuẩn hết hạn từ 02/2026.", "internal_audit", "maj",
        [PROC["QT-08"]], ["procedure_not_respected"],
        "5 Why: danh sách thiết bị đo không có cột cảnh báo hạn; người phụ trách nghỉ việc chưa bàn giao.", resp="xuong")
a1 = action("Hiệu chuẩn lại TC-07, đánh giá lại các lô đã thông qua", "correction", "xuong", "2026-06-25",
            "Gửi hiệu chuẩn, xem lại kết quả đo 4 tháng gần nhất.")
a2 = action("Thêm cảnh báo hạn hiệu chuẩn vào danh sách thiết bị đo", "prevention", "iso", "2026-07-15",
            "Thêm cột ngày đến hạn và lọc cảnh báo trước 30 ngày.")
nc_to(n1, "done", [a1, a2], plan="Hiệu chuẩn ngay, rà lô bị ảnh hưởng, sửa danh sách thiết bị đo.",
      evaluation="Kiểm tra 09/2026: 100% thiết bị đo còn hạn. Hành động có hiệu lực.", close_actions=True)
call("mgmtsystem.audit", "write", [audit1], {"nonconformity_ids": [(4, n1)]})

n2 = nc("Hướng dẫn tại máy chấn là phiên bản cũ",
        "Tại máy chấn số 2 đang dùng HD-01 lần ban hành 1, bản hiện hành là lần 2.", "internal_audit", "min",
        [PROC["QT-01"], WI["HD-01"]], ["information_not_available"], "Không có bước thu hồi bản cũ khi phát hành bản mới.")
a3 = action("Thu hồi bản cũ, bổ sung bước thu hồi vào QT-01", "correction", "iso", "2026-06-30", "Thu hồi và cập nhật QT-01.")
nc_to(n2, "done", [a3], plan="Thu hồi bản cũ tại xưởng; sửa QT-01.",
      evaluation="Kiểm tra ngẫu nhiên 5 vị trí: đúng phiên bản.", close_actions=True)

n3 = nc("Chưa đánh giá lại nhà cung cấp năm 2026",
        "3/8 nhà cung cấp chính chưa có phiếu đánh giá lại năm 2026.", "internal_audit", "min",
        [PROC["QT-05"]], ["procedure_not_respected"], "Chưa có lịch đánh giá lại trong kế hoạch năm.",
        partner=supplier, resp="kho")
a4 = action("Đánh giá lại 3 nhà cung cấp còn thiếu", "correction", "kho", "2026-12-31", "Hoàn thành phiếu đánh giá.")
a5 = action("Đưa lịch đánh giá nhà cung cấp vào kế hoạch năm", "prevention", "iso", "2027-01-15", "Cập nhật kế hoạch 2027.")
nc_to(n3, "open", [a4, a5], plan="Đánh giá bù trong tháng 12, cập nhật kế hoạch năm sau.")

n4 = nc("Khiếu nại: vỏ tủ bong sơn sau 2 tháng lắp đặt",
        "Khách hàng phản ánh 4 vỏ tủ lô 2026-09-14 bong sơn ở cạnh cửa.", "external_client", "maj",
        [PROC["QT-07"]], partner=customer, resp="xuong")
nc_to(n4, "analysis")

n5 = nc("Hàng lỗi tại QC không có nhãn cách ly",
        "Khu vực cuối chuyền có 12 chi tiết lỗi đặt lẫn với hàng chờ kiểm, không có nhãn.", "qc", "min",
        [PROC["QT-03"]], ["instruction_not_respected"], "Thiếu giá để hàng lỗi riêng; công nhân mới chưa được hướng dẫn.",
        resp="xuong")
a6 = action("Bố trí giá hàng lỗi sơn đỏ, có nhãn", "correction", "xuong", "2026-12-20", "Lắp giá và nhãn.")
nc_to(n5, "pending", [a6])

n6 = nc("Hồ sơ đào tạo công nhân mới thiếu đánh giá hiệu quả",
        "5/5 hồ sơ công nhân mới quý 2 không có phiếu đánh giá sau đào tạo.", "internal_audit", "min",
        [PROC["QT-09"]], ["procedure_not_respected"], "Mẫu phiếu chưa đưa vào bộ hồ sơ nhân viên mới.")
a7 = action("Đánh giá tay nghề bù cho 5 công nhân", "correction", "xuong", "2026-12-25", "Kiểm tra tay nghề tại máy.")
nc_to(n6, "open", [a7], plan="Đánh giá bù và bổ sung mẫu phiếu vào bộ hồ sơ.")
call("mgmtsystem.audit", "write", [audit1], {"nonconformity_ids": [(4, n2), (4, n3), (4, n6)]})

n7 = nc("Lô vỏ tủ sai kích thước do bản vẽ chưa cập nhật",
        "20 vỏ tủ lô 2026-11-28 sai vị trí lỗ bắt khóa so với bản vẽ khách hàng sửa đổi B.", "process", "maj",
        [PROC["QT-06"], PROC["QT-07"]], partner=customer, resp="xuong")

n8 = nc("Phiếu trùng – hủy", "Phiếu mở trùng với KPH lô 2026-11-28.", "process", "min", [], resp="iso")
nc_to(n8, "cancel")

# cải tiến (cơ hội) gắn với đánh giá
a8 = action("Gắn mã QR lên vỏ tủ để truy vết nhanh", "improvement", "xuong", "2027-03-31", "Thử nghiệm trên 1 dòng sản phẩm.", "0")
a9 = action("Chuẩn hóa giá đỡ khuôn chấn (5S)", "improvement", "xuong", "2027-02-28", "Giảm thời gian thay khuôn.", "0")
a10 = action("Cấp lại mẫu phiếu kiểm tra cuối có ô chữ ký thông qua", "immediate", "iso", "2026-12-15", "In và phát cho QC.")
call("mgmtsystem.audit", "write", [audit1], {"imp_opp_ids": [(6, 0, [a8, a9])]})
call("mgmtsystem.audit", "button_close", [audit1])
write("mgmtsystem.action", [a8], {"stage_id": STAGE_A["open"]})

# ---------------------------------------------------------------- rủi ro và cơ hội
print("5/7 Rủi ro và cơ hội...", flush=True)
PR = {i: ref(f"qms_nha_may.prob_{i}") for i in range(1, 6)}
SV = {i: ref(f"qms_nha_may.sev_{i}") for i in range(1, 6)}
RISKS = [
    ("risk", "mua_hang", "Phụ thuộc một nhà cung cấp tôn mạ kẽm", "Giá thép biến động, nguồn cung hạn chế", 4, 4,
     "Tìm thêm 1 nhà cung cấp dự phòng; giữ tồn kho an toàn 2 tuần", "treating", "kho", [a4]),
    ("risk", "san_xuat", "Bong sơn do xử lý bề mặt không đủ", "Khiếu nại khách hàng 09/2026", 3, 5,
     "Kiểm soát nồng độ bể tẩy dầu mỗi ca; kiểm tra bám dính lô đầu", "treating", "xuong", []),
    ("risk", "ban_hang", "Khách hàng đổi bản vẽ không thông báo đầy đủ", "Lô sai kích thước 11/2026", 3, 4,
     "Xác nhận phiên bản bản vẽ khi nhận đơn; lưu email xác nhận", "open", "iso", []),
    ("risk", "thiet_bi", "Máy chấn CNC hỏng đột xuất, dừng sản xuất", "Máy đã dùng 9 năm", 2, 4,
     "Bảo trì phòng ngừa hằng tháng; dự phòng linh kiện thủy lực", "controlled", "xuong", []),
    ("risk", "thiet_bi", "Thiết bị đo quá hạn hiệu chuẩn", "Phát hiện đánh giá nội bộ 06/2026", 2, 4,
     "Cảnh báo trước 30 ngày trong danh sách thiết bị đo", "controlled", "iso", [a2]),
    ("risk", "nhan_su", "Công nhân lành nghề nghỉ việc", "Cạnh tranh lao động khu công nghiệp", 3, 3,
     "Ma trận kỹ năng, đào tạo người thay thế cho vị trí then chốt", "open", "giamdoc", []),
    ("risk", "kho", "Trầy xước vỏ tủ khi vận chuyển", "Đường giao hàng xa", 3, 2,
     "Quy cách đóng gói có góc bảo vệ", "controlled", "kho", []),
    ("risk", "tai_lieu", "Mất dữ liệu hồ sơ điện tử", "Máy chủ đặt tại văn phòng xưởng", 1, 5,
     "Sao lưu hằng ngày lên đám mây; thử khôi phục mỗi quý", "open", "iso", []),
    ("risk", "lanh_dao", "Yêu cầu pháp luật mới về an toàn sản phẩm chưa được cập nhật", "Thay đổi văn bản pháp luật", 2, 3,
     "Phân công người theo dõi văn bản mới hằng tháng", "open", "iso", []),
    ("opportunity", "ban_hang", "Mở rộng sang vỏ tủ cho trạm sạc xe điện", "Nhu cầu thị trường tăng", 3, 4,
     "Lấy mẫu thử với 2 khách hàng tiềm năng", "open", "giamdoc", []),
    ("opportunity", "san_xuat", "Tự động hóa khâu sơn tĩnh điện", "Giảm lỗi sơn, giảm phụ thuộc tay nghề", 2, 4,
     "Lập dự án đầu tư năm 2027", "open", "giamdoc", [a9]),
    ("risk", "kiem_tra", "Hàng lỗi giao nhầm cho khách", "Phát hiện hàng lỗi không có nhãn 12/2026", 2, 5,
     "Giá hàng lỗi riêng, nhãn đỏ, kiểm tra chéo trước khi xuất", "treating", "xuong", [a6]),
]
RISK_IDS = []
for kind, proc, name, ctx, p, s, treat, state, user, acts in RISKS:
    RISK_IDS.append(create("qms.risk", {
        "kind": kind, "process_id": Q(proc), "name": name, "context_issue": ctx,
        "probability_id": PR[p], "severity_id": SV[s], "treatment": treat, "state": state,
        "user_id": USERS[user], "review_date": "2027-03-31", "system_id": SYSTEM,
        "action_ids": [(6, 0, acts)],
    }))

# ---------------------------------------------------------------- mục tiêu chất lượng
print("6/7 Mục tiêu chất lượng...", flush=True)
OBJ = [
    ("Tỷ lệ giao hàng đúng hạn", "Số đơn giao đúng hạn / tổng đơn", "%", "gte", 95, "ban_hang", "giamdoc",
     [93, 94, 96, 95, 97, 96, 95, 92, 96, 97, 98]),
    ("Tỷ lệ lỗi tại khách hàng", "Số sản phẩm bị trả lại / tổng giao", "ppm", "lte", 500, "kiem_tra", "xuong",
     [620, 580, 450, 470, 400, 380, 390, 410, 900, 430, 350]),
    ("Tỷ lệ lỗi nội bộ cuối chuyền", "Số chi tiết lỗi / tổng sản xuất", "%", "lte", 2, "san_xuat", "xuong",
     [2.6, 2.4, 2.1, 1.9, 1.8, 2.0, 1.7, 1.6, 1.9, 1.5, 1.4]),
    ("Khiếu nại khách hàng được phản hồi trong 48 giờ", "Số khiếu nại phản hồi đúng hạn / tổng", "%", "gte", 100, "ban_hang", "iso",
     [100, 100, 100, 100, 100, 100, 100, 100, 50, 100, 100]),
    ("Thiết bị đo còn hạn hiệu chuẩn", "Số thiết bị còn hạn / tổng", "%", "gte", 100, "thiet_bi", "iso",
     [96, 96, 96, 97, 97, 92, 100, 100, 100, 100, 100]),
    ("Kế hoạch đào tạo hoàn thành", "Số khóa đã đào tạo / kế hoạch lũy kế", "%", "gte", 90, "nhan_su", "giamdoc",
     [100, 80, 85, 88, 90, 75, 80, 85, 92, 93, 86]),
]
OBJ_IDS = []
for name, metric, unit, direction, target, proc, user, values in OBJ:
    OBJ_IDS.append(create("qms.objective", {
        "name": name, "metric": metric, "unit": unit, "direction": direction, "target": target,
        "frequency": "month", "year": 2026, "process_id": Q(proc), "user_id": USERS[user],
        "plan": "Theo dõi hằng tháng trong họp giao ban; nếu 2 tháng liền không đạt thì mở phiếu KPH.",
        "measure_ids": [(0, 0, {"period": f"2026-{m:02d}-01", "value": v}) for m, v in enumerate(values, 1)],
    }))

# ---------------------------------------------------------------- xem xét của lãnh đạo
print("7/7 Xem xét của lãnh đạo...", flush=True)
review = create("mgmtsystem.review", {
    "name": "Xem xét của lãnh đạo năm 2026", "date": "2026-12-10 02:00:00", "system_id": SYSTEM,
    "user_ids": [(6, 0, [USERS["giamdoc"], USERS["iso"], USERS["xuong"], USERS["kho"]])],
    "policy": "<p>Chính sách chất lượng vẫn phù hợp, giữ nguyên.</p>",
    "changes": "<p>Bắt đầu sản xuất vỏ tủ trạm sạc thử nghiệm; 1 quản đốc mới.</p>",
    "qms_audit_ids": [(6, 0, [audit1, audit2])],
    "qms_objective_ids": [(6, 0, OBJ_IDS)],
    "qms_risk_ids": [(6, 0, RISK_IDS[:3] + RISK_IDS[9:10])],
    "line_ids": [
        (0, 0, {"name": "KPH bong sơn – khách hàng Điện lực X", "type": "nonconformity", "nonconformity_id": n4,
                "decision": "Đầu tư thiết bị đo bám dính; báo cáo nguyên nhân trước 31/12."}),
        (0, 0, {"name": "KPH nhà cung cấp chưa đánh giá lại", "type": "nonconformity", "nonconformity_id": n3,
                "decision": "Hoàn thành trong tháng 12."}),
        (0, 0, {"name": "Cơ hội gắn mã QR truy vết", "type": "action", "action_id": a8,
                "decision": "Duyệt ngân sách thử nghiệm quý 1/2027."}),
        (0, 0, {"name": "Chuẩn hóa giá đỡ khuôn (5S)", "type": "action", "action_id": a9, "decision": "Giao quản đốc xưởng."}),
    ],
    "conclusion": "<p>Hệ thống phù hợp và có hiệu lực. Ưu tiên 2027: giảm lỗi sơn, đa dạng nguồn cung thép.</p>",
})

call("ir.config_parameter", "set_param", "qms.seeded", "1")
print(f"Đã nạp: {len(USERS)} người dùng, 1 sổ tay, {len(PROC)} quy trình, {len(WI)} hướng dẫn, 2 cuộc đánh giá "
      f"({len(lines)} câu hỏi ở đợt 1), 8 phiếu KPH, 10 hành động, {len(RISK_IDS)} rủi ro – cơ hội, "
      f"{len(OBJ_IDS)} mục tiêu, 1 xem xét của lãnh đạo.")
