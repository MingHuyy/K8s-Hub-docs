# Chương phân tích và thiết kế (Chương 2)

Rút từ `Chapters/03-AnalysisDesign.tex` của quyển mẫu (phân tích `03-Analysis/30–34`, thiết kế `04-SystemDesign/41–46`).
Trích dẫn là cụm ngắn. Các tệp use case theo từng actor (`00-UsecaseDiagrams/{Candidate,Recruiter,Admin}.tex`) không
vào bản in và viết kỹ thuật hơn: không bắt chước.

## Khuôn từng phần

- **Mở chương**: 1 câu nêu phương pháp hướng đối tượng, kèm tên sách in nghiêng và `\cite`.
- **Định nghĩa yêu cầu**: tổng quan 3–4 đoạn (bối cảnh, phạm vi, nhóm người dùng in đậm, yêu cầu chất lượng); yêu cầu
  chức năng theo từng actor, bảng 2 cột "Nhóm chức năng | Yêu cầu", ô phải là các dòng `\textbullet`. Yêu cầu là **cụm
  động từ không chủ ngữ**, không "Hệ thống phải…", không mã FR-xx. Phi chức năng: bảng cùng khuôn, rất ít con số.
- **Use case**: hình tổng quan kèm 1 câu liệt kê actor. Mỗi use case là mục **a)…f)**: 1–2 câu dẫn ("Use case này mô tả
  quy trình…", "Thông qua chức năng này,…"), hình, longtable "Đặc tả Usecase: …", `\clearpage`.
  - Hàng cố định: Tên Usecase, Actor, Tiền điều kiện, Hậu điều kiện, Kịch bản chính, Ngoại lệ.
  - Tiền điều kiện là câu ngắn ("…đã đăng nhập vào hệ thống."). Hậu điều kiện ở thể bị động.
  - Kịch bản chính 5–10 bước "N. <Chủ thể> <động từ>…", luân phiên actor và "Hệ thống"; nhãn nút in đậm.
  - Ngoại lệ "5a. \textbf{Nguồn ngoại lệ:} <nguyên nhân, chữ thường> → Hệ thống <phản hồi>."; số hiệu gắn bước gây
    lỗi. Không mã HTTP, không tên hàm, không tên bảng.
- **Biểu đồ hoạt động, tuần tự**: đoạn mở định nghĩa loại biểu đồ (tên Việt, tên Anh trong ngoặc) và trỏ về mục use
  case. Mỗi biểu đồ **1 câu**: "Biểu đồ mô tả luồng xử lý (tương tác) khi <actor> <hành động>, bao gồm các bước…".
  Không kể từng thông điệp, từng nút quyết định.
- **Biểu đồ trạng thái**: 1 câu "Biểu đồ mô tả vòng đời của… từ khi được tạo đến khi kết thúc, bao gồm các trạng thái:
  Pending (chờ xử lý), …". Có thể thêm 1 câu về trường hợp đặc biệt.
- **Lớp và thuộc tính**: đoạn dẫn ("nhóm đã xác định…"); mỗi lớp 1 câu "Lớp X đại diện cho…" và bảng 4 cột Thuộc tính,
  Kiểu dữ liệu, Ràng buộc, Mô tả (mô tả là cụm danh từ). Kết bằng bảng lớp phụ trợ.
- **Sơ đồ lớp**: 1 đoạn "Hình … minh họa…"; các nhóm quan hệ (Composition, Association…) mỗi nhóm 1 đoạn định nghĩa
  và itemize "A -- B: …" có bội số và vòng đời.
- **Kiến trúc**: lựa chọn kiến trúc 2–3 đoạn (vì sao, nguyên tắc, lợi ích "Thứ nhất… Cuối cùng"); mỗi tầng 2–3 đoạn;
  mỗi package 1–2 câu "Package X quản lý…"; luồng tích hợp viết "\textbf{Bước 1: …}" đầu đoạn.
- **Hợp đồng**: 1 đoạn định nghĩa; mỗi "Hợp đồng <tên>" có Tiền điều kiện, Hậu điều kiện, mỗi phần 2–3 gạch đầu dòng
  ngắn, không dấu chấm cuối.
- **Đặc tả phương thức**: không đoạn dẫn; enumerate 6–8 bước mệnh lệnh ngắn (Kiểm tra, Truy vấn, Tạo, Lưu, Gửi, Trả
  về). Chỉ giữ phương thức quan trọng; không lặp lại điều biểu đồ tuần tự đã nói.
- **Cơ sở dữ liệu**: mỗi hình ORM, ERD có 1 đoạn 2 câu; chuẩn hóa "a. 1NF… c. 3NF" với Tiêu chí, Kiểm tra và câu kết
  "$\rightarrow$ …". Vi phạm chuẩn có chủ đích thì thừa nhận và nêu lý do nghiệp vụ.
- **Giao diện**: phân tích người dùng, cơ sở thiết kế, nguyên tắc ("Thứ nhất là nguyên tắc…"); mỗi màn hình 1 đoạn
  1–3 câu theo thứ tự thông tin hiển thị → thao tác được phép → bố cục, rồi hình "Giao diện …".
- **Kiến trúc vật lý**: 1 đoạn định nghĩa, 1 đoạn mô hình triển khai, 1 đoạn nói lần lượt từng thành phần; luồng giao
  tiếp mỗi cặp thành phần một đoạn (giao thức, công cụ, lợi ích).
- **Kết luận**: 3 đoạn văn xuôi ("Chương 2 đã trình bày…", "Trên cơ sở đó…", "Nhìn chung… làm cơ sở cho…").

## Câu và mức chi tiết

- Đoạn trung vị 2 câu; câu trung vị khoảng 27 tiếng. Giọng khách quan, nhiều bị động "được".
- Phần **phân tích** dừng ở mức người dùng và chức năng: không tên hàm, không mã HTTP, không trạng thái nội bộ, không
  hằng số cấu hình. Nói chung "giao diện, backend và cơ sở dữ liệu".
- Chi tiết cài đặt (tên lớp `\texttt`, trạng thái, giao dịch) chỉ xuất hiện ở phần **thiết kế** (hợp đồng, phương thức,
  bảng thuộc tính).
- Độ dài mô tả: hoạt động, tuần tự, trạng thái 1 câu; use case, package 1–2 câu; giao diện 1–3 câu; ORM, ERD 2 câu.

## Công thức

"Use case này mô tả quy trình…", "Use case này cho phép…", "Thông qua chức năng này,…", "đã đăng nhập vào hệ thống",
"Nguồn ngoại lệ:", "Phần này trình bày…", "đã được đặc tả ở mục…", "Biểu đồ mô tả luồng xử lý khi…", "Biểu đồ mô tả
luồng tương tác khi…", "bao gồm các bước…", "Biểu đồ mô tả vòng đời của…", "Lớp X đại diện cho…", "Là lớp liên kết
giữa…", "cũng bị xóa theo", "Tầng X chịu trách nhiệm…", "Package X quản lý…", "Hợp đồng định nghĩa tiền điều kiện…",
"Sau khi phân tích, các bảng…", "Giao diện … cho phép…", "Thứ nhất,… Cuối cùng,…", "Chương 2 đã trình bày…",
"Nhìn chung,…", "làm cơ sở cho…".

## Thuật ngữ

- Actor tên tiếng Việt, lần đầu kèm tiếng Anh. "Use case" để nguyên, viết thống nhất một cách.
- Loại biểu đồ: tên Việt, lần đầu kèm tên Anh trong ngoặc; chú thích hình dùng tiếng Việt.
- Trạng thái: tiếng Anh, nghĩa tiếng Việt trong ngoặc. Tên lớp, thuộc tính, trạng thái trong `\texttt{}` ở phần thiết kế.
- Từ mượn UI để nguyên: form, modal, dropdown, button, timeout, snapshot.

## Những gì mẫu không làm ở chương này

- Không gạch đầu dòng trong mô tả hình; không kể từng thông điệp hay nút quyết định.
- Không mã HTTP, endpoint, tên hàm, đoạn mã.
- Không "Hệ thống phải…", không mã yêu cầu, không cột độ ưu tiên.
- Không luồng thay thế, tác nhân phụ hay sự kiện kích hoạt trong đặc tả use case.
- Không đoạn tóm tắt cuối mỗi mục; chỉ có kết luận chương.
- Không tính từ phóng đại, không câu hỏi tu từ, hầu như không gạch ngang chêm ý.
