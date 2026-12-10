# Đánh giá RCA của K8s-Hub bằng Chaos Mesh

Thư mục này chứa cấu hình, kịch bản và kết quả của lần đánh giá phần phân tích nguyên nhân gốc (RCA)
của K8s-Hub bằng lỗi tạo bởi Chaos Mesh trên `lab1`. Báo cáo dùng kết quả này ở Mục 3 (đánh giá trên
lab1) và mô tả môi trường ở Mục 4.4 (môi trường tạo lỗi bằng Chaos Mesh).

| Tệp | Nội dung |
|---|---|
| `chaos-mesh/values.yaml` | Giá trị Helm khi cài Chaos Mesh 2.8.9 (bản sao của `~/chaos-mesh-values.yaml` trên lab1) |
| `sock-shop/sock-shop.yaml` | Sock Shop lấy từ `microservices-demo/deploy/kubernetes/complete-demo.yaml`, đầu tệp ghi các chỗ đã sửa |
| `sock-shop/load-generator.yaml` | Bộ sinh tải theo luồng mua hàng của Locust file gốc, chỉ dùng thư viện chuẩn Python |
| `sock-shop/sock-shop-b.yaml`, `sock-shop/load-generator-b.yaml` | Bản thứ hai giống hệt cho luồng chạy song song, namespace `sock-shop-b` (front-end dùng ClusterIP) |
| `run_eval.py` | Script chạy đánh giá: tạo lỗi, gọi API chẩn đoán của K8s-Hub, ghi kết quả (bảng tổng hợp tự động chỉ để tham khảo) |
| `results/` | Kết quả: một dòng JSON mỗi trường hợp (`.jsonl`), siêu dữ liệu (`-meta.json`), tổng hợp (`-summary.json`, `.md`) |

## Môi trường

- Chaos Mesh 2.8.9, namespace `chaos-mesh`, cài ngày 10/12/2026:
  `helm upgrade --install chaos-mesh chaos-mesh/chaos-mesh -n chaos-mesh --create-namespace --version 2.8.9 -f ~/chaos-mesh-values.yaml`.
  Tùy chọn `enableFilterNamespace` bật, nên Chaos Mesh chỉ tạo lỗi trong namespace có chú thích
  `chaos-mesh.org/inject=enabled`. Chỉ `sock-shop` có chú thích này (namespace `sock-shop-b` của lần thử hai
  luồng đã bị xóa).
- Sock Shop trong namespace `sock-shop`, front-end ở NodePort 30001. Chaos Dashboard ở NodePort 32333.
  Bộ sinh tải bản 3 (`sock-shop/load-generator.yaml`): mỗi vòng tự bắt lỗi của nó, để một phản hồi lỗi của
  `front-end` không làm dừng hẳn luồng đặt hàng.
- Beyla được Alloy scrape mỗi 10 giây (`deploy/observability/alloy-values.yaml` của K8s-Hub, helm revision 10),
  thay cho 60 giây mặc định.
- Hệ thống được đánh giá là K8s-Hub đang chạy trên lab1. Script chỉ gọi API như trang web, không sửa K8s-Hub.
  Lần chạy dùng cho báo cáo (`results/20261210-final5.*`) chạy trên `b6ca0aa` (image build trên máy phát triển,
  triển khai qua GitOps và Argo CD; meta ghi image đang chạy).

## Thiết kế

- 5 loại lỗi × 3 dịch vụ (`carts`, `catalogue`, `orders`) = 15 trường hợp một lỗi, cộng 3 trường hợp hai lỗi
  cùng lúc trên hai dịch vụ. Thứ tự xáo trộn với hạt giống cố định 2026; lần chạy cuối chạy s02–m03 trước, s01 sau.
- Loại lỗi: stress CPU (StressChaos, 2 worker, tải 100%), stress bộ nhớ (StressChaos, chiếm thêm bộ nhớ tới
  khoảng 97% giới hạn), pod hỏng (PodChaos `pod-failure`), trễ mạng (NetworkChaos 300 ms ± 50 ms),
  mất gói (NetworkChaos 50%).
- Mỗi trường hợp: lỗi tác động 3 phút, rồi hai lượt chẩn đoán với cửa sổ 6 phút (3 phút trước lỗi, 3 phút lỗi):
  lượt `front-end` không có báo cáo AI, lượt cả namespace có báo cáo AI (OpenRouter, `openai/gpt-oss-120b`).
  Sau đó xóa thí nghiệm. Trường hợp kế tiếp chỉ tạo lỗi sau ít nhất 5 phút kể từ khi xóa thí nghiệm và 3 phút
  kể từ khi ứng dụng hồi phục.
- Cửa sổ sạch: trước mỗi lần tạo lỗi, script chờ mọi Deployment sẵn sàng và không container nào bị giới hạn CPU
  quá 25% số chu kỳ (1 phút gần nhất); ngay trước khi tạo lỗi, kiểm tra lại trên cả 3 phút trước đó và lùi lịch,
  tối đa 6 lần (JVM khởi động lại sau pod hỏng hoặc OOM bị giới hạn CPU khoảng 20 phút).
- Tải nền ổn định: script chờ `/readyz` trả `ok` và PSI I/O của node (avg60) dưới 35%; node đã bận thì lần tạo lỗi
  lùi thêm 6 phút. Trường hợp có kube-apiserver khởi động lại, chẩn đoán không `completed` hoặc lỗi không
  `AllInjected` bị loại (ghi vào `results/<tên>-invalid.jsonl`) và chạy lại sau, tối đa ba lần.
- Lệnh `kubectl` được thử lại khi gặp lỗi tạm thời của API/etcd (lab1 để etcd trên ổ HDD).
- Chấm ở mức dịch vụ như RCAEval (Pham et al., 2025): AC@1, AC@3, Avg@3. K8s-Hub lưu 3 nguyên nhân đầu nên k ≤ 3.
  Với hai lỗi, AC@k = số nguyên nhân thật trong k kết quả đầu chia cho min(k, 2). Kiểm thêm loại sự kiện ở hạng đó.
- Các cách xếp hạng được chấm: K8s-Hub (hai lượt), K8s-Hub + LLM (nguyên nhân gốc AI chọn lên đầu, bác bỏ xuống
  cuối; không chọn nguyên nhân gốc thì tính là không tìm thấy), BARO dùng riêng (theo dịch vụ, top 5), và hai cách
  đơn giản trên cùng tập sự kiện: chỉ hệ số ưu tiên theo loại, và sự kiện sớm nhất.
- **Điểm trong báo cáo do nhóm chấm tay từng trường hợp** (đọc danh sách nguyên nhân, danh sách dịch vụ của BARO,
  báo cáo AI). `-summary.json` và `.md` do script sinh chỉ để tham khảo nhanh.

## Kết quả dùng trong báo cáo (`results/20261210-final5.*`)

- 20:27–23:45 UTC ngày 10/12/2026, app `b6ca0aa`, 18 trường hợp, tất cả xong ở lần đầu (không có tệp `-invalid`).
- 15 lỗi đơn (chấm tay): K8s-Hub AC@1 0,93, AC@3 1,00 ở cả hai lượt (đúng loại ở hạng 1: 12/15);
  K8s-Hub + LLM AC@1 0,80; BARO dùng riêng AC@1 0,40 (front-end) và 0,27 (namespace); hệ số ưu tiên 0,67;
  sự kiện sớm nhất 0,73. Bảng từng trường hợp ở Mục 3.10.1 của báo cáo.
- 3 trường hợp hai lỗi: lượt namespace và K8s-Hub + LLM có cả hai dịch vụ trong 3 kết quả đầu ở cả 3 trường hợp.

Các lần chạy trung gian trong ngày (`20261210-baro*`, `-eval`, `-final`, `-final2`, `-final3`, `-final4`) chạy trên
các bản K8s-Hub trước `b6ca0aa`. Chúng chỉ dùng để tìm lỗi và sửa (bảng "Các vấn đề phát hiện khi chạy thử" của
báo cáo), không đưa số liệu vào báo cáo. `-final3` dừng tay sau s09 vì bước chờ cửa sổ sạch chạy trước khi JVM của
`carts` khởi động lại; `-final4` chạy trên ba bản liên tiếp (`0105dfc`, `6769fad`, `bf701ca`) nên được chạy lại
toàn bộ thành `-final5`.

## Lần chạy thử (`results/20261210-pilot.*`)

Lần chạy đầu (02:09–02:20 UTC ngày 10/12/2026) dừng sau trường hợp `s01`. Bản đầu của bộ sinh tải cho cả ba luồng
dùng chung giỏ hàng của tài khoản demo và đặt mọi sản phẩm. Dịch vụ `payment` của Sock Shop từ chối đơn trên
100,00 (log `orders`: "Payment declined: amount exceeds 100.00"), nên khoảng 1/8 số đơn bị trả HTTP 406 (51 lần
trong 10 phút). Lỗi do chính bộ sinh tải gây ra này xuất hiện thành sự kiện `DownstreamErrors` trên `orders` và
`front-end` trong mọi cửa sổ phân tích, đứng trên nguyên nhân thật của `s01` (`CpuThrottling` trên `carts`, hạng 3).
Bộ sinh tải được sửa thành bản 2 (một luồng mua hàng, chỉ đặt sản phẩm có giá ≤ 95) và lần chạy chính bắt đầu lại
từ đầu. Kết quả `s01` của lần chạy thử được giữ để đối chiếu, không tính vào kết quả chính.

Lần chạy thử thứ hai (`results/20261210-pilot2.*`, 02:24–02:41 UTC) cũng dừng sau `s01`. Ở tải khoảng 20 yêu cầu/giây,
`front-end` (Node.js, giới hạn CPU 300m theo manifest gốc) bị giới hạn CPU ở 29–31% số chu kỳ CFS khi chưa tạo lỗi
(Prometheus, 02:25–02:35 UTC), vượt ngưỡng 25% của detector. Vì vậy, sự kiện `CpuThrottling` trên `front-end` có
trong mọi cửa sổ và đứng hạng 1 ở `s01`, trên nguyên nhân thật (`CpuThrottling` trên `carts`, hạng 2). `front-end`
không phải dịch vụ bị tạo lỗi, nên giới hạn CPU của nó được nâng lên 1000m (ghi chú trong `sock-shop.yaml`).

Lần chạy một luồng (`results/20261210-single.*`, 02:49–03:06 UTC) có trạng thái nền sạch và xong `s01`
(cả hai lượt chẩn đoán xếp `CpuThrottling` trên `carts` ở hạng 1). Lần chạy này được dừng để thử hai luồng song
song theo yêu cầu của người dùng.

Lần thử hai luồng (`results/20261210-a-*`, `20261210-b-*`, 03:55–04:20 UTC) dùng thêm bản thứ hai
`sock-shop/sock-shop-b.yaml` (dựng từng nhóm Pod 03:08–03:26 UTC). Khi chưa tạo lỗi, PSI I/O của node tăng từ
khoảng 20% (một bản) lên khoảng 30% (hai bản). Khi hai luồng cùng tạo lỗi và chẩn đoán, PSI I/O lên 73% (04:15 UTC),
kube-apiserver khởi động lại hai lần (941 → 943), controller-manager tám lần, và cả hai script dừng vì API từ chối
kết nối; không trường hợp nào được lưu. `sock-shop-b` được scale về 0. Các lần chạy sau đó dùng một bản Sock Shop với các kiểm tra tải nền ở trên.

## Chạy lại

```bash
cd danh-gia-chaos
K8SHUB_EMAIL=<email> K8SHUB_PASSWORD=<mật khẩu> python -u run_eval.py --name <tên> [--resume]
python run_eval.py --name <tên> --summary-only     # chỉ tính lại bảng tổng hợp
```

Script ghi vào cụm (thí nghiệm Chaos Mesh trong `sock-shop`) và tạo các lượt chẩn đoán trong K8s-Hub.
Mật khẩu chỉ nằm trong biến môi trường của tiến trình, không được ghi ra tệp.
