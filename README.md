# K8s-Hub docs

Tài liệu đồ án K8s-Hub: báo cáo LaTeX và project Visual Paradigm chỉnh sửa được, nơi vẽ mọi sơ đồ.
Repo này chỉ chứa tài liệu và công cụ hỗ trợ dựng sơ đồ, không chứa mã nguồn ứng dụng.

## Mở nhanh

- [Báo cáo PDF](latex/main.pdf): 144 trang, đủ các phần như quyển mẫu: bìa; 16 trang đánh số La Mã
  (lời cảm ơn, phân chia công việc, hai trang nhận xét của giảng viên hướng dẫn và phản biện, mục lục, danh sách hình vẽ, danh sách bảng
  biểu, danh mục từ viết tắt); 126 trang nội dung (mở đầu, bốn chương, kết luận và hướng phát triển, tài liệu tham
  khảo) và một trang trắng cuối quyển; 47 hình, 49 bảng, 14 đoạn mã, 1 thuật toán, 55 tài liệu tham khảo. Bìa theo mẫu của Học
  viện như quyển mẫu. Biên dịch bằng Tectonic 0.17.0 ngày 14/12/2026. Ngày 14/12/2026 cả báo cáo được rà lại
  theo bản đang chạy trên lab1 (`731696c`, GitOps `d6b2f58`); phần RCA ba tầng của Chương 3 theo bản `c219610`, đánh giá trên mười bài định vị lỗi
  của AIOpsLab (kết quả trong `danh-gia-aiopslab/results/`, chấm bằng hàm chấm của AIOpsLab). Mục 3.12 (prompt
  injection và kiểm soát thực thi công cụ, tệp `latex/chuong-3-bao-mat.tex`) theo bản `731696c` và biên bản trong
  `K8s-Hub/docs/security/`. Chương 2 viết lại theo đúng khung chương phân tích và
  thiết kế của quyển mẫu. Toàn bộ văn bản (mở đầu, bốn chương, kết luận) viết theo văn phong và câu chữ của quyển
  mẫu nhưng không chép văn bản của mẫu. Mọi hình đã có tệp thật, không còn khung giữ chỗ.
- [Nguồn LaTeX chính](latex/main.tex) và các tệp `chuong-*.tex` trong `latex/`.
- [Project Visual Paradigm](uml/K8s-Hub.vpp): 33 sơ đồ, gồm 2 sơ đồ cũ, BC 14, 53, 54 (triển khai, ORM và ERD),
  BC 30–52 (Chương 2) và BC 25–29 (Chương 4).
- [Danh mục sơ đồ](uml/BaoCao/diagram-index.json).
- [Đối chiếu nghiệp vụ và mã nguồn](latex/DOI-CHIEU.txt).

## Cấu trúc

```text
latex/
  main.tex, chuong-*.tex       Nguồn báo cáo
  bia.tex, loi-cam-on.tex     Bìa (khung, logo, đề tài, nhóm sinh viên) và lời cảm ơn
  nhan-xet.tex, tu-viet-tat.tex  Trang nhận xét của giảng viên hướng dẫn, phản biện; danh mục từ viết tắt
  mo-dau.tex, ket-luan.tex    Mở đầu; kết luận và hướng phát triển (không đánh số chương, như quyển mẫu)
  bia-sau.tex                 Trang trắng cuối quyển
  figures/cover/              Khung bìa và logo, chép nguyên từ thư mục quyển mẫu
  main.pdf                    Bản PDF để review
  figures/                    Hình PDF vector và SVG dùng trong báo cáo (xuất từ VP)
  figures/screens/            Ảnh chụp màn hình thật trên lab1: K8s-Hub, Jenkins, Argo CD, Grafana, Prometheus,
                              Hubble, Alloy
  schema-reference.json       Metadata lược đồ cơ sở dữ liệu
  DOI-CHIEU.txt, HUONG-DAN.txt Ghi chú đối chiếu và biên dịch
uml/
  K8s-Hub.vpp                 Project VP chính, chỉnh sửa được
  BaoCao/
    bao-cao-native.xml        XML của VP cho BC 14, 16–19, 23–24, sinh bởi tools/build_vp_report.py
    bao-cao-ch2-native.xml    XML của VP cho BC 30–52, sinh bởi tools/build_vp_ch2.py
    bao-cao-ch4-native.xml    XML của VP cho BC 25–29, sinh bởi tools/build_vp_ch4.py
    NativeExports/            SVG xuất trực tiếp từ VP
    tools/                    vpxml.py, build_vp_report.py, build_vp_ch2.py, build_vp_ch4.py, vp_ch4.py,
                              reference-project.xml
    PlantUML/                 Nguồn PlantUML cũ của BC 01–24 (đã bỏ khỏi báo cáo), chỉ để tham khảo
  K8s-Hub-6-diagrams.vpp      Bộ 6 sơ đồ ở giai đoạn trước
  PlantUML/                   Nguồn và SVG của bộ 6 sơ đồ giai đoạn trước
danh-gia-aiopslab/            Đánh giá RCA trên bộ bài AIOpsLab (11/12/2026), dùng trong Chương 3: Dockerfile của
                              runner, run_aiopslab.py (tác nhân gọi K8s-Hub), run_all.sh, giá trị Helm cho
                              SocialNetwork, kết quả trong results/ (README.md ghi phiên bản, sai khác, các lần sửa)
danh-gia-chaos/               Đánh giá RCA bằng Chaos Mesh và Sock Shop (10/12/2026), đã bỏ khỏi báo cáo theo
                              quyết định ngày 11/12/2026; giữ làm lịch sử
Đồ án final KHÔNG CHỈNH SỬA !/ Quyển của khóa trước, chỉ để tham khảo bố cục (không sửa)
```

Bộ 6 sơ đồ ở giai đoạn trước và nguồn PlantUML cũ được giữ để tham khảo lịch sử. Không thêm sơ đồ PlantUML mới.

## Biên dịch báo cáo

Cần XeLaTeX hoặc Tectonic, cùng các font **Times New Roman**, **Arial**, **Consolas**.
Hình đã được đưa vào repo, nên không cần xuất lại sơ đồ khi chỉ biên dịch LaTeX.

Trên Windows không cần quyền quản trị: tải `tectonic-<phiên bản>-x86_64-pc-windows-msvc.zip` từ
GitHub releases của Tectonic, giải nén vào `%LOCALAPPDATA%\Programs\tectonic` rồi thêm thư mục đó vào PATH
của người dùng. Lần biên dịch đầu tải gói TeX nên mất vài phút. Dòng `Fontconfig error: Cannot load default
config file` là vô hại: font vẫn được lấy từ `C:\Windows\Fonts`.

```powershell
cd latex
tectonic --keep-logs main.tex
```

Hoặc chạy XeLaTeX hai lần:

```powershell
cd latex
xelatex -interaction=nonstopmode -halt-on-error main.tex
xelatex -interaction=nonstopmode -halt-on-error main.tex
```

## Sửa sơ đồ

Mọi sơ đồ của báo cáo là phần tử UML/ERD gốc trong `uml/K8s-Hub.vpp`, mở được bằng Visual Paradigm 18.1. Hình,
toạ độ, đường nối và vị trí nhãn được khai báo bằng Python: BC 14, 53, 54 trong
`uml/BaoCao/tools/build_vp_report.py`, BC 30–52 trong `build_vp_ch2.py`, BC 25–29 trong `build_vp_ch4.py`. Ba script
dùng chung `vpxml.py`. Sơ đồ ORM và ERD lấy bảng và kiểu cột PostgreSQL từ mô hình vật lý trong
`tools/reference-project.xml`; tên vai ở hai đầu mỗi khóa ngoại của ERD cũng lưu trong tệp này.

Quy trình sửa một sơ đồ:

```powershell
python uml/BaoCao/tools/build_vp_report.py   # sinh bao-cao-native.xml (BC 14, 53, 54)
python uml/BaoCao/tools/build_vp_ch2.py      # sinh bao-cao-ch2-native.xml (BC 30–52)
python uml/BaoCao/tools/build_vp_ch4.py      # sinh bao-cao-ch4-native.xml (BC 25–29)
# đóng project trong Visual Paradigm, rồi:
python uml/BaoCao/tools/vp_ch4.py --rebuild
```

`--rebuild` dời `K8s-Hub.vpp` sang `uml/_backup/` (không commit). Sau đó script nạp lần lượt
`reference-project.xml`, `bao-cao-native.xml`, `bao-cao-ch2-native.xml` và `bao-cao-ch4-native.xml` vào một project
mới, rồi xuất 31 hình. Nên luôn dựng lại như vậy. Nếu nạp lại vào project cũ, VP chỉ cập nhật phần tử cùng id và vẫn
giữ hình cũ không còn trong XML.

Nếu sửa tay trong VP thì không chạy `--rebuild`, vì lệnh này dựng lại từ XML và làm mất thay đổi tay. Khi đó
chỉ xuất lại hình bằng `--no-import`.

Hình được xuất qua SVG của VP, rồi Edge headless in ra PDF vector font Arial trong `latex/figures/`. Không dùng
PDF do VP xuất trực tiếp, vì PDF đó làm mất chữ tiếng Việt có dấu. SVG gốc nằm trong `uml/BaoCao/NativeExports/`.

Visual Paradigm Community Edition luôn in dòng "Powered By Visual Paradigm Community Edition" ở mép dưới. Script
giữ nguyên dòng này và dời nó xuống một dải trống thêm dưới hình để không đè lên sơ đồ.

Chương 2 dùng 32 hình theo khung của quyển mẫu:
- 7 sơ đồ use case (tổng quan và 6 nhóm chức năng), 4 sơ đồ hoạt động có làn, 1 sơ đồ lớp pha phân tích;
- 4 sơ đồ tuần tự kiểu robustness (actor, boundary Web, control Hệ thống, entity Cơ sở dữ liệu; số thông điệp
  phân cấp, khối alt/opt/loop), 3 sơ đồ trạng thái, 4 sơ đồ package;
- sơ đồ ORM (BC 53) và sơ đồ ERD (BC 54) của toàn bộ 19 bảng, xoay ngang như quyển mẫu, và sơ đồ triển khai
  BC 14;
- 6 ảnh giao diện: trang đăng nhập và 5 trang sau đăng nhập (Chat, Approvals, chi tiết chẩn đoán, chi tiết kỹ
  năng, mục Connections của Settings), chụp trên `lab1` ngày 09/12/2026 với dữ liệu thật.

Chương 4 dùng 15 hình:
- 5 sơ đồ BC 25–29;
- 10 ảnh chụp thật trong `latex/figures/screens/`: 4 ảnh Grafana (logs, metrics, trace, sự kiện triển khai), Alloy,
  Hubble, Prometheus Target health, stage view build #6 của Jenkins, cây tài nguyên và lịch sử đồng bộ của Argo CD.

## Phạm vi nội dung

Chương 1–4 được đối chiếu với bản đang chạy trên `lab1` (app `b9d406d`, build Jenkins #6, GitOps `0fd28bf`);
dữ kiện cụm được đọc bằng lệnh chỉ đọc. Chương 4 chỉ trình bày luồng CI/CD thành công.
Chương 3 đánh giá RCA trên bộ bài AIOpsLab (11/12/2026). Mục 3.12 ghi rõ nơi chạy của từng kết quả về prompt
injection: cụm kind (10/2026), máy phát triển và bộ thử riêng trên `lab1` (09/12/2026); ứng dụng chính trên `lab1`
chưa bật chế độ siết quyền và chưa có Prompt Guard.
Theo quyết định của người dùng ngày 08/12/2026, báo cáo hiện địa chỉ mạng thật của cụm.
Ảnh K8s-Hub, Jenkins và Argo CD được chụp ngày 09/12/2026 bằng tài khoản người dùng cấp, chỉ xem, không thay đổi gì;
mật khẩu không nằm trong repo.
Tên đề tài, nhóm sinh viên, giảng viên hướng dẫn và niên khóa trên bìa do người dùng cung cấp ngày 09/12/2026.
Không bao gồm mã nguồn ứng dụng, giá trị bí mật (mật khẩu, token, khóa API, nội dung Secret), bản sao
lưu VP hay file build tạm.
