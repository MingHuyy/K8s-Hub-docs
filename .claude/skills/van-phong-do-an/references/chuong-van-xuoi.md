# Chương văn xuôi: Mở đầu, tổng quan, kỹ thuật, hệ thống, kết luận

Rút từ `Chapters/01-Introduction`, `02-Overview`, `05-RecommendationTechniques`, `06-IntegratedSystem`, `07-FutureWork`
của quyển mẫu (đo khoảng 11.100 tiếng, 410 câu văn xuôi). Trích dẫn ở đây đều là cụm ngắn.

## Cấu trúc

- **Mở chương**: quyển mẫu không có đoạn mở chương dài; sau `\chapter` là mục đầu tiên, hoặc một câu định nghĩa. Với
  K8s-Hub, đoạn mở chương giữ tối đa 2–3 câu: chương trình bày gì và gồm những phần nào.
- **Thứ tự mục**
  - Tổng quan: bối cảnh lĩnh vực → khảo sát, so sánh → kiến thức nền → tổng quan bài toán → công nghệ → kết luận.
  - Kỹ thuật: giới thiệu (vai trò, hướng làm) → cơ sở lý thuyết → thiết kế và cài đặt → đánh giá → kết luận.
  - Hệ thống: cài đặt (môi trường, sơ đồ triển khai) → triển khai → giao diện, kết quả → kết luận.
- **Đoạn mở mục**: 1–2 câu nêu mục đích, phạm vi, thường kết bằng câu dẫn bảng hay hình. Nhiều mục con vào thẳng nội
  dung.
- **Cấp đề mục**: section, subsection, subsubsection; mỗi mục nhỏ 1–4 đoạn. Dưới mức đó dùng nhãn đầu đoạn (in đậm kết
  bằng dấu chấm, hoặc in nghiêng kết bằng dấu hai chấm). Trong báo cáo K8s-Hub nhãn này là `\topic{…}`.
- **Danh sách itemize rất ít** trong thân chương kỹ thuật. Quy trình viết thành đoạn "Đầu tiên… Tiếp theo… Cuối cùng"
  hoặc "Bước một,…". Danh sách chỉ dùng khi liệt kê song song thật sự (thành phần của sơ đồ, điều kiện).
- **Kết luận chương**: 2–3 đoạn ngắn, mỗi đoạn 1–3 câu. Mở bằng "Chương N đã trình bày…". Đi theo trục (về lý thuyết,
  về triển khai, kết quả), kết quả nói bằng lời, có thể kèm một con số chính; không lặp lại bảng số. Câu cuối dẫn sang
  chương sau.
- **Kết luận chung**: một câu dẫn, rồi ba nhóm: kết quả (mỗi ý mở bằng động từ: Tìm hiểu, Phân tích, Thiết kế, Xây dựng,
  Triển khai, Đánh giá), hạn chế, hướng phát triển.

## Công thức thường dùng

Dẫn hình, bảng:
- "Hình \ref{…} minh họa…", "Hình \ref{…} minh họa luồng xử lý của…", "Hình … mô tả…"
- "Bảng \ref{…} trình bày…", "Bảng \ref{…} tổng hợp…", "Bảng \ref{…} so sánh…"
- "Kết quả được trình bày trong Bảng…", "…với cấu hình như Bảng…"

Giới thiệu kỹ thuật:
- "[X] là … được giới thiệu bởi… vào năm…" kèm `\cite`
- "Có hai lựa chọn chính…", "Hệ thống sử dụng [X] vì…"
- "Việc … mang lại hai lợi ích. Thứ nhất,…"
- "Khác với các phương pháp…,", "Về …,", "Đối với …,"

Quy trình, thành phần:
- "Luồng dữ liệu… diễn ra như sau. Đầu tiên,…"
- "Quy trình… gồm năm bước chính."
- "Hệ thống bao gồm bốn module chính.", "Module X chịu trách nhiệm…", "…đóng vai trò…"
- "…được cấu hình qua biến môi trường"

Kết quả:
- "Kết quả cho thấy…", "Từ kết quả so sánh, có thể thấy…"
- "Điều này cho thấy…", "Điều này có nghĩa…"
- "Để đánh giá…, hệ thống được so sánh với…"

Mở và kết:
- "Trong bối cảnh này,…", "Xuất phát từ những lý do trên,…"
- "Chương này trình bày…", "Chương N đã trình bày…", "Chi tiết… được trình bày ở chương…"
- "Hướng phát triển tiếp theo bao gồm…"

## Mức chi tiết

- Văn xuôi có tên module, lớp, bảng, cột, mô hình, giá trị cấu hình chính ("chu kỳ 12 giờ"). Không có tên hàm, tên tệp
  mã, tên biến môi trường cụ thể, lệnh, cổng, URL. Phiên bản phần mềm nằm trong bảng môi trường.
- Bảng dùng cho: cấu hình (Tham số, Giá trị, Mô tả), môi trường (Thành phần, Công nghệ, Phiên bản), so sánh, kết quả.
  Chú thích bảng, hình là cụm danh từ, không dấu chấm cuối.
- Đoạn mã rất ít, dẫn bằng một câu. (K8s-Hub: Chương 4 giữ các đoạn mã cấu hình theo yêu cầu người dùng.)
- Công thức có câu "trong đó…" giải thích ký hiệu.

## Trình bày kết quả và đánh giá

- Thứ tự: dữ liệu (quy mô, nguồn, cách tạo nhãn) → độ đo (công thức, diễn giải) → tiêu chí khớp → kết quả chính →
  so sánh → phân tích thêm.
- Bảng kết quả: cột đầu căn trái, cột số căn giữa. Sau bảng là thảo luận: mỗi nhóm số liệu một đoạn, nhắc số, diễn
  giải ý nghĩa, một câu "Điều này…".
- Giọng khiêm tốn: thừa nhận ngay nếu cải thiện nhỏ ("mức cải thiện còn hạn chế"), kèm một nguyên nhân ngắn.
- Không ngày giờ chạy, mã commit, log, cấu hình máy chạy đánh giá. Không kể các phiên bản trung gian.

## Những gì mẫu không làm

- Không kể thử–sai, lỗi đã gặp, phiên bản trung gian, thành phần đã bỏ.
- Không câu hỏi tu từ, không dấu chấm than, không "chúng em".
- Không gạch đầu dòng dày trong thân chương kỹ thuật.
- Không tên hàm, đường dẫn tệp (trừ cây thư mục), lệnh, tên biến môi trường trong văn xuôi.
- Không chú thích chân trang, hộp ghi chú, in đậm nhấn mạnh giữa câu.
- Không nhắc lại cùng một ý ở đầu chương, thân chương và kết luận chương.
