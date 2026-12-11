# Nguồn ngân hàng câu hỏi đánh giá nội bộ cho nhà máy (tự soạn, không chép văn bản tiêu chuẩn).
# Chạy: python3 tools/questions.py  → sinh data/qms_process.xml và data/qms_audit_question.xml
PROCESSES = [
    ("lanh_dao", "Lãnh đạo và hoạch định", "4, 5, 6"),
    ("ban_hang", "Bán hàng và khách hàng", "8.2, 9.1.2"),
    ("mua_hang", "Mua hàng và nhà cung cấp", "8.4"),
    ("san_xuat", "Sản xuất", "8.1, 8.5"),
    ("kiem_tra", "Kiểm tra chất lượng và kiểm soát đầu ra không phù hợp", "8.6, 8.7"),
    ("kho", "Kho và giao hàng", "8.5.3, 8.5.4, 8.5.5"),
    ("thiet_bi", "Thiết bị đo, hạ tầng và bảo trì", "7.1.3, 7.1.4, 7.1.5"),
    ("nhan_su", "Nhân sự và đào tạo", "7.1.2, 7.2, 7.3"),
    ("tai_lieu", "Tài liệu và hồ sơ", "7.5"),
    ("cai_tien", "Đo lường, đánh giá và cải tiến", "9.1, 9.2, 9.3, 10"),
]
Q = {
"lanh_dao": [
 ("4.1", "Doanh nghiệp đã xác định các vấn đề nội bộ và bên ngoài ảnh hưởng đến khả năng đạt kết quả mong muốn chưa? Có xem lại định kỳ không?", "Bảng phân tích bối cảnh (SWOT/PESTLE), ngày xem lại gần nhất, biên bản xem xét lãnh đạo"),
 ("4.2", "Các bên quan tâm liên quan và yêu cầu của họ (khách hàng, cơ quan quản lý, nhà cung cấp, người lao động) đã được nhận diện và theo dõi chưa?", "Danh sách bên quan tâm và yêu cầu, cách cập nhật"),
 ("4.3", "Phạm vi hệ thống quản lý chất lượng có được lập thành văn bản, nêu rõ sản phẩm, địa điểm và lý giải các yêu cầu không áp dụng không?", "Sổ tay hoặc văn bản phạm vi; lý do nếu loại trừ thiết kế (8.3)"),
 ("4.4", "Các quá trình chính, đầu vào – đầu ra, trình tự, tương tác, chỉ số theo dõi và người chịu trách nhiệm đã được xác định chưa?", "Sơ đồ quá trình, bảng chỉ số theo quá trình"),
 ("5.1", "Lãnh đạo cao nhất thể hiện cam kết thế nào: tham gia xem xét lãnh đạo, cung cấp nguồn lực, thúc đẩy cải tiến?", "Phỏng vấn lãnh đạo, biên bản họp, quyết định cấp nguồn lực"),
 ("5.1.2", "Yêu cầu của khách hàng và luật định có được xác định, đáp ứng; sự thỏa mãn khách hàng có được duy trì làm trọng tâm không?", "Chỉ số khiếu nại, giao hàng đúng hạn, khảo sát khách hàng"),
 ("5.2", "Chính sách chất lượng có được ban hành, phù hợp định hướng, được phổ biến và nhân viên hiểu không?", "Văn bản chính sách, nơi niêm yết, phỏng vấn 2–3 công nhân"),
 ("5.3", "Trách nhiệm và quyền hạn cho các vai trò liên quan đến chất lượng có được phân công và truyền đạt không?", "Sơ đồ tổ chức, mô tả công việc, quyết định phân công"),
 ("6.1", "Rủi ro và cơ hội có được xác định, đánh giá và có hành động xử lý được theo dõi hiệu lực không?", "Sổ rủi ro – cơ hội, hành động đi kèm, ngày xem lại"),
 ("6.2", "Mục tiêu chất lượng có đo được, có kế hoạch (làm gì, nguồn lực, ai, khi nào, đánh giá thế nào) và được theo dõi định kỳ không?", "Bảng mục tiêu, số liệu theo kỳ, kế hoạch thực hiện"),
 ("6.3", "Khi thay đổi hệ thống (dây chuyền, sơ đồ tổ chức, quy trình), doanh nghiệp có hoạch định thay đổi và xét đến hậu quả, nguồn lực không?", "Hồ sơ quản lý thay đổi gần nhất"),
],
"ban_hang": [
 ("8.2.1", "Có kênh trao đổi với khách hàng về thông tin sản phẩm, hợp đồng, phản hồi và khiếu nại, tài sản của khách hàng không?", "Quy trình bán hàng, nhật ký trao đổi, mẫu phản hồi"),
 ("8.2.2", "Yêu cầu sản phẩm (gồm yêu cầu luật định và yêu cầu doanh nghiệp tự đặt ra) có được xác định trước khi chào hàng không?", "Hồ sơ chào giá, bảng thông số kỹ thuật"),
 ("8.2.3", "Đơn hàng/hợp đồng có được xem xét khả năng đáp ứng trước khi cam kết; khác biệt có được giải quyết và lưu hồ sơ không?", "3 đơn hàng mẫu, chữ ký xem xét, ghi chú khác biệt"),
 ("8.2.4", "Khi yêu cầu thay đổi, tài liệu liên quan có được sửa và người liên quan có được thông báo không?", "Đơn hàng có thay đổi, thông báo cho sản xuất"),
 ("9.1.2", "Doanh nghiệp theo dõi cảm nhận của khách hàng bằng cách nào và có phân tích kết quả không?", "Khảo sát, đánh giá nhà cung cấp do khách hàng gửi, phân tích xu hướng"),
 ("10.2", "Khiếu nại của khách hàng có được ghi nhận, phân tích nguyên nhân, xử lý và phản hồi đúng hạn không?", "Sổ khiếu nại, phiếu 8D hoặc phiếu KPH, thời gian phản hồi"),
],
"mua_hang": [
 ("8.4.1", "Doanh nghiệp có tiêu chí đánh giá, lựa chọn, theo dõi và đánh giá lại nhà cung cấp không? Có lưu kết quả không?", "Danh sách nhà cung cấp được duyệt, phiếu đánh giá, kết quả đánh giá lại năm nay"),
 ("8.4.2", "Mức độ kiểm soát (kiểm tra đầu vào, chứng chỉ, đánh giá tại chỗ) có tương xứng với mức ảnh hưởng của hàng mua đến chất lượng không?", "Phân loại vật tư theo mức quan trọng, kế hoạch kiểm tra đầu vào"),
 ("8.4.3", "Đơn đặt hàng có nêu đủ yêu cầu (quy cách, tiêu chuẩn, chứng chỉ, năng lực nhân sự nếu cần) trước khi gửi nhà cung cấp không?", "3 đơn đặt hàng mẫu, người duyệt đơn"),
 ("8.4.2", "Quá trình gia công ngoài (thuê mạ, sơn, nhiệt luyện…) có được kiểm soát như một phần hệ thống không?", "Danh sách quá trình thuê ngoài, hợp đồng, kết quả kiểm tra"),
 ("8.4.1", "Khi nhà cung cấp giao hàng lỗi, có yêu cầu hành động khắc phục và theo dõi kết quả không?", "Phiếu yêu cầu khắc phục gửi nhà cung cấp, phản hồi"),
 ("8.4.2", "Vật tư nhận về có được kiểm tra hoặc xác nhận trước khi đưa vào sản xuất không?", "Phiếu kiểm tra đầu vào, nhãn trạng thái tại kho"),
],
"san_xuat": [
 ("8.1", "Kế hoạch sản xuất có xác định yêu cầu sản phẩm, tiêu chí chấp nhận, nguồn lực và hồ sơ cần lưu không?", "Lệnh sản xuất, kế hoạch tuần, kế hoạch kiểm soát"),
 ("8.5.1", "Tại vị trí làm việc có sẵn hướng dẫn công việc, thông số kỹ thuật đúng phiên bản hiện hành không?", "Đối chiếu hướng dẫn tại máy với danh mục tài liệu"),
 ("8.5.1", "Thông số quá trình quan trọng (nhiệt độ, áp suất, lực siết…) có được theo dõi và ghi lại đúng tần suất không?", "Phiếu theo dõi thông số 1 ca gần nhất"),
 ("8.5.1", "Các quá trình mà kết quả không kiểm tra được sau đó (hàn, sơn, ép…) có được phê duyệt năng lực quá trình không?", "Hồ sơ xác nhận quá trình đặc biệt, chứng chỉ thợ"),
 ("8.5.1", "Có biện pháp chống sai lỗi do con người (poka-yoke, kiểm tra chéo, đồ gá) ở công đoạn hay lỗi không?", "Quan sát tại dây chuyền, danh sách biện pháp"),
 ("8.5.2", "Sản phẩm có được nhận biết và truy vết được (mã lô, ngày sản xuất, ca, máy) từ thành phẩm ngược về nguyên liệu không?", "Thử truy vết 1 lô thành phẩm"),
 ("8.5.6", "Thay đổi trong sản xuất (đổi nguyên liệu, máy, thông số) có được xem xét, phê duyệt và lưu hồ sơ không?", "Phiếu thay đổi, người duyệt, kết quả kiểm tra sau thay đổi"),
 ("8.5.1", "Nhân viên có được giao việc phù hợp năng lực, có ma trận kỹ năng tại xưởng không?", "Ma trận kỹ năng, đối chiếu người đang đứng máy"),
],
"kiem_tra": [
 ("8.6", "Có kế hoạch kiểm tra ở các công đoạn (đầu vào, trong quá trình, cuối cùng) với tiêu chí chấp nhận rõ ràng không?", "Kế hoạch kiểm tra, tiêu chuẩn chấp nhận, mẫu chuẩn"),
 ("8.6", "Hồ sơ thông qua sản phẩm có ghi người có thẩm quyền thông qua và bằng chứng phù hợp tiêu chí không?", "Phiếu kiểm tra xuất xưởng, chữ ký người thông qua"),
 ("8.7", "Sản phẩm không phù hợp có được nhận biết, cách ly để tránh sử dụng hoặc giao nhầm không?", "Khu vực cách ly, nhãn hàng lỗi, sổ theo dõi"),
 ("8.7", "Cách xử lý hàng không phù hợp (sửa, làm lại, hạ cấp, hủy, nhân nhượng) có được quyết định bởi người có thẩm quyền và lưu hồ sơ không?", "Phiếu xử lý hàng lỗi, quyết định nhân nhượng có chấp thuận của khách hàng"),
 ("8.7", "Sản phẩm sau khi sửa hoặc làm lại có được kiểm tra lại không?", "Hồ sơ kiểm tra lại"),
 ("9.1.3", "Dữ liệu lỗi có được thống kê (Pareto, tỷ lệ lỗi theo công đoạn) để tìm cải tiến không?", "Báo cáo tỷ lệ lỗi tháng, biểu đồ Pareto"),
 ("8.6", "Khi phát hiện hàng lỗi đã giao cho khách, có cơ chế thu hồi hoặc thông báo không?", "Quy định thu hồi, trường hợp đã xảy ra"),
],
"kho": [
 ("8.5.4", "Nguyên liệu, bán thành phẩm, thành phẩm có được bảo quản đúng điều kiện (nhiệt độ, độ ẩm, chống va đập) không?", "Quan sát kho, phiếu theo dõi nhiệt độ – độ ẩm"),
 ("8.5.4", "Hàng có hạn dùng có được xuất theo nguyên tắc nhập trước xuất trước (FIFO/FEFO) không?", "Thẻ kho, nhãn ngày, kiểm tra ngẫu nhiên 3 mã hàng"),
 ("8.5.2", "Trạng thái hàng (chờ kiểm, đạt, không đạt) có được nhận biết rõ tại kho không?", "Nhãn trạng thái, khu vực phân tách"),
 ("8.5.3", "Tài sản của khách hàng (khuôn, nguyên liệu, bao bì do khách cấp) có được nhận biết, bảo quản và báo khách khi hư hỏng không?", "Danh sách tài sản khách hàng, biên bản giao nhận"),
 ("8.5.5", "Yêu cầu sau giao hàng (bảo hành, lắp đặt, hướng dẫn sử dụng) có được xác định và thực hiện không?", "Chính sách bảo hành, hồ sơ xử lý bảo hành"),
 ("8.5.4", "Đóng gói và vận chuyển có bảo đảm sản phẩm không hư hỏng đến tay khách hàng không?", "Quy cách đóng gói, khiếu nại do vận chuyển"),
],
"thiet_bi": [
 ("7.1.5", "Thiết bị đo dùng để chấp nhận sản phẩm có danh sách, được hiệu chuẩn hoặc kiểm tra định kỳ và còn hạn không?", "Danh sách thiết bị đo, giấy chứng nhận hiệu chuẩn, tem hạn tại thiết bị"),
 ("7.1.5", "Hiệu chuẩn có liên kết chuẩn đo lường quốc gia hoặc quốc tế không? Kết quả có được xem xét so với dung sai sử dụng không?", "Giấy chứng nhận hiệu chuẩn, ghi chép xác nhận sau hiệu chuẩn"),
 ("7.1.5", "Khi phát hiện thiết bị đo sai, doanh nghiệp có đánh giá lại các kết quả đo trước đó không?", "Hồ sơ thiết bị đo hỏng, đánh giá ảnh hưởng"),
 ("7.1.3", "Máy móc chính có kế hoạch bảo trì phòng ngừa và được thực hiện đúng kế hoạch không?", "Kế hoạch bảo trì, phiếu bảo trì, tỷ lệ hoàn thành"),
 ("7.1.3", "Sự cố máy có được ghi nhận, phân tích nguyên nhân và theo dõi thời gian dừng máy không?", "Sổ sự cố, chỉ số dừng máy"),
 ("7.1.4", "Môi trường làm việc (ánh sáng, nhiệt độ, vệ sinh, 5S) có phù hợp yêu cầu sản phẩm không?", "Quan sát hiện trường, kết quả đánh giá 5S"),
 ("7.1.3", "Đồ gá, khuôn, dụng cụ có được quản lý tuổi thọ và kiểm tra trước khi dùng không?", "Danh sách khuôn – đồ gá, số lần dùng, phiếu kiểm tra"),
],
"nhan_su": [
 ("7.2", "Yêu cầu năng lực cho từng vị trí ảnh hưởng đến chất lượng có được xác định (học vấn, đào tạo, kinh nghiệm) không?", "Mô tả công việc, tiêu chuẩn năng lực"),
 ("7.2", "Có kế hoạch đào tạo năm và hồ sơ đào tạo cho người mới, người chuyển vị trí không?", "Kế hoạch đào tạo, hồ sơ 3 nhân viên mới"),
 ("7.2", "Hiệu quả đào tạo có được đánh giá (kiểm tra tay nghề, theo dõi lỗi sau đào tạo) không?", "Phiếu đánh giá sau đào tạo"),
 ("7.2", "Nhân viên vận hành quá trình đặc biệt (hàn, kiểm tra không phá hủy…) có chứng chỉ còn hiệu lực không?", "Chứng chỉ, hạn hiệu lực"),
 ("7.3", "Nhân viên có biết chính sách, mục tiêu chất lượng liên quan đến công việc của mình và hậu quả khi không tuân thủ không?", "Phỏng vấn 3 nhân viên ở các bộ phận"),
 ("7.4", "Thông tin chất lượng nội bộ (họp giao ca, bảng tin, thông báo lỗi) được truyền đạt thế nào, ai chịu trách nhiệm?", "Biên bản họp giao ca, bảng tin chất lượng"),
],
"tai_lieu": [
 ("7.5.2", "Tài liệu có được xem xét và phê duyệt trước khi ban hành, có mã, lần ban hành, ngày hiệu lực không?", "Danh mục tài liệu, 3 tài liệu mẫu"),
 ("7.5.3", "Tài liệu lỗi thời có được thu hồi hoặc đánh dấu để tránh dùng nhầm không?", "Kiểm tra ngẫu nhiên tại xưởng, sổ thu hồi"),
 ("7.5.3", "Tài liệu bên ngoài (tiêu chuẩn, bản vẽ khách hàng, quy chuẩn) có được nhận biết và kiểm soát phiên bản không?", "Danh mục tài liệu bên ngoài, phiên bản đang dùng"),
 ("7.5.3", "Hồ sơ có quy định thời gian lưu, nơi lưu, cách bảo vệ và hủy không?", "Bảng kiểm soát hồ sơ, khu lưu trữ"),
 ("7.5.3", "Dữ liệu điện tử có được sao lưu và phân quyền truy cập không?", "Quy định sao lưu, lần sao lưu gần nhất"),
 ("7.5.1", "Hệ thống tài liệu có đủ để vận hành nhất quán các quá trình mà không quá rườm rà không?", "Đối chiếu sơ đồ quá trình với danh mục tài liệu"),
],
"cai_tien": [
 ("9.1.1", "Doanh nghiệp đã xác định cần theo dõi, đo lường gì, bằng phương pháp nào, khi nào phân tích kết quả chưa?", "Bảng chỉ số, báo cáo tháng"),
 ("9.1.3", "Kết quả phân tích dữ liệu có được dùng để đánh giá hiệu lực hệ thống và nhu cầu cải tiến không?", "Báo cáo phân tích, quyết định cải tiến"),
 ("9.2", "Có chương trình đánh giá nội bộ năm bao phủ các quá trình và điều khoản, xét tầm quan trọng và kết quả đánh giá trước không?", "Chương trình đánh giá năm, độ phủ điều khoản"),
 ("9.2", "Đánh giá viên nội bộ có được đào tạo và không đánh giá chính công việc của mình không?", "Danh sách đánh giá viên, chứng chỉ, phân công"),
 ("9.2", "Phát hiện đánh giá có được báo cáo cho lãnh đạo liên quan và có hành động khắc phục kịp thời không?", "Báo cáo đánh giá, phiếu KPH, thời gian đóng"),
 ("9.3", "Xem xét của lãnh đạo có được thực hiện định kỳ với đủ đầu vào theo 9.3.2 và đầu ra là quyết định cụ thể không?", "Biên bản xem xét lãnh đạo gần nhất"),
 ("10.2", "Với mỗi sự không phù hợp, nguyên nhân gốc có được phân tích (5 Why, xương cá) chứ không chỉ sửa hiện tượng không?", "3 phiếu KPH đã đóng"),
 ("10.2", "Hiệu lực của hành động khắc phục có được kiểm tra sau một thời gian, bằng dữ liệu cụ thể không?", "Ghi chép kiểm tra hiệu lực, dữ liệu trước – sau"),
 ("10.3", "Có bằng chứng cải tiến thường xuyên (dự án cải tiến, Kaizen, giảm lỗi) trong năm không?", "Danh sách dự án cải tiến, kết quả"),
],
}

def xml_escape(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")

if __name__ == "__main__":
    import os
    os.chdir(os.path.join(os.path.dirname(__file__), ".."))
    p = ['<?xml version="1.0" encoding="utf-8" ?>', "<odoo>"]
    for i, (code, name, hint) in enumerate(PROCESSES, 1):
        p += [f'    <record id="process_{code}" model="qms.process">',
              f'        <field name="name">{xml_escape(name)}</field>',
              f'        <field name="code">{code}</field>',
              f'        <field name="sequence">{i * 10}</field>',
              f'        <field name="clause_hint">{hint}</field>',
              "    </record>"]
    p.append("</odoo>")
    open("data/qms_process.xml", "w", encoding="utf-8").write("\n".join(p) + "\n")
    q = ['<?xml version="1.0" encoding="utf-8" ?>', '<odoo noupdate="1">']
    n = 0
    for code, items in Q.items():
        for j, (clause, text, ev) in enumerate(items, 1):
            n += 1
            q += [f'    <record id="question_{code}_{j:02d}" model="qms.audit.question">',
                  f'        <field name="process_id" ref="process_{code}" />',
                  f'        <field name="clause">{clause}</field>',
                  f'        <field name="sequence">{j * 10}</field>',
                  f'        <field name="name">{xml_escape(text)}</field>',
                  f'        <field name="evidence">{xml_escape(ev)}</field>',
                  "    </record>"]
    q.append("</odoo>")
    open("data/qms_audit_question.xml", "w", encoding="utf-8").write("\n".join(q) + "\n")
    print(f"{len(PROCESSES)} quá trình, {n} câu hỏi")
