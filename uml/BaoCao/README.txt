BỘ SƠ ĐỒ BÁO CÁO K8S-HUB

Mở ..\K8s-Hub.vpp bằng Visual Paradigm 18.1 (dự án đã nâng định dạng ngày 07/12/2026).
Các sơ đồ BC 01–BC 29 là đối tượng UML/ERD gốc: sửa được lớp, thuộc tính, tác nhân, nút và đường nối.
Hai sơ đồ cũ được giữ trong K8s-Hub.vpp.
Không sửa project soa.

Báo cáo: ..\..\latex\main.pdf
Nguồn LaTeX: ..\..\latex\main.tex
Đối chiếu nghiệp vụ/code: ..\..\latex\DOI-CHIEU.txt

NGUỒN CỦA CÁC SƠ ĐỒ
Từ 09/12/2026, mọi hình trong báo cáo đều xuất từ Visual Paradigm.

tools/vpxml.py
  Thư viện chung ghi XML theo định dạng ImportXML của VP. Id là hàm băm của khoá nên ổn định giữa các lần chạy.
  Id trùng sẽ báo lỗi.
tools/build_vp_report.py
  Khai báo BC 01–24. Sinh bao-cao-native.xml, diagram-index.json và diagram-list.txt.
tools/build_vp_ch4.py
  Khai báo BC 25–29 của Chương 4. Sinh bao-cao-ch4-native.xml.
tools/reference-project.xml
  Mô hình gốc của project, gồm hai sơ đồ cũ và các bảng vật lý. ERD lấy cột và kiểu PostgreSQL từ đây.
tools/vp_ch4.py
  Nạp XML vào VP và xuất hình (xem đầu tệp). Lệnh thường dùng:
    python tools/build_vp_report.py
    python tools/build_vp_ch4.py
    python tools/vp_ch4.py --rebuild    (đóng project trong VP trước)
  --rebuild làm như sau:
    - dời K8s-Hub.vpp sang ../_backup/;
    - nạp reference-project.xml, bao-cao-native.xml và bao-cao-ch4-native.xml vào project mới;
    - xuất 29 hình.
  Sửa tay trong VP thì không chạy --rebuild, mà chỉ xuất bằng --no-import.
../../latex/figures/
  Hình dùng trong báo cáo: SVG của VP, Edge in ra PDF vector font Arial.
NativeExports/
  SVG xuất trực tiếp từ VP Community Edition, không có chữ chìm. Dòng "Powered By Visual Paradigm Community
  Edition" được dời xuống dải trống dưới hình.
PlantUML/
  24 nguồn .puml cũ của BC 01–24, chỉ để tham khảo. Không thêm sơ đồ PlantUML mới.
../_backup/
  Các bản K8s-Hub.vpp trước mỗi lần thêm sơ đồ hoặc dựng lại. Chỉ có trên máy, không commit.

Chương 1–3 dùng 23 hình (BC 01–24). ERD lõi BC 16 không đưa vào báo cáo; thay vào đó là hai góc nhìn
BC 23 và BC 24. Chương 4 dùng BC 25–29.
Các ERD vẽ đủ cột với kiểu PostgreSQL:
  - chìa khóa: khóa chính;
  - mũi tên xanh: khóa ngoại;
  - N: cột cho phép NULL.
Trên đường nối:
  - phía bảng con là vòng tròn kèm chân chim;
  - phía bảng cha là một vạch khi khóa ngoại bắt buộc, vạch kèm vòng tròn khi khóa ngoại cho phép NULL.
Nội dung đối chiếu với mã nguồn b9d406d (bản đang chạy trên lab1).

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
