# Hệ thống ISO 9001 và đánh giá nội bộ cho nhà máy (Odoo 19 + OCA)

Bản mẫu thử, chạy bằng Docker. Gồm Odoo 19 Community, các module quản lý chất lượng của cộng đồng OCA (management-system, knowledge) và module riêng `qms_nha_may`. Module riêng bổ sung những phần OCA còn thiếu cho một nhà máy: ngân hàng câu hỏi đánh giá nội bộ, sổ rủi ro – cơ hội, mục tiêu chất lượng có số liệu theo kỳ, và liên kết các đầu vào này vào biên bản xem xét của lãnh đạo. Toàn bộ giao diện là tiếng Việt.

Dữ liệu mẫu là của một nhà máy giả lập tên "Công ty CP Sản xuất Mẫu". Không có dữ liệu thật của khách hàng hay doanh nghiệp nào.

## Chạy nhanh

Máy cần có Docker (kèm docker compose), git, make, python3. Lệnh `make shots` cần thêm Node.js và Playwright.

```
make up      # tải module OCA theo commit đã ghim, tạo CSDL, cài module, bật tiếng Việt, chạy máy chủ
make seed    # nạp dữ liệu nhà máy giả lập (chỉ chạy một lần trên CSDL mới)
make test    # kiểm thử nghiệm thu, in ĐẠT/KHÔNG ĐẠT cho từng tiêu chí
```

Trên **Windows** không cần bash hay make. Cài Docker Desktop, Git và Python, mở PowerShell trong thư mục `odoo-qms` rồi chạy:

```
powershell -ExecutionPolicy Bypass -File .\khoi_dong.ps1
```

Sau đó mở http://localhost:8069. Các tài khoản mẫu đều dùng mật khẩu `demo`. Tài khoản quản trị là `admin` / `admin`.

| Đăng nhập | Vai trò | Quyền chính |
|---|---|---|
| `giamdoc`, `iso` | Quản lý hệ thống | Toàn quyền nghiệp vụ, soạn và ban hành tài liệu, cấu hình ngân hàng câu hỏi |
| `danhgia` | Đánh giá viên | Lập danh mục kiểm tra, nạp câu hỏi, ghi kết quả đánh giá |
| `xuong`, `kho` | Người thực hiện | Tạo và cập nhật KPH, hành động, rủi ro, số liệu mục tiêu; không xóa được |
| `xem` | Người xem | Chỉ đọc |

Phải đổi toàn bộ mật khẩu mặc định trước khi dùng thật: mật khẩu quản trị trong `config/odoo.conf` (`admin_passwd`), mật khẩu CSDL (biến `DB_PASSWORD`), tài khoản `admin` và các tài khoản mẫu.

## Lệnh khác

`make update` cập nhật module sau khi sửa mã hoặc bản dịch. `make backup` sao lưu CSDL và tệp đính kèm vào `backups/`. `make shots` chụp lại ảnh giao diện vào `docs/anh/`. `make stop` dừng máy chủ. `make reset` **xóa sạch** CSDL và tệp đính kèm để dựng lại từ đầu.

## Cấu trúc

| Đường dẫn | Nội dung |
|---|---|
| `addons.lock` | Commit OCA đã ghim (management-system, knowledge nhánh 19.0) |
| `scripts/fetch_addons.sh` | Tải mã OCA theo commit đã ghim và chép bản dịch tiếng Việt vào |
| `i18n_vi/` | Bản dịch tiếng Việt cho 13 module OCA (452 chuỗi). Nguồn trong `i18n_vi/src/`, dựng bằng `scripts/build_vi.py` |
| `custom/qms_nha_may/` | Module riêng. Câu hỏi đánh giá được sinh từ `tools/questions.py` |
| `scripts/seed.py` | Nạp dữ liệu nhà máy giả lập |
| `scripts/test_acceptance.py` | Kiểm thử nghiệm thu theo chuẩn đầu ra |
| `docs/` | Kế hoạch, hướng dẫn theo vai trò, ảnh chụp |

## Hạn chế đã biết

- Đây là bản mẫu thử. Chưa có HTTPS, tên miền, sao lưu tự động hay giám sát. Chưa đưa lên máy chủ thật.
- Chưa cấu hình máy chủ thư nên không có email nhắc việc. OCA đã có sẵn tác vụ nhắc hạn hành động, chỉ cần cấu hình thư đi là dùng được.
- Không ai xóa được KPH, hành động hay cuộc đánh giá, kể cả quản trị viên. OCA cố ý làm vậy để giữ truy vết hồ sơ. Muốn bỏ một phiếu thì chuyển sang trạng thái "Đã hủy".
- Còn 6 nhãn kỹ thuật kế thừa từ Odoo chưa dịch (Company, Sequence, Color, Menu…). Chúng hầu như không hiện trên màn hình nghiệp vụ.
- Thanh trên cùng có hai mục cùng tên "Hệ thống quản lý": một là tên ứng dụng, một là menu con. Tên này giữ nguyên theo OCA.
- Chưa có báo cáo in (PDF) cho biên bản đánh giá và xem xét lãnh đạo.
- Ngân hàng câu hỏi chỉ có điều khoản tham chiếu và câu hỏi tự soạn, không chép văn bản tiêu chuẩn. Chuyên gia ISO của nhà máy cần rà lại trước khi dùng. Câu hỏi chưa cập nhật cho ISO 9001:2026.
- Thiết kế (8.3) được ghi là không áp dụng trong sổ tay mẫu, vì nhà máy giả lập làm theo bản vẽ khách hàng.
- Đã bỏ module `mgmtsystem_kpi` của OCA vì nó kéo theo nhiều module khác không cần thiết. Mục tiêu chất lượng được làm gọn trong `qms_nha_may`.

## Giấy phép

Mã OCA và module `qms_nha_may` theo AGPL-3. Dùng nội bộ thì không vướng. Nếu cung cấp cho bên ngoài dưới dạng dịch vụ mà có sửa mã, phải công khai phần đã sửa. Cần bộ phận pháp chế xem trước khi thương mại hóa. (Claude không phải luật sư.)
