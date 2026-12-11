// Chụp màn hình giao diện tiếng Việt vào docs/anh. Dùng: node scripts/screenshots.js http://localhost:8069 qms
const { chromium } = require("playwright");
const fs = require("fs");
const path = require("path");

const BASE = process.argv[2] || "http://localhost:8069";
const DB = process.argv[3] || "qms";
const OUT = path.join(__dirname, "..", "docs", "anh");
fs.mkdirSync(OUT, { recursive: true });

async function rpc(page, model, method, args, kwargs = {}) {
  const r = await page.request.post(`${BASE}/web/dataset/call_kw`, {
    data: { jsonrpc: "2.0", method: "call", params: { model, method, args, kwargs: { context: { lang: "vi_VN" }, ...kwargs } } },
  });
  const j = await r.json();
  if (j.error) throw new Error(JSON.stringify(j.error.data && j.error.data.message));
  return j.result;
}

async function firstId(page, model, domain) {
  const ids = await rpc(page, model, "search", [domain], { limit: 1 });
  return ids[0];
}

(async () => {
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1440, height: 900 }, deviceScaleFactor: 2, locale: "vi-VN", timezoneId: "Asia/Ho_Chi_Minh" });
  await page.goto(`${BASE}/web/login?db=${DB}`);
  await page.fill("input[name=login]", "iso");
  await page.fill("input[name=password]", "demo");
  await Promise.all([page.waitForURL(/\/odoo/), page.click("button[type=submit]")]);

  const audit1 = await firstId(page, "mgmtsystem.audit", [["name", "like", "đợt 1"]]);
  const audit2 = await firstId(page, "mgmtsystem.audit", [["name", "like", "đợt 2"]]);
  const nc1 = await firstId(page, "mgmtsystem.nonconformity", [["name", "like", "Thước cặp"]]);
  const review = await firstId(page, "mgmtsystem.review", []);
  const obj = await firstId(page, "qms.objective", [["name", "like", "lỗi tại khách hàng"]]);
  const proc = await firstId(page, "document.page", [["name", "like", "QT-02"]]);

  const A = (x) => `${BASE}/odoo/action-${x}`;
  const shots = [
    ["01-danh-sach-KPH-kanban", A("mgmtsystem_nonconformity.open_mgmtsystem_nonconformity_list")],
    ["02-phieu-KPH-da-dong", `${A("mgmtsystem_nonconformity.open_mgmtsystem_nonconformity_list")}/${nc1}`],
    ["03-hanh-dong-kanban", A("mgmtsystem_action.open_mgmtsystem_action_list")],
    ["04-danh-gia-dot-1-danh-muc-kiem-tra", `${A("mgmtsystem_audit.open_mgmtsystem_audit_list")}/${audit1}`, "Danh mục kiểm tra"],
    ["05-danh-gia-dot-2-nap-cau-hoi", `${A("mgmtsystem_audit.open_mgmtsystem_audit_list")}/${audit2}`, "Danh mục kiểm tra"],
    ["06-ngan-hang-cau-hoi", A("qms_nha_may.qms_audit_question_action"), null, true],
    ["07-so-rui-ro-co-hoi", `${A("qms_nha_may.qms_risk_action")}?view_type=list`],
    ["08-ma-tran-rui-ro", `${A("qms_nha_may.qms_risk_action")}?view_type=pivot`],
    ["09-muc-tieu-chat-luong", A("qms_nha_may.qms_objective_action")],
    ["10-ket-qua-muc-tieu", `${A("qms_nha_may.qms_objective_action")}/${obj}`],
    ["11-bieu-do-muc-tieu", A("qms_nha_may.qms_objective_measure_action")],
    ["12-xem-xet-lanh-dao", `${A("mgmtsystem_review.open_mgmtsystem_review_list")}/${review}`, "Đầu vào ISO 9001 (9.3.2)"],
    ["13-quy-trinh-danh-gia-noi-bo", `${A("document_page_procedure.action_procedures")}/${proc}`],
  ];
  for (const [name, url, tab, expandGroups] of shots) {
    await page.goto(url);
    await page.waitForSelector(".o_action_manager .o_view_controller, .o_form_view", { timeout: 20000 });
    await page.waitForTimeout(1200);
    if (tab) await page.getByRole("tab", { name: tab }).click();
    if (expandGroups) {
      const g = page.locator(".o_group_header").first();
      if (await g.count()) await g.click();
    }
    await page.waitForTimeout(800);
    await page.screenshot({ path: path.join(OUT, `${name}.png`) });
    console.log("đã chụp", name);
  }
  await browser.close();
})().catch((e) => { console.error(e); process.exit(1); });
