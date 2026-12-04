BỘ SƠ ĐỒ BÁO CÁO K8S-HUB

Mở ..\K8s-Hub.vpp bằng Visual Paradigm 18.0. Các sơ đồ BC 01–BC 24
là đối tượng UML/ERD gốc: sửa được lớp, thuộc tính, tác nhân, nút và đường nối.
Hai sơ đồ cũ được giữ trong K8s-Hub.vpp; các bản sao lưu vẫn ở thư mục UML gốc trên máy.
Không sửa project soa.

Báo cáo: ..\..\latex\main.pdf
Nguồn LaTeX: ..\..\latex\main.tex
Đối chiếu nghiệp vụ/code: thư mục báo cáo, DOI-CHIEU.txt.

PlantUML/: 24 nguồn .puml để sửa và render độc lập.
../../latex/figures/: hình SVG/PDF sạch dùng trong báo cáo, render từ PlantUML.
NativeExports/: hình xuất trực tiếp từ VP; có watermark do VP đang Evaluation.
bao-cao-native.xml: bản trao đổi mô hình chỉnh sửa được qua Import XML của VP.
tools/: bộ dựng XML và dữ liệu mô hình tham chiếu, dùng khi cần tái dựng.

Báo cáo dùng 23 hình; ERD lõi BC 16 được tách thành BC 23 và BC 24 để dễ đọc.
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
