BỘ SƠ ĐỒ BÁO CÁO K8S-HUB

Mở ..\K8s-Hub.vpp bằng Visual Paradigm 18.1 (dự án đã nâng định dạng ngày 07/12/2026).
Các sơ đồ BC 01–BC 29 là đối tượng UML/ERD gốc: sửa được lớp, thuộc tính, tác nhân, nút và đường nối.
Hai sơ đồ cũ được giữ trong K8s-Hub.vpp; các bản sao lưu vẫn ở thư mục UML gốc trên máy.
Không sửa project soa.

Báo cáo: ..\..\latex\main.pdf
Nguồn LaTeX: ..\..\latex\main.tex
Đối chiếu nghiệp vụ/code: thư mục báo cáo, DOI-CHIEU.txt.

PlantUML/: 24 nguồn .puml cũ của BC 01–24. Không thêm sơ đồ PlantUML mới:
  mọi sơ đồ mới làm trong Visual Paradigm.
../../latex/figures/: hình dùng trong báo cáo. 01–24 render từ PlantUML;
  25–29 xuất từ VP (SVG của VP, Edge in ra PDF vector font Arial).
NativeExports/: hình xuất trực tiếp từ VP; có watermark do VP đang Evaluation.
bao-cao-native.xml: bản trao đổi mô hình BC 01–24 qua Import XML của VP.
bao-cao-ch4-native.xml: bản trao đổi BC 25–29 (Chương 4), sinh bởi tools/build_vp_ch4.py.
tools/: bộ dựng XML, dữ liệu mô hình tham chiếu và vp_ch4.py
  (nạp XML vào VP rồi xuất hình; xem đầu tệp để biết cách chạy).
../_backup/: bản K8s-Hub.vpp trước khi thêm BC 25–28 và BC 29 (chỉ trên máy, không commit).

Chương 1–3 dùng 23 hình (BC 01–24); Chương 4 dùng BC 25–29; ERD lõi BC 16 được tách thành BC 23 và BC 24 để dễ đọc.
Các khung ERD trong VP ưu tiên PK/FK; mô hình bảng vẫn giữ toàn bộ cột.
Báo cáo đã rà theo mã nguồn d4919eb. Chương 3 trình bày thiết kế và phương pháp
đánh giá; không khẳng định kết quả thực nghiệm chưa được chạy.

DANH MỤC
BC 01 - Use case tổng quát
BC 02 - Lớp phân tích
BC 03 - Kiến trúc thành phần
BC 04 - Lớp Chat
BC 05 - Lớp phê duyệt
BC 06 - Lớp RCA
BC 07 - Hoạt động Chat
BC 08 - Hoạt động phê duyệt
BC 09 - Vòng đời RCA
BC 10 - Tuần tự Chat
BC 11 - Tuần tự tạo đề xuất
BC 12 - Tuần tự quyết định
BC 13 - Tuần tự RCA
BC 14 - Triển khai
BC 15 - Trạng thái phê duyệt
BC 16 - ERD nghiệp vụ lõi
BC 17 - ERD công cụ MCP
BC 18 - ERD kỹ năng
BC 19 - ERD cấu hình trọng số
BC 20 - Thu thập bằng chứng RCA
BC 21 - Tuần tự vòng Agent
BC 22 - Tuần tự báo cáo RCA
BC 23 - ERD tài khoản hội thoại
BC 24 - ERD phê duyệt RCA
BC 25 - Hạ tầng lab1
BC 26 - Luồng tích hợp và triển khai
BC 27 - Hoạt động pipeline Jenkins
BC 28 - Tuần tự triển khai
BC 29 - Luồng dữ liệu quan sát cho RCA
