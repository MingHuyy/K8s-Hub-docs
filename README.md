# K8s-Hub docs

Tài liệu đồ án K8s-Hub: báo cáo LaTeX, sơ đồ PlantUML và project Visual Paradigm chỉnh sửa được.
Repo này chỉ chứa tài liệu và công cụ hỗ trợ dựng sơ đồ, không chứa mã nguồn ứng dụng.

## Mở nhanh

- [Báo cáo PDF](latex/main.pdf): 68 trang gồm 23 hình; đã rà soát hướng trang ngày 06/12/2026.
- [Nguồn LaTeX chính](latex/main.tex) và các tệp `chuong-*.tex` trong `latex/`.
- [Project Visual Paradigm](uml/K8s-Hub.vpp): 26 sơ đồ, gồm 2 sơ đồ cũ và 24 sơ đồ báo cáo BC 01–BC 24.
- [Nguồn PlantUML của báo cáo](uml/BaoCao/PlantUML/): 24 tệp `.puml`.
- [Danh mục sơ đồ](uml/BaoCao/diagram-index.json).
- [Đối chiếu nghiệp vụ và mã nguồn](latex/DOI-CHIEU.txt).

## Cấu trúc

```text
latex/
  main.tex, chuong-*.tex       Nguồn báo cáo
  main.pdf                    Bản PDF để review
  figures/                    Hình PDF vector và SVG dùng trong báo cáo
  schema-reference.json       Metadata lược đồ cơ sở dữ liệu
  DOI-CHIEU.txt, HUONG-DAN.txt Ghi chú đối chiếu và biên dịch
uml/
  K8s-Hub.vpp                 Project VP chính, chỉnh sửa được
  BaoCao/
    PlantUML/                 Nguồn sơ đồ hiện tại của báo cáo
    NativeExports/            SVG xuất trực tiếp từ VP
    bao-cao-native.xml        Mô hình trao đổi XML của VP
    tools/                    Công cụ hỗ trợ dựng XML và mô hình tham chiếu
  K8s-Hub-6-diagrams.vpp      Bộ 6 sơ đồ ở giai đoạn trước
  PlantUML/                   Nguồn và SVG của bộ 6 sơ đồ giai đoạn trước
```

`uml/BaoCao/PlantUML/` là bộ nguồn hiện tại dùng cho báo cáo. Bộ 6 sơ đồ ở giai đoạn trước được giữ để tham khảo lịch sử, không dùng thay cho bộ đã rà soát.

## Biên dịch báo cáo

Cần XeLaTeX hoặc Tectonic, cùng các font **Times New Roman**, **Arial**, **Consolas**.
Hình đã được đưa vào repo, nên không cần render lại UML khi chỉ biên dịch LaTeX.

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

Mở `uml/K8s-Hub.vpp` bằng Visual Paradigm 18.0 để sửa trực tiếp các phần tử UML/ERD.
Nguồn PlantUML nằm ở `uml/BaoCao/PlantUML/`; hình render sạch nằm ở `latex/figures/`.
Báo cáo dùng 23 hình: ERD lõi tổng thể BC 16 được tách thành BC 23 và BC 24 khi đưa vào PDF để dễ đọc.

Có thể render SVG cục bộ bằng Java và PlantUML JAR đã cài trên máy:

```powershell
java -Djava.awt.headless=true -jar "<duong-dan-plantuml.jar>" -charset UTF-8 -tsvg -o "../../../latex/figures" "uml/BaoCao/PlantUML/*.puml"
```

Lệnh này chỉ cập nhật SVG. Khi thay đổi sơ đồ, cần tạo lại PDF vector tương ứng trong `latex/figures/` trước khi biên dịch báo cáo, vì LaTeX đang chèn các tệp PDF.
Công cụ `uml/BaoCao/tools/build_native_vp.py` tạo lại XML trao đổi; XML dùng các định danh bảng của project VP đã có. Không dùng nó thay cho thao tác lưu thay đổi đang chỉnh sửa trong VP.

VP trên máy dựng sơ đồ đang ở chế độ Evaluation, nên SVG trong `NativeExports/` có watermark.
Hình trong báo cáo được render độc lập từ PlantUML; không chỉnh sửa watermark của bản xuất VP.

## Phạm vi nội dung

Báo cáo được đối chiếu với mã nguồn K8s-Hub tại commit `d4919eb` và quyển mẫu đã cung cấp.
Chương 3 hiện trình bày phương pháp đánh giá; không khẳng định các kết quả thực nghiệm chưa chạy.
Không bao gồm bìa, mã nguồn ứng dụng, cấu hình môi trường, bản sao lưu VP hay file build tạm.
