# Đánh giá K8s-Hub trên bộ bài AIOpsLab

Ghi chép nội bộ của lần đánh giá dùng trong Mục 3.10 của báo cáo. K8s-Hub được chấm trên các bài định vị lỗi
(localization) của **AIOpsLab** (Microsoft, MLSys 2025, mã nguồn MIT). Đề bài, mã tạo lỗi, đáp án và hàm chấm là
của AIOpsLab; nhóm chỉ viết agent gọi K8s-Hub và thay vài bước cài đặt cho hợp với `lab1`.

## Phiên bản

| Thành phần | Phiên bản |
|---|---|
| AIOpsLab | `microsoft/AIOpsLab` commit `576c3f080c7ae2459a972afd4a2f8d5f01828430` |
| Ứng dụng của AIOpsLab | `xlab-uiuc/aiopslab-applications` commit `8038be6b4989c647126f27715acc591c47133c2d` (commit submodule mà AIOpsLab ghim) |
| K8s-Hub | `c219610` trên `lab1` (namespace `k8s-hub`), build trên máy phát triển, triển khai qua GitOps và Argo CD. Giữa đợt chạy, lab1 lên `2583448` (thêm bản đồ dịch vụ; từ bài `scale_pod_zero`), `61dabcb` (khóa thực thể bị che khi lưu; từ bài `misconfig_app`), `c66e8c2` (gỡ bản đồ dịch vụ theo yêu cầu người dùng; từ bài `wrong_bin_usage`), `4124911` (đồ thị nhân quả vẽ trên các tài nguyên, lưu thêm `graph.resources`; từ bài `pod_failure`) rồi `fe41ac1` (đồ thị luôn vẽ mọi sự kiện; từ bài `container_kill`). Các bản này chỉ đổi phần hiển thị và dữ liệu lưu kèm, phần xếp hạng và báo cáo LLM giống hệt `c219610` |
| Mô hình của báo cáo | `openai/gpt-oss-120b` qua OpenRouter |
| Runner | ảnh `aiopslab-runner` dựng từ `Dockerfile` ở đây: Python 3.11, kubectl v1.37.0, Helm v3.19.0, phụ thuộc theo `poetry.lock` của AIOpsLab (bỏ nhóm `clients`, `dev`) |

## Cách chạy

```bash
docker build -t aiopslab-runner -f danh-gia-aiopslab/Dockerfile <bản clone AIOpsLab>
# bản clone: aiopslab-applications/ ở commit trên; aiopslab/config.yml có k8s_host: localhost
AIOPSLAB=<bản clone> K8SHUB_EMAIL=... K8SHUB_PASSWORD=... \
  bash danh-gia-aiopslab/run_all.sh <mã bài> ... >> danh-gia-aiopslab/results/run.log 2>&1
```

`run_all.sh` chạy từng bài trong một container riêng, gắn kubeconfig `lab1` ở chế độ chỉ đọc. Trước mỗi bài, script
chờ áp lực I/O của nút (trung bình 60 giây) dưới 35% và namespace của bài trước đã xóa xong.

## Agent

`run_aiopslab.py` đăng ký với Orchestrator của AIOpsLab một agent có `get_action()`:

1. chờ 120 giây sau khi AIOpsLab tạo lỗi (lỗi Chaos Mesh của AIOpsLab kéo dài 200 giây với `container_kill`, 100
   giây với `pod_failure`, `pod_kill`; các lỗi sửa đối tượng Kubernetes còn tới khi AIOpsLab khôi phục);
2. gọi `POST /rca/runs` của K8s-Hub cho namespace của bài, cửa sổ 6 phút, có báo cáo LLM;
3. nộp `submit(["<dịch vụ>"])`, với dịch vụ là của nguyên nhân hạng 1 trong namespace ứng dụng (tên Deployment;
   Pod được quy về Deployment).

Hàm `eval()` của bài AIOpsLab chấm câu trả lời này và ghi kết quả vào `results/aiopslab/<session>.json`. Dịch vụ của
nguyên nhân gốc mà báo cáo LLM chọn được chấm thêm bằng `is_exact_match` và `is_subset` của AIOpsLab (cùng công thức
với hàm chấm định vị), ghi ở trường `llm_graded` của `results/<mã bài>.json`.

## Sai khác so với AIOpsLab gốc

Mã AIOpsLab không bị sửa; `run_aiopslab.py` thay các bước sau lúc chạy:

1. Không cài OpenEBS: `lab1` đã có StorageClass mặc định `local-path`.
2. Không cài Prometheus riêng của AIOpsLab: node-exporter của nó trùng cổng 9100 với hệ đang chạy; hàm chấm không
   đọc Prometheus này.
3. Không cài Chaos Mesh 2.6.2: dùng Chaos Mesh 2.8.9 sẵn có (cùng CRD `chaos-mesh.org/v1alpha1`). Namespace ứng
   dụng được gắn `chaos-mesh.org/inject=enabled` vì bản trên `lab1` chỉ tạo lỗi trong namespace có chú thích này.
4. Kết nối Docker thành tùy chọn: `VirtualizationFaultInjector` mở client Docker nhưng các lỗi Kubernetes không dùng.
5. Sau khi ứng dụng sẵn sàng, chạy liên tục chính script tải wrk2 của AIOpsLab cho ứng dụng đó, cùng tốc độ 10 yêu
   cầu/giây, 4 phút làm nóng rồi suốt thời gian có lỗi. Tải ngắn của AIOpsLab sau khi tạo lỗi vẫn chạy như gốc.
6. HotelReservation request 50m CPU mỗi Pod thay vì 100m (giữ limit 1000m). Lần chạy thử đầu tiên với 100m: nút bị
   request 96% CPU, Pod mới của `geo` (bài image lỗi) không được xếp lịch nên lỗi không xảy ra; lần đó bỏ, lưu ở
   `results/trial/`.
7. Thời gian chờ ứng dụng sẵn sàng 900 giây thay vì 300 giây (ổ HDD chậm).
8. SocialNetwork: container khởi tạo của `nginx-thrift` và `media-frontend` clone DeathStarBench bằng
   `--depth 1 --filter=blob:none --sparse` và chỉ lấy các thư mục chart cần chép (`socialnetwork-lab1.yaml`, truyền
   vào `helm install` của AIOpsLab bằng `-f`). Cùng repo, cùng nhánh `master` như chart; bản gốc clone cả repo và hết
   thời gian chờ vì `lab1` tới một số địa chỉ GitHub chỉ 44-165 KB/s.

Trong lúc chạy: Sock Shop đã gỡ, Jenkins tạm scale về 0 (StatefulSet `jenkins/jenkins`, trả lại 1 sau khi xong).

## Các lần chạy

- `results/trial/`: lần chạy thử bài `misconfig_app_hotel_res-localization-1` với request CPU gốc (lỗi không xảy ra,
  xem mục 6 ở trên). Bỏ.
- `results/b6ca0aa/`: hai bài đầu trên K8s-Hub `b6ca0aa`. Bài `wrong_bin_usage` trượt với lượt chẩn đoán rỗng:
  `frontend` từ 0 lên khoảng 400 dòng lỗi mỗi phút nhưng Loki chỉ trả 2 mẫu (không có mẫu cho bước không có dòng lỗi).
  Sửa: `4d77497` (điền 0 cho bước không có mẫu, đếm theo bước 15 giây; tỷ lệ 5xx cũng điền 0).
- `results/4d77497/`: bài `wrong_bin_usage` trên `4d77497`: nay thấy `LogErrorSpike` của `frontend` nhưng nộp
  `frontend` (sai). Hai nguyên nhân chung: Deployment xóa rồi apply lại không để lại sự kiện thay đổi; HotelReservation
  không có cạnh gọi nào nên không luật nào nối lỗi của `frontend` về `profile`. Sửa: `1fcb160` (Deployment tạo trong
  cửa sổ là `Rollout` yếu; quan hệ `unmapped_peers` và 6 luật nối thay đổi của workload bên cạnh khi chưa biết gọi ai).
- `results/1fcb160/`: trên `1fcb160`, bốn bài HotelReservation đúng (`wrong_bin_usage`, `pod_failure`, `pod_kill`,
  `container_kill`); bài `k8s_target_port-misconfig-localization-1` sai (nộp `nginx-thrift`). Hai nguyên nhân chung:
  K8s-Hub không ghi nhận việc sửa một Service; log `connect() <Host: user-service Port: 9090>: Connection refused` có
  tên Service nhưng không được đọc thành cạnh gọi. Sửa: `26d05ad` (sự kiện `ServiceChange`, kèm targetPort mà Pod không
  khai báo; 5 luật `service-edit-*`; tên Service đứng sau nhãn `Host:`/`host=`/`connect to`... trong log lỗi).
- `results/26d05ad/`: bài `k8s_target_port-misconfig-localization-1` vẫn sai: đã có `ServiceChange` của `user-service`
  ("targetPort 9999 is not a port of its pods") nhưng `nginx-thrift` chỉ có cạnh tới `jaeger`, `kube-dns`. Nguyên nhân
  chung: SocialNetwork ghi các dịch vụ được gọi trong `service-config.json` (`"addr": "user-service"`), K8s-Hub chỉ đọc
  `host:port`, URL, tên có dấu chấm; dòng log nêu tên Service (`Connection refused`) không có chữ error. Sửa:
  `3b9b05c` (giá trị sau khóa host/addr/server... trong cấu hình là tên máy; mẫu dòng lỗi thêm refused, unreachable).
- `results/3b9b05c/`: hai lần đầu hỏng ở bước dựng SocialNetwork (`clone-timeout/`: container khởi tạo clone cả repo
  DeathStarBench, lab1 tới một số địa chỉ GitHub chỉ 44-165 KB/s; sửa bằng thay đổi cài đặt 8). Lần sau, bài
  `k8s_target_port-misconfig-localization-1` vẫn sai: đã có cạnh `compose-post-service → user-service` từ log, nhưng
  triệu chứng `ErrorRateSpike` của `nginx-thrift` chỉ biết gọi `kube-dns`, `jaeger`, nên luật dự phòng bị tắt. Sửa:
  `c219610` (cạnh tới kube-system và bộ thu trace không tính là đã biết workload gọi ai).
- `results/*.json`, `results/aiopslab/`: lần chạy dùng cho báo cáo, cả 10 bài, xếp hạng của `c219610` (06:53-09:24 UTC
  ngày 11/12/2026). Nhật ký `*.log` của các lần chạy chỉ lưu trên máy chạy (`.gitignore`).

Từ lần chạy trên `4d77497`, mỗi bài trượt được dừng lại để tìm nguyên nhân chung, sửa K8s-Hub (có test), triển khai rồi
chạy lại; không sửa theo riêng một bài.

## Chọn bài

Chỉ các bài **định vị** (localization) chạy được trên `lab1`, không cần `kubectl exec` (bỏ `revoke_auth_*`,
`user_unregistered_*`), không cần nhiều nút hay Docker. Astronomy Shop bỏ vì nặng và chart không ghim phiên bản.

Bỏ thêm `network_loss_hotel_res-localization-1` và `network_delay_hotel_res-localization-1`: lỗi mạng chỉ thấy qua
request, mà Beyla không đọc được request HTTP/gRPC của HotelReservation (log Alloy: `instrumenting process
cmd=/go/bin/frontend type=go`, nhưng binary trong `yinfangchen/hotelreservation:latest` build bằng Go 1.17.3, đã bỏ
`.symtab`, gRPC chép vào `vendor/`; Prometheus chỉ có `db_client_*` cho namespace này). Muốn đo phải build lại image
của bộ bài.
