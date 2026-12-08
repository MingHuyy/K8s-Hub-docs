# K8s-Hub docs

Tài liệu đồ án K8s-Hub: báo cáo LaTeX, sơ đồ PlantUML và project Visual Paradigm chỉnh sửa được.
Repo này chỉ chứa tài liệu và công cụ hỗ trợ dựng sơ đồ, không chứa mã nguồn ứng dụng.

## Mở nhanh

- [Báo cáo PDF](latex/main.pdf): 109 trang, 35 hình, 52 bảng, 17 đoạn mã; biên dịch bằng Tectonic 0.17.0
  ngày 08/12/2026. Chương 1–4 đã được rà lại theo bản đang chạy trên `lab1` (app `b9d406d`).
- [Nguồn LaTeX chính](latex/main.tex) và các tệp `chuong-*.tex` trong `latex/`.
- [Project Visual Paradigm](uml/K8s-Hub.vpp): 31 sơ đồ, gồm 2 sơ đồ cũ, BC 01–BC 24 và BC 25–BC 29 của Chương 4.
- [Nguồn PlantUML của báo cáo](uml/BaoCao/PlantUML/): 24 tệp `.puml`.
- [Danh mục sơ đồ](uml/BaoCao/diagram-index.json).
- [Đối chiếu nghiệp vụ và mã nguồn](latex/DOI-CHIEU.txt).

## Cấu trúc

```text
latex/
  main.tex, chuong-*.tex       Nguồn báo cáo
  main.pdf                    Bản PDF để review
  figures/                    Hình PDF vector và SVG dùng trong báo cáo
  figures/screens/            Ảnh chụp màn hình thật của lab1 (Chương 4)
  schema-reference.json       Metadata lược đồ cơ sở dữ liệu
  DOI-CHIEU.txt, HUONG-DAN.txt Ghi chú đối chiếu và biên dịch
uml/
  K8s-Hub.vpp                 Project VP chính, chỉnh sửa được
  BaoCao/
    PlantUML/                 Nguồn sơ đồ hiện tại của báo cáo
    NativeExports/            SVG xuất trực tiếp từ VP
    bao-cao-native.xml        Mô hình trao đổi XML của VP
    tools/                    Công cụ hỗ trợ dựng XML; build_vp_ch4.py và vp_ch4.py cho BC 25–29
  K8s-Hub-6-diagrams.vpp      Bộ 6 sơ đồ ở giai đoạn trước
  PlantUML/                   Nguồn và SVG của bộ 6 sơ đồ giai đoạn trước
Đồ án final KHÔNG CHỈNH SỬA !/ Quyển của khóa trước, chỉ để tham khảo bố cục (không sửa)
```

`uml/BaoCao/PlantUML/` là bộ nguồn hiện tại dùng cho báo cáo. Bộ 6 sơ đồ ở giai đoạn trước được giữ để tham khảo lịch sử, không dùng thay cho bộ đã rà soát.

## Biên dịch báo cáo

Cần XeLaTeX hoặc Tectonic, cùng các font **Times New Roman**, **Arial**, **Consolas**.
Hình đã được đưa vào repo, nên không cần render lại UML khi chỉ biên dịch LaTeX.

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

Mở `uml/K8s-Hub.vpp` bằng Visual Paradigm 18.1 để sửa trực tiếp các phần tử UML/ERD.
Nguồn PlantUML nằm ở `uml/BaoCao/PlantUML/`; hình render sạch nằm ở `latex/figures/`.
Chương 1–3 dùng 23 hình: ERD lõi tổng thể BC 16 được tách thành BC 23 và BC 24 khi đưa vào PDF để dễ đọc.
Chương 4 dùng 12 hình: 5 sơ đồ BC 25–29 vẽ trong VP và xuất bằng `uml/BaoCao/tools/vp_ch4.py`, 5 ảnh chụp
thật trong `latex/figures/screens/` và 2 khung giữ chỗ cho ảnh Jenkins, Argo CD (cần đăng nhập để chụp).

Có thể render SVG cục bộ bằng Java và PlantUML JAR đã cài trên máy:

```powershell
java -Djava.awt.headless=true -jar "<duong-dan-plantuml.jar>" -charset UTF-8 -tsvg -o "../../../latex/figures" "uml/BaoCao/PlantUML/*.puml"
```

Lệnh này chỉ cập nhật SVG. Khi thay đổi sơ đồ, cần tạo lại PDF vector tương ứng trong `latex/figures/` trước khi biên dịch báo cáo, vì LaTeX đang chèn các tệp PDF.
Công cụ `uml/BaoCao/tools/build_native_vp.py` tạo lại XML trao đổi; XML dùng các định danh bảng của project VP đã có. Không dùng nó thay cho thao tác lưu thay đổi đang chỉnh sửa trong VP.

Hình 01–24 trong báo cáo được render độc lập từ PlantUML. Hình 25–29 của Chương 4 được xuất bằng Visual
Paradigm Community Edition 18.1 (`python uml/BaoCao/tools/vp_ch4.py`, thêm `--no-import` nếu chỉ xuất lại).
Bản CE không có chữ chìm nhưng luôn in dòng "Powered By Visual Paradigm Community Edition" ở mép dưới; script
giữ nguyên dòng này và dời nó xuống một dải trống thêm dưới hình để không đè lên sơ đồ. SVG gốc của VP nằm
trong `uml/BaoCao/NativeExports/`.

## Phạm vi nội dung

Chương 1–4 được đối chiếu với bản đang chạy trên `lab1` (app `b9d406d`, build Jenkins #6, GitOps `0fd28bf`);
dữ kiện cụm được đọc bằng lệnh chỉ đọc. Chương 4 chỉ trình bày luồng CI/CD thành công.
Chương 3 có kết quả đánh giá ban đầu lấy từ lần chạy `rca_eval` đã lưu ngày 08/10/2026; không chạy lại.
Theo quyết định của người dùng ngày 08/12/2026, báo cáo hiện địa chỉ mạng và toàn bộ tài nguyên trên cụm.
Không bao gồm bìa, mã nguồn ứng dụng, giá trị bí mật (mật khẩu, token, khóa API, nội dung Secret), bản sao
lưu VP hay file build tạm.
