BỘ SƠ ĐỒ BÁO CÁO K8S-HUB

Mở ..\K8s-Hub.vpp bằng Visual Paradigm 18.1 (dự án đã nâng định dạng ngày 07/12/2026).
Các sơ đồ BC là đối tượng UML/ERD gốc: sửa được lớp, thuộc tính, tác nhân, nút và đường nối.
Hai sơ đồ cũ được giữ trong K8s-Hub.vpp.
Không sửa project soa.

Báo cáo: ..\..\latex\main.pdf
Nguồn LaTeX: ..\..\latex\main.tex
Đối chiếu nghiệp vụ/code: ..\..\latex\DOI-CHIEU.txt

NGUỒN CỦA CÁC SƠ ĐỒ
Từ 09/12/2026, mọi hình trong báo cáo đều xuất từ Visual Paradigm.

tools/vpxml.py
  Thư viện chung ghi XML theo định dạng ImportXML của VP. Id là hàm băm của khoá nên ổn định giữa các lần chạy.
  Id trùng sẽ báo lỗi. Hỗ trợ: sơ đồ tuần tự kiểu robustness (stereotype boundary/control/entity, thanh kích
  hoạt, số thông điệp đặt tay), làn (swimlane), extension point của «Extend», lớp «enumeration».
tools/build_vp_report.py
  Khai báo BC 14 (triển khai), BC 53 (ORM) và BC 54 (ERD). Sinh bao-cao-native.xml, diagram-index.json và
  diagram-list.txt.
tools/build_vp_ch2.py
  Khai báo BC 30–52 của Chương 2 theo kiểu hình của quyển mẫu và BC 55, BC 56 (biểu đồ hoạt động của Mục 3.12 và
  của pipeline RCA ở Mục 3.1, dùng cùng lớp Act). Sinh bao-cao-ch2-native.xml.
tools/build_vp_ch4.py
  Khai báo BC 25–29 của Chương 4. Sinh bao-cao-ch4-native.xml.
tools/reference-project.xml
  Mô hình gốc của project, gồm hai sơ đồ cũ và các bảng vật lý. ORM và ERD lấy cột và kiểu PostgreSQL từ
  đây. Tên vai ở hai đầu mỗi khóa ngoại (from/to phrase) cũng lưu ở đây, theo hàm roles() của
  build_vp_report.py.
tools/vp_ch4.py
  Nạp XML vào VP và xuất hình (xem đầu tệp). Lệnh thường dùng:
    python tools/build_vp_report.py
    python tools/build_vp_ch2.py
    python tools/build_vp_ch4.py
    python tools/vp_ch4.py --rebuild    (đóng project trong VP trước)
  --rebuild làm như sau:
    - dời K8s-Hub.vpp sang ../_backup/;
    - nạp reference-project.xml, bao-cao-native.xml, bao-cao-ch2-native.xml và bao-cao-ch4-native.xml vào
      project mới;
    - xuất 32 hình.
  Sửa tay trong VP thì không chạy --rebuild, mà chỉ xuất bằng --no-import.
  Mỗi lần xuất, SVG/PDF của mọi hình đổi id clipPath ngẫu nhiên: hình nào không sửa thì lấy lại bản đã commit.
../../latex/figures/
  Hình dùng trong báo cáo: SVG của VP, Edge in ra PDF vector font Arial.
NativeExports/
  SVG xuất trực tiếp từ VP Community Edition, không có chữ chìm. Dòng "Powered By Visual Paradigm Community
  Edition" được dời xuống dải trống dưới hình.
PlantUML/
  24 nguồn .puml cũ của BC 01–24 (bản Chương 2 trước 09/12), chỉ để tham khảo. Không thêm sơ đồ PlantUML mới.
../_backup/
  Các bản K8s-Hub.vpp trước mỗi lần thêm sơ đồ hoặc dựng lại. Chỉ có trên máy, không commit.

Chương 2 dùng BC 30–52, sơ đồ ORM BC 53, sơ đồ ERD BC 54 và sơ đồ triển khai BC 14. Chương 3 dùng BC 56 (Hình 3.1) và BC 55.
Chương 4 dùng BC 25–29. Ngày 13/12/2026 BC 53, 54 thêm ba cột của migration d28a6c9e4102 (plan_digest,
hai cột security_flags).
BC 16–19, 23–24 (năm ERD theo nhóm bảng) đã bỏ ngày 11/12/2026, thay bằng BC 53 và BC 54 vẽ cả 19 bảng như
quyển mẫu.
BC 01–13, 15, 20–22 (bản Chương 2 cũ) đã bỏ khỏi project và báo cáo ngày 09/12/2026.
Sơ đồ ORM vẽ mỗi bảng thành một lớp «ORM Persistable» (khóa chính đánh <<PK>>, khóa ngoại thành
liên kết có tên vai và bội số; hợp thành khi ON DELETE CASCADE). ERD (tô cam như mẫu) vẽ đủ cột với kiểu
PostgreSQL:
  - chìa khóa: khóa chính;
  - mũi tên xanh: khóa ngoại;
  - N: cột cho phép NULL.
Trên đường nối:
  - phía bảng con là vòng tròn kèm chân chim;
  - phía bảng cha là một vạch khi khóa ngoại bắt buộc, vạch kèm vòng tròn khi khóa ngoại cho phép NULL.
Nội dung đối chiếu với mã nguồn b9d406d (bản đang chạy trên lab1).

DANH MỤC
BC 14 - Triển khai
BC 25 - Hạ tầng lab1
BC 26 - Luồng tích hợp và triển khai
BC 27 - Hoạt động pipeline Jenkins
BC 28 - Tuần tự triển khai
BC 29 - Luồng dữ liệu quan sát cho RCA
BC 30 - Use case tổng quan
BC 31 - UC Tra cứu cụm qua hội thoại
BC 32 - UC Đề xuất thay đổi tài nguyên
BC 33 - UC Phê duyệt và thực thi thay đổi
BC 34 - UC Chẩn đoán nguyên nhân gốc
BC 35 - UC Quản lý kỹ năng và công cụ
BC 36 - UC Quản trị người dùng và cấu hình
BC 37 - HĐ Tra cứu cụm qua hội thoại
BC 38 - HĐ Đề xuất và phê duyệt thay đổi
BC 39 - HĐ Chẩn đoán nguyên nhân gốc
BC 40 - HĐ Chạy kịch bản kỹ năng
BC 41 - Sơ đồ lớp pha phân tích
BC 42 - TT Tra cứu cụm qua hội thoại
BC 43 - TT Đề xuất thay đổi tài nguyên
BC 44 - TT Phê duyệt và thực thi thay đổi
BC 45 - TT Chẩn đoán nguyên nhân gốc
BC 46 - TTh Phiếu đề xuất thay đổi
BC 47 - TTh Lượt chẩn đoán
BC 48 - TTh Báo cáo chẩn đoán
BC 49 - Package tổng quan
BC 50 - Package modules
BC 51 - Package api và services
BC 52 - Package frontend
BC 53 - Sơ đồ ORM
BC 54 - Sơ đồ ERD
BC 55 - HĐ Kiểm soát dữ liệu công cụ và đề xuất thay đổi
BC 56 - HĐ Pipeline phân tích nguyên nhân gốc
(UC: use case, HĐ: hoạt động, TT: tuần tự, TTh: trạng thái.)
