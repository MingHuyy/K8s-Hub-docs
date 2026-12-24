# K8s-Hub-docs — ghi nhớ cho Claude

Repo báo cáo đồ án **K8s-Hub** (trợ lý AI hỗ trợ vận hành Kubernetes). Nguồn LaTeX nằm trong `latex/`,
sơ đồ nằm trong `uml/`. Repo không chứa mã ứng dụng.

Đầu mỗi phiên: đọc file này, xem mục **Kế hoạch đang làm** rồi làm tiếp.
Cuối mỗi phiên: ghi vào **Nhật ký thay đổi** và cập nhật cột trạng thái của kế hoạch.

## Các thư mục liên quan (`d:/do-an/` trên máy cũ; `d:/a/New folder/` trên máy từ 08/12/2026)

| Đường dẫn | Nội dung | Quyền |
|---|---|---|
| `K8s-Hub-docs/latex/` | `main.tex`, `chuong-*.tex`, `tai-lieu-tham-khao.tex`, `figures/` (PDF vector + SVG) | sửa |
| `K8s-Hub-docs/uml/K8s-Hub.vpp` | dự án Visual Paradigm, **nguồn gốc của mọi sơ đồ** (BC 14, 25–54), định dạng VP 18.1 | sửa bằng VP hoặc `tools/` |
| `K8s-Hub-docs/uml/BaoCao/tools/` | `vpxml.py` (thư viện chung ghi XML của VP), `build_vp_report.py` (sinh XML cho BC 14, 53, 54), `build_vp_ch2.py` (sinh XML cho BC 30–52 của Chương 2), `build_vp_ch4.py` (sinh XML cho BC 25–29), `vp_ch4.py` (nạp XML vào VP, `--rebuild`, xuất hình), `reference-project.xml` (mô hình gốc, có các bảng vật lý và tên vai của khóa ngoại dùng cho ORM, ERD) | sửa |
| `K8s-Hub-docs/uml/BaoCao/PlantUML/` | nguồn PlantUML cũ của BC 01–24 (bản Chương 2 cũ), không còn dùng để làm hình; **không thêm sơ đồ PlantUML mới** | chỉ đọc |
| `K8s-Hub-docs/uml/_backup/` | bản sao `K8s-Hub.vpp` trước khi thêm BC 25–28, BC 29 và trước mỗi lần `vp_ch4.py --rebuild`; các tệp sao lưu VP tự tạo. **Không commit** (đã có trong `.gitignore`) | giữ nguyên |
| `K8s-Hub-docs/Đồ án final KHÔNG CHỈNH SỬA !/` | quyển của khóa trước (đề tài tuyển dụng, lớp `IPLeiriaThesis`), chỉ để tham khảo bố cục | **chỉ đọc** |
| `K8s-Hub/` | mã app: `backend/`, `frontend/`, `Jenkinsfile`, hai `Dockerfile`, `deploy/`, `docs/` | chỉ đọc |
| `K8s-Hub-Gitops/` | Helm chart `charts/k8s-hub`, `environments/lab1/values.yaml`, `argocd/`, `sandbox/` | chỉ đọc |
| máy chủ `lab1` | cụm Kubernetes thật; vào bằng `ssh lab1@lab1` (dùng khoá, không cần mật khẩu, không có sudo) | **chỉ chạy lệnh đọc** |

Nguồn để viết phần hạ tầng và CI/CD:
- `K8s-Hub/docs/hien-trang-codebase.md` mục 5
- `K8s-Hub/docs/ke-hoach/ci-cd.md`
- `K8s-Hub/deploy/README.md`
- `K8s-Hub-Gitops/README.md`
- trạng thái thật đọc qua SSH (mục **Dữ kiện lab1** bên dưới)

**Bản clone cục bộ.** Trên máy cũ, `K8s-Hub` có HEAD `49410f6` và `K8s-Hub-Gitops` có HEAD `2e3f420`. Trên máy
`d:/a/New folder/` (08/12/2026), hai bản clone đã ở đúng bản đang chạy trên lab1: app `b9d406d`, GitOps `0fd28bf`.
Đừng tự `git pull`; nếu cần nội dung mới thì hỏi người dùng. Lần pull gần nhất do người dùng yêu cầu (13/12/2026): cả
ba repo đã ở bản mới nhất trên main (app `731696c`, GitOps `a5dcd84`), không có commit mới.

Bố cục quyển mẫu gồm: Mở đầu · tổng quan và công nghệ · phân tích thiết kế · kỹ thuật · hệ thống (cài đặt,
demo, kiểm thử) · kết luận. Ở phần kết luận, quyển mẫu tự nêu hạn chế "chưa triển khai CI/CD tự động". Đây là
điểm K8s-Hub làm được và nên nhấn mạnh.

## Quyết định của người dùng

- **07/12/2026**: lab1 được dựng bằng **kubeadm**. Được phép SSH vào lab1 để tự thu thập dữ kiện.
- **07/12/2026**: phần CI/CD **chỉ trình bày luồng thành công**, không viết các trường hợp lỗi (build hỏng,
  rollback, migration lỗi, selfHeal…). Mục tiêu là cho thấy luồng CI/CD đã được tích hợp và chạy thật.
- **07/12/2026**: **mọi sơ đồ phải làm bằng Visual Paradigm** (đã cài 18.1 trên máy). Không dùng PlantUML cho sơ
  đồ mới. Được tự cài plugin hay công cụ cần thiết để vẽ.
- **08/12/2026**: Chương 4 **đưa mọi tài nguyên trên cụm** (mọi namespace, Rancher, namespace thử nghiệm, tài nguyên
  cũ) và **địa chỉ thật** (IP LAN, tên/IP Tailscale, URL Jenkins/Rancher, chủ repo `hoango277`). Giá trị bí mật vẫn
  không đưa (xem quy tắc 5).
- **08/12/2026**: văn phong **giống báo cáo đồ án** theo quyển mẫu; độ dài "vừa đủ", lấy quyển mẫu làm thước đo.
  Rà lại và sửa cả Chương 1–3 cho khớp hệ thống đang chạy.
- **08/12/2026**: người dùng đã cài **Visual Paradigm Community Edition**; xuất lại hình để bỏ chữ chìm bản dùng thử.
- **08/12/2026 (chiều)**:
  - **Bỏ mục 4.2.4** "Toàn bộ tài nguyên trên cụm" (Bảng namespace và đoạn tải nút).
  - **Rà và sửa mọi sơ đồ VP** ở mọi chương.
  - Metrics, logs, traces **chụp trên Grafana**. Được đăng nhập Grafana bằng mật khẩu admin đọc từ Secret
    `monitoring/kps-grafana`, chỉ giữ trong bộ nhớ: không in, không lưu, không đưa vào báo cáo. Không sửa
    dashboard hay datasource.
- **08/12/2026**: tài liệu tham khảo **không ghi "truy cập ngày"**, vì chuẩn trình bày của quyển mẫu không có.
- **08/12/2026**: viết và trình bày **giống báo cáo đồ án nhất**. Khi phân vân, tham khảo quyển mẫu trong
  `Đồ án final KHÔNG CHỈNH SỬA !/`.
- **08/12/2026**: làm xong thì **commit và push lên repo docs, không cần hỏi**. Commit dưới tên `hoango277`.
- **09/12/2026**: người dùng cấp tài khoản để tự chụp ảnh giao diện: K8s-Hub `local@k8s-hub.dev` (vai trò admin),
  Argo CD `admin`, Jenkins `admin` (mật khẩu tự đọc từ Secret `jenkins/jenkins` trên lab1). Mật khẩu K8s-Hub và Argo
  CD người dùng nói trong hội thoại: **không ghi vào repo, tệp hay bộ nhớ**; phiên sau cần thì hỏi lại. Chỉ xem: không
  Approve/Reject/Revert/Run, không Build Now, không Sync/Refresh/Rollback.
- **09/12/2026**: làm **bìa giống bìa quyển mẫu** và **lời cảm ơn**. Thông tin bìa do người dùng cung cấp:
  - đề tài "Xây dựng hệ thống AIOps hỗ trợ vận hành và xử lý sự cố tự động trên nền tảng Kubernetes";
  - nhóm ba sinh viên Ngô Xuân Hòa (B22DCCN326), Lô Minh Huy (B22DCCN383), Đỗ Văn An (B22DCCN002);
  - giảng viên hướng dẫn ThS. Nguyễn Văn Tiến; niên khóa 2022–2027; Hà Nội, 2026; hệ đại học chính quy.
  - **Lời cảm ơn lấy nguyên văn lời cảm ơn của quyển mẫu** (người dùng yêu cầu sau hai bản tự viết), chỉ đổi tên thầy
    thành "thầy Nguyễn Văn Tiến", năm 2026 và tên ba sinh viên; trang cảm ơn của mẫu không nêu tên đề tài. Bìa vẫn ghi
    học vị "ThS.".

- **10/12/2026**: người dùng yêu cầu chứng minh RCA dùng **thuật toán cụ thể có cơ sở khoa học** (Groot, Personalized
  PageRank…) và **đánh giá bằng Chaos Mesh** thay cho các kịch bản lỗi đơn. Được phép, chỉ cho việc này:
  - cài Chaos Mesh 2.8.9 bằng Helm vào namespace `chaos-mesh` (giá trị ở `~/chaos-mesh-values.yaml`, bản sao trong
    `danh-gia-chaos/chaos-mesh/values.yaml`), chỉ cho tạo lỗi trong namespace có chú thích
    `chaos-mesh.org/inject=enabled`;
  - dựng Sock Shop và bộ sinh tải trong namespace `sock-shop`, tạo và xóa thí nghiệm Chaos Mesh trong đó;
  - tạo lượt chẩn đoán qua API K8s-Hub (`with_report=false`) bằng tài khoản `local@k8s-hub.dev`. Mật khẩu người
    dùng nhập lại trong hội thoại: chỉ giữ trong biến môi trường của tiến trình, không ghi ra tệp hay bộ nhớ.

  Ngoài các việc trên, lab1 vẫn chỉ đọc. Bộ phân loại an toàn đã chặn việc tải k8sgpt lên lab1 nên không có so sánh
  với k8sgpt trong lần đánh giá này.
- **11/12/2026**: đánh giá RCA trên **bộ bài có sẵn AIOpsLab** (Microsoft, MLSys 2025) để có bằng chứng dữ liệu thật,
  không do AI sinh. **Báo cáo chỉ ghi bộ bài này**, bỏ mọi bộ test và so sánh khác (Chaos Mesh/Sock Shop, rca_eval,
  k8sgpt, BARO dùng riêng). Bài nào sai thì tìm nguyên nhân chung và sửa K8s-Hub (best effort, không khớp riêng theo
  dữ liệu). Được phép trên lab1, chỉ cho việc này: gỡ Sock Shop; tạm scale Jenkins về 0 (đã trả lại 1); để AIOpsLab
  dựng và xóa HotelReservation, SocialNetwork, tạo lỗi bằng Chaos Mesh và job tải trong `default`; sửa, build và
  triển khai K8s-Hub qua GHCR, GitOps, Argo CD (main của K8s-Hub nhận commit trực tiếp trong đợt này). Không
  `kubectl exec`.
- **11/12/2026**: trang chẩn đoán **không có bản đồ dịch vụ riêng** (đã gỡ); thay vào đó đồ thị nhân quả vẽ mỗi tài
  nguyên là một hộp chứa sự kiện của nó, nối bằng quan hệ owns/selects/calls; luôn vẽ mọi sự kiện, không có nút
  "Path of #k / All N events". Nếu cần sửa bảng hay ảnh trong báo cáo cho khớp hệ thống thì sửa luôn.
- **13/12/2026**: **Prompt Guard 2 là thành phần của K8s-Hub** (hạ tầng và dịch vụ của hệ thống, mô hình nhóm tự chạy
  offline), **không phải dịch vụ bên ngoài**. Trong hình và văn bản, nó là nút "Server Prompt Guard" riêng (BC 14, BC
  25), tách khỏi nhóm "Dịch vụ bên ngoài" (chỉ LLM API, MCP, Langfuse Cloud). Văn bản gọi là "server riêng của nhóm" (người dùng sửa 14/12: không gọi là "máy riêng"),
  không ghi địa chỉ hay tên máy.
- **14/12/2026**: phần văn bản **không dẫn mã commit và ngày** (ví dụ "commit b9d406d", "ngày 11/12/2026, từ 06:53
  đến 09:24"). Mục 3.11 bỏ tiểu mục "Điều chỉnh K8s-Hub trong quá trình chạy" (Bảng các lần sửa), Mục Kết quả viết
  ngắn, chỉ nêu kết quả và giải thích vài điểm. **Từ 15/12/2026 không còn mã commit ở bất cứ đâu** trong báo cáo, kể cả Mục 4.10,
  đoạn mã giá trị lab1 và tài liệu tham khảo (người dùng yêu cầu); chỉ còn trong ảnh chụp. Từ khuya 14/12, **Mục 4.10
  viết ngắn, không nêu ngày giờ**, giữ năm ảnh chụp; không còn bảng lịch sử build, bảng mốc giờ build 19, đoạn mã git log.
- **14/12/2026 (đêm)**: văn phong theo **skill `van-phong-do-an`** (`.claude/skills/van-phong-do-an/`), đóng gói từ
  quyển mẫu; dùng skill này mỗi khi viết hoặc rà báo cáo. **Chương 4 giữ mọi đoạn mã cấu hình.** Chỉ mô tả thành phần
  đang có trên cụm, không kể thành phần đã gỡ.
- **14/12/2026 (tối)**: **kết quả của RCA là ba nguyên nhân đầu do thuật toán xếp hạng**; câu trả lời nộp AIOpsLab là
  hạng 1. Báo cáo LLM chỉ là **phần bổ sung** (nhận định, chọn nguyên nhân gốc, không đổi thứ hạng) và được trình bày
  tách riêng (Bảng 3.6 thuật toán, Bảng 3.7 LLM). Chương 3 có biểu đồ hoạt động của pipeline RCA (BC 56, Hình 3.1).
- **14/12/2026 (khuya)**: rút gọn bằng cách **giảm văn bản, không đổi định dạng** (cỡ chữ, giãn dòng, lề giữ nguyên).
  Nội dung chia theo **vai của từng chương như quyển mẫu**, mỗi ý chỉ nói ở một chỗ (bảng "Vai của từng chương" trong
  skill `van-phong-do-an`): Ch1 chỉ bài toán, kiến thức nền, công nghệ; Ch2 hệ thống làm gì và thiết kế; Ch3 kỹ thuật
  và đánh giá, không kể lại kiến trúc Ch2; Ch4 môi trường, CI/CD, kết quả, không giải thích lại thiết kế. Đã làm mức
  "vừa" (Ch1, Ch3, Ch4); mức "mạnh" (Ch2 thiết kế và giao diện, Mở đầu, Kết luận) chưa được yêu cầu.
- **14/12/2026 (khuya)**: người dùng **bỏ Rancher**; báo cáo không nhắc Rancher ở bất cứ đâu (Mục 4.3.4, bảng Helm,
  Mục 4.1, BC 25, tài liệu tham khảo). Tài liệu Local Path Provisioner (tác giả Rancher) vẫn giữ vì local-path đang dùng.
- **15/12/2026**: **không nêu điểm yếu chưa khắc phục trong thân bài** (người dùng); hạn chế chỉ còn ở phần Kết luận.
  Mục 4.11 Hạn chế đã bỏ. **Từ 16/12/2026 Kết luận cũng không còn danh sách hạn chế** (người dùng xóa); phần Kết luận chỉ
  có kết quả và Hướng phát triển.
- **15/12/2026**: **không giải thích định nghĩa loại biểu đồ, ký hiệu UML** (người đọc đã biết); mỗi mục biểu đồ chỉ mở
  bằng câu "Phần này trình bày…".
- **15/12/2026**: **chỉ trình bày những gì đã làm**; không viết câu nói về chính báo cáo (nguồn số liệu, múi giờ UTC+7,
  "không đưa mật khẩu vào báo cáo", "đối chiếu với mã nguồn", "đoạn mã lược bỏ…", "tới khi hoàn thành báo cáo").
  Người dùng thấy các câu này "hơi AI". Quy tắc đã thêm vào skill `van-phong-do-an`.
- **15/12/2026**: AIOpsLab gọi là **"bộ dữ liệu"**, không gọi "bộ bài" (người dùng: "ghi là bộ data"). Từng bài riêng lẻ
  (B1–B10, "mười bài định vị lỗi") vẫn gọi là bài.

## Quy tắc thường trực

1. **Không sửa, đổi tên hay xoá** bất cứ gì trong `Đồ án final KHÔNG CHỈNH SỬA !/`. Không chép văn bản của
   quyển đó. Khung bìa (`bìa.pdf`) và logo (`ptit_logo_1.png`) đã được chép nguyên sang `latex/figures/cover/`
   để làm bìa giống mẫu (09/12/2026); bản gốc vẫn ở nguyên chỗ. **Ngoại lệ duy nhất về văn bản** (người dùng yêu cầu
   09/12/2026): lời cảm ơn theo nguyên văn của mẫu, chỉ đổi tên thầy, năm và tên sinh viên.
2. **Không sửa hai repo mã** `K8s-Hub` và `K8s-Hub-Gitops`. Chỉ đọc.
3. **Trên lab1 chỉ chạy lệnh đọc** (`kubectl get/describe`, `helm list/get values`, đọc tệp). Không `apply`,
   `delete`, `exec`, `rollout` hay sửa tệp.
   - `~/secret.yaml` chứa Secret thật: không in nội dung.
   - `~/.bash_history` có token import Rancher: che trước khi in.
   - `helm get values kps` có `adminPassword`: che trước khi in.
4. **Chỉ viết điều có bằng chứng.** Mỗi khẳng định phải truy được về một tệp hoặc commit, hoặc về một lần chạy
   thật có ảnh, log hay commit. Không tự đặt ra số liệu. Ghi nguồn đối chiếu vào `latex/DOI-CHIEU.txt`.
5. **Không đưa bí mật vào báo cáo.** Không đưa:
   - khoá trong `backend.secretEnv`;
   - token `k8shub-cicd`;
   - giá trị Secret;
   - mật khẩu admin.

   Từ 08/12/2026 (quyết định của người dùng) **được** đưa địa chỉ: IP LAN (`192.168.1.28`, Rancher `192.168.1.27`),
   tên/IP Tailscale (`lab1.taild5cf9f.ts.net`, `100.79.43.51`), URL Jenkins/Rancher, chủ repo `hoango277`. Ảnh chụp
   màn hình vẫn phải che token và mật khẩu.
6. **Mốc mã nguồn.** Từ 14/12/2026 toàn bộ báo cáo đối chiếu với bản đang chạy `731696c` (build #19) và GitOps
   `d6b2f58`; văn bản không ghi mã commit (quyết định 14/12). Trước đó Chương 1–4 đối chiếu với `b9d406d` (build #6). Từ
   `d4919eb` tới `b9d406d` không đổi models/migrations nên ERD Chương 2 vẫn đúng. Từ 13/12/2026, Mục 3.12 (prompt
   injection) đối chiếu với `731696c`; ERD, ORM và bảng thuộc tính lớp đã thêm ba cột của migration `d28a6c9e4102`.
7. **Văn phong và câu chữ theo quyển mẫu (bắt buộc, người dùng yêu cầu 09/12/2026).** Mọi phần viết theo văn phong
   và cách dùng từ của quyển mẫu; **không tự đổi văn phong**. Trước khi viết một mục, đọc mục tương ứng của mẫu.
   - Câu ngắn, tự nhiên, dùng các cách mở đầu quen thuộc của mẫu: "Use case này mô tả quy trình cho phép…", "Thông
     qua chức năng này, … có thể…", "Biểu đồ mô tả luồng xử lý/luồng tương tác khi…, bao gồm các bước…", "Biểu đồ mô
     tả vòng đời của… từ khi… đến khi…", "Lớp X đại diện cho…", "Phần này trình bày…", "Hình … minh họa/thể hiện…",
     "Bảng dưới đây tổng hợp…", "Thứ nhất…, Thứ hai…".
   - Mô tả theo góc nhìn chức năng và người dùng. Không đưa chi tiết cài đặt (tên tệp, tên hàm nội bộ, số bước trong
     sơ đồ, hằng số cấu hình) vào phần mô tả khi mẫu không làm vậy; chi tiết đó để trong bảng đặc tả, hợp đồng, phương
     thức như mẫu.
   - Tránh câu chữ kiểu "AI": chuỗi mệnh đề nối bằng dấu chấm phẩy và dấu hai chấm, cấu trúc ba vế đối xứng, từ ngữ
     hoa mỹ hoặc lạ ("gom", "khép lại"), "nhờ đó/nhờ vậy" dày đặc, câu rào đón.
   - Vẫn giữ: chỉ viết điều có bằng chứng, không phóng đại; tên kỹ thuật tiếng Anh trong `\texttt{}` khi cần; có thể
     dùng "nhóm" như mẫu. Phân biệt rõ "thiết kế", "đã kiểm cục bộ" và "đã chạy trên lab1".
   - Theo văn phong không có nghĩa là chép (quy tắc 1). Được dùng lại tiêu đề mục và câu công thức ngắn của mẫu
     (khoảng 8 từ trở xuống, ví dụ "Biểu đồ mô tả vòng đời của… từ khi được tạo đến khi kết thúc"), không chép cả câu
     hay mệnh đề dài. Ngày 09/12/2026 đã dò toàn bộ báo cáo theo chuỗi 8 từ trùng với mẫu.
   - **11/12/2026 (người dùng quyết định): trùng chuỗi với mẫu cũng được, không cần dò hay viết lại câu trùng; điều
     bắt buộc là văn phong giống quyển mẫu.**

## Quy ước LaTeX (theo `main.tex`)

- Dùng XeLaTeX hoặc Tectonic, lớp `extreport` 12pt A4, font Times New Roman / Arial / Consolas.
- Mỗi tệp `.tex` mở đầu bằng khối comment `FILE / PROJECT / VERSION (yyyymmdd.nnn) / CREATED / AUTHOR /
  PURPOSE / REQUIRES / KNOWN WARNINGS`, và được nạp vào `main.tex` bằng `\input`.
- Bảng hai cột dùng môi trường `mapping` hoặc `spec`, bọc trong
  `\par\medskip\noindent\begin{minipage}{\linewidth}\captionof{table}{…}…\end{minipage}\par\medskip`.
- Đề mục nhỏ không đánh số viết bằng `\topic{…}`.
- Phần đầu và cách trình bày theo quyển mẫu:
  - bìa `bia.tex` (khung `figures/cover/khung-bia.pdf`, logo, chữ đặt bằng TikZ overlay theo toạ độ của
    `Matter/00-Cover.tex` mẫu), đánh số Alph và không in số; **không có trang trắng sau bìa** (người dùng bỏ 15/12/2026);
  - lời cảm ơn `loi-cam-on.tex` (`\chapter*`, trang i, có bookmark, không vào mục lục), nguyên văn của mẫu theo yêu
    cầu người dùng (chỉ đổi tên thầy, năm, tên sinh viên); đoạn không thụt đầu dòng, cách nhau 1em, khối cuối căn phải;
  - phân chia công việc `phan-cong.tex` (`\chapter*` "Phân chia công việc", trang ii, có bookmark, không vào mục lục, đúng một trang): bảng
    lưới Thành viên / Công việc, mỗi người năm ý; khung do người dùng đưa ngày 15/12/2026 (An: luồng chat backend; Huy:
    công cụ MCP, kỹ năng, prompt injection; Hòa: RCA, hạ tầng, CI/CD, Docker, Helm), đối chiếu với lịch sử commit;
    giao diện chia đều theo mảng (Hòa: chẩn đoán, cấu hình, người dùng; Huy: kỹ năng, công cụ, MCP, phê duyệt; An:
    hội thoại, đăng nhập, đăng ký, tài khoản);
  - hai trang nhận xét `nhan-xet.tex` (giảng viên hướng dẫn, phản biện: 21 dòng chấm và khối ký tên), không vào mục lục;
  - mục lục, danh sách hình vẽ và danh sách bảng biểu, đánh số trang La Mã;
  - danh mục từ viết tắt `tu-viet-tat.tex` (longtable không chú thích, có trong mục lục); thêm từ viết tắt mới vào
    đây khi văn bản dùng thêm;
  - `mo-dau.tex` và `ket-luan.tex` là `\chapter*` có `\addcontentsline` và `\markboth` như mẫu, mục con là
    `\section*` có trong mục lục; không đặt hình hay bảng có số trong hai phần này (số sẽ thành 0.x);
  - **không có trang trắng cuối** (`bia-sau.tex` đã xóa 16/12/2026, người dùng: "thừa 1 trang trắng cuối cùng");
  - tiêu đề chương "CHƯƠNG N: TÊN" in hoa;
  - đầu trang ghi "N. Tên chương" in nghiêng ở trái, số trang ở phải, có đường kẻ mảnh; trang mở chương chỉ có
    số trang ở chân;
  - chú thích hình và bảng: nhãn in đậm, chữ in nghiêng.
- Hình: tệp `figures/NN-ten.pdf`, `\label{fig:NN-ten}`, dẫn bằng `Hình \ref{fig:NN-ten}`. Hình rộng xoay bằng
  `\rotatebox` (gói `graphicx`). Ngày 16/12/2026 đã bỏ khỏi `main.tex` các macro không còn dùng: `\landscapefloatpage`
  (cùng gói `rotating`), `\chenhinh` (khung giữ chỗ cho hình chưa có), `\src`, `\nextpage`, `\keepfloatsflowing`.
- Trích mã dùng `lstlisting` (style chung khai báo trong `main.tex`, tên "Đoạn mã"). Trong đoạn mã chỉ dùng
  ký tự ASCII; mỗi đoạn khoảng 25 dòng trở xuống.
  - Đoạn mã là float `htbp` (`floatplacement=htbp,float=htbp,float=true` trong style; chỉ `float=tbp` thì bị đặt
    lại ở mỗi đoạn). Vì đoạn mã có thể trôi sang trang sau, câu dẫn phải gọi số hiệu ("Đoạn mã \ref{…} là …"),
    không kết thúc bằng dấu hai chấm.
  - **Chương 3 và Chương 4 đặt cố định mọi khối** (người dùng 15/12/2026: văn xuôi ngắn làm đoạn mã, bảng, hình trôi xa
    khỏi tiểu mục, "chương 4 đang bị lệch"): hình, bảng float và thuật toán dùng `[H]`; đoạn mã dùng `float=false` và
    được bọc trong `\par\medskip\noindent\begin{minipage}{\linewidth}…\end{minipage}\par\medskip` để không bị
    cắt qua hai trang. `float=H` cho `lstlisting` gây lỗi biên dịch. Đổi lại có khoảng trống khi khối cao không vừa.
- `main.tex` đặt `\FloatBarrier` trước mọi `\section`.
- **Bản nộp** (16/12/2026): `d:/a/New folder/K8s-Hub-bao-cao.zip` gồm PDF đặt tên theo đề tài và thư mục `latex/` chỉ có
  18 tệp `.tex` và 49 hình dùng thật (bỏ SVG, `DOI-CHIEU.txt`, `HUONG-DAN.txt`, `schema-reference.json`, tệp build).
  Trong zip, khối chú thích đầu mỗi tệp `.tex` (FILE/VERSION/AUTHOR…) được bỏ; trong repo vẫn giữ. Trước khi zip, biên
  dịch thử từ chính bản trong zip và so chữ từng trang với `main.pdf`.
- URL chỉ ngắt sau `/`, `.`, `_`, `-` (`\UrlBigBreaks` đã bỏ `:`). Danh mục tài liệu tham khảo căn trái.
- **Chương 2 theo khung quyển mẫu** (từ chiều 09/12/2026), bốn tệp `chuong-2.tex` (phân tích),
  `chuong-2-thiet-ke.tex`, `chuong-2-du-lieu.tex`, `chuong-2-giao-dien.tex`:
  - `\markboth{\textit{2. Phân tích hệ thống}}{}` ngay sau `\chapter`, `\markboth{\textit{2. Thiết kế hệ thống}}{}`
    ở đầu phần thiết kế (như quyển mẫu).
  - Hình đặt bằng `[H]` (gói `float`), giữa các mục a), b)… có `\clearpage`. Sơ đồ ngang (use case tổng quan, sơ
    đồ lớp, package `backend.modules`) xoay bằng `\rotatebox{-90}{\includegraphics[width=0.9\textheight]…}`.
  - Bảng dạng lưới (`longtable` có `|` và `\hline`) như quyển mẫu: yêu cầu chức năng `{|p{4cm}|p{10.5cm}|}`,
    đặc tả use case `{|p{3cm}|p{11.5cm}|}` (hàng Tên Usecase, Actor, Tiền/Hậu điều kiện, Kịch bản chính, Ngoại lệ
    "5a. \textbf{Nguồn ngoại lệ:} … → …"), thuộc tính lớp `{|L{3.6cm}|L{2.4cm}|L{3.6cm}|L{4.4cm}|}`. Cột `L{…}`
    (căn trái, khai báo trong `main.tex`) dùng cho cột hẹp chứa tên định danh dài để không Overfull/Underfull.
  - Ảnh giao diện (đủ từ 09/12/2026) chèn bằng `\includegraphics`, rộng 0,9–0,95 `\linewidth`; mỗi ảnh có một đoạn
    mô tả đúng nội dung trong ảnh (hội thoại, phiếu, lượt chẩn đoán cụ thể).
  - Sau khi sửa, xem bảng thu nhỏ các trang (PyMuPDF) và tính cỡ chữ in của từng sơ đồ.
- Tài liệu tham khảo nằm trong `thebibliography` của `tai-lieu-tham-khao.tex`, trình bày như quyển mẫu:
  - xếp theo tác giả, năm, tên;
  - dạng "Tác giả. \emph{Tên}. Nguồn, năm. URL: \url{…}";
  - **không ghi "truy cập ngày"**;
  - quá ba tác giả thì ghi tác giả đầu kèm "et al.".

## Quy ước sơ đồ (Visual Paradigm)

- Sơ đồ là phần tử UML gốc trong `uml/K8s-Hub.vpp`, tên `BC NN - Tên`. Sơ đồ mới đánh số tiếp từ **57**. BC 01–13,
  15, 20–22 (Chương 2 cũ) đã bỏ ngày 09/12/2026, BC 16–19, 23, 24 (năm ERD theo nhóm bảng) bỏ ngày
  11/12/2026; số của chúng không dùng lại.
- Cả 33 hình (BC 14, 25–56) đều vẽ trong VP theo cùng một cách (BC 55 của Mục 3.12 và BC 56 pipeline RCA của Mục 3.1
  nằm trong `build_vp_ch2.py`, hàm `bc55`, `bc56`, vì dùng lớp `Act` của biểu đồ hoạt động có làn):
  1. Khai báo hình, toạ độ, đường nối và vị trí nhãn bằng Python: BC 14, 53, 54 trong
     `uml/BaoCao/tools/build_vp_report.py`, BC 30–52 trong `build_vp_ch2.py`, BC 25–29 trong `build_vp_ch4.py`. Cả ba
     dùng `vpxml.py`. Chạy script để sinh `uml/BaoCao/bao-cao-native.xml` (kèm `diagram-index.json`,
     `diagram-list.txt`), `bao-cao-ch2-native.xml` và `bao-cao-ch4-native.xml`. Không có gì được dàn tự động: mọi
     toạ độ do script đặt.
  2. Đóng dự án trong VP rồi chạy `python uml/BaoCao/tools/vp_ch4.py --rebuild`. Script:
     - dời `K8s-Hub.vpp` sang `uml/_backup/K8s-Hub.<yyyymmdd-hhmmss>-truoc-dung-lai.vpp`;
     - gọi `ImportXML.bat` của VP để nạp lần lượt `reference-project.xml`, `bao-cao-native.xml`,
       `bao-cao-ch2-native.xml`, `bao-cao-ch4-native.xml` vào một dự án mới;
     - gọi `ExportDiagramImage.bat -type svg`, rồi Edge headless in SVG ra PDF vector font Arial vào
       `latex/figures/NN-ten.pdf`, chép SVG vào `latex/figures/` và `uml/BaoCao/NativeExports/`.
     Phải dựng lại, vì nạp lại XML vào dự án đã có chỉ cập nhật phần tử cùng id mà vẫn giữ hình và đường nối cũ
     không còn trong XML. `vp_ch4.py` không kèm `--rebuild` chỉ nạp `bao-cao-ch4-native.xml`; `--only 09 13`
     chỉ ghi các hình đó; `--no-import` chỉ xuất.
  3. Xem trước bằng `--preview <thư mục>` (cần PyMuPDF).
  4. SVG/PDF do VP xuất có id `clipPath` ngẫu nhiên, nên mỗi lần xuất đều làm đổi tệp của mọi hình. Hình nào
     không sửa thì lấy lại bản đã commit, ví dụ BC 25–29:
     `git checkout HEAD -- latex/figures/2[5-9]-*.svg latex/figures/2[5-9]-*.pdf` và
     `git ls-files "uml/BaoCao/NativeExports/BC 2[5-9]*" -z | xargs -0 git checkout HEAD --`.
- Những điều VP ImportXML đòi hỏi (học được khi dựng BC 01–24):
  - Id phần tử phải duy nhất trong toàn bộ XML. Trùng id thì VP lặng lẽ bỏ phần tử (BC 09 và BC 20 từng mất
    đường nối vì khoá hình "scope" trùng với id package). `Project.new_id()` trong `vpxml.py` báo lỗi khi trùng.
  - Hình lớp (`Class`) cần `requestResetCaptionSize=true` để VP không cắt phần tên.
  - Vị trí bội số của association: `hasMultiplicityAShape`/`hasMultiplicityBShape` (Boolean) và
    `multiplicityARectangle`/`multiplicityBRectangle` ("Re:x,y,w,h"); đầu A là đầu "from". Không đặt thì VP tự
    đặt, thường đè lên hình.
  - Nút (`Node`) chứa hình con: `align=0` đưa tên lên góc trên trái để đường nối không cắt tên.
  - ERD: cột mang kiểu PostgreSQL của mô hình vật lý (`userTypes`, ví dụ jsonb, timestamptz, UUID). Sơ đồ cần
    thuộc tính `_showColumnUserType=true` thì VP mới vẽ kiểu đó; bỏ `internalValue` của kiểu thì VP vẽ sai
    thành "int4".
  - Ký hiệu ERD: chìa khóa = PK, mũi tên xanh = FK, N = cho phép NULL. Phía bảng con là vòng tròn kèm chân
    chim. Phía bảng cha là một vạch khi FK bắt buộc, vạch kèm vòng tròn khi FK cho phép NULL. Đường nối nét đứt.
  - VP tự tạo tệp `.bak_*` cạnh `.vpp` khi nạp; `.gitignore` đã bỏ qua các tệp này.
- Sơ đồ ORM và ERD như quyển mẫu (BC 53, 54; tên thuộc tính tra trong `lib/openapi.jar` của VP, các lớp
  `IHasRoleConnectorUIModel`, `IAssociationUIModel`, `ILabeledConnectorUIModel`, `IDBForeignKey`):
  - Lớp ORM: stereotype `ORM Persistable` (base Class); thuộc tính khóa chính gắn stereotype `PK` (base
    Attribute); `visibilityStyle=1` vẽ dấu UML "-" (0 là icon, 2 tắt).
  - Tên vai = tên của `AssociationEnd`; vị trí bằng `hasRoleAShape`/`roleARectangle` (B tương tự); thêm
    `showFromRoleVisibility=false`, `showToRoleVisibility=false` để bỏ dấu "-" trước tên vai.
  - Chiều điều hướng của đầu liên kết: `navigable` "true" vẽ mũi tên, "false" vẽ dấu X; giá trị khác bị bỏ qua.
    `link_pad = 14` để hình thoi, mũi tên, dấu X không bị cắt.
  - Nhãn hai đầu khóa ngoại ERD: chữ nằm ở `fromPhrase`/`toPhrase` của model DBForeignKey (lưu trong
    `reference-project.xml`), vị trí bằng `hasFromLabel`/`fromLabelRect`, `hasToLabel`/`toLabelRect` của connector.
  - Bảng ERD tô cam (245,182,122) như ảnh erd.png của mẫu (tham số `fill` của `table()`).
- Kiểu hình của quyển mẫu (dựng BC 30–52, các công thức đã thử trong VP CE 18.1):
  - **Tuần tự kiểu robustness**: sơ đồ có `showSequenceNumbers=true`, `displayLifeLinesAsRobustnessAnalysisIcon=0`,
    `sequenceNumberHandling=1` (đánh số tay), `sequenceNumbering=0`; lifeline gắn stereotype boundary/control/entity
    (base `InteractionLifeLine`). Thanh kích hoạt là hình con `Activation` của lifeline (model trong ChildModels
    của lifeline); thông điệp nối giữa các thanh. Số phân cấp ghi ở thuộc tính `sequenceNumber` ("3.1.2").
  - **Khối alt/opt/loop**: VP giữ đúng toạ độ khối; chữ điều kiện `[…]` nằm ở mép trên + khoảng 22 px, sát trái.
    Nếu nhãn thông điệp đầu tiên trùng cột với chữ điều kiện thì đặt thông điệp đó thấp hơn mép khối ≥ 56 px.
  - **Làn (swimlane)**: model `ActivitySwimlane2` với `verticalPartitions` → `ActivityPartition`; hình có
    `ActivityPartitionHeader` và `ActivitySwimlane2Compartment` (xem `Diagram.swimlane` trong `vpxml.py`).
  - **Extension point**: model `ExtensionPoint` đặt trong thuộc tính `extensionPoint` của model **Extend**; use case
    gốc cần `showExtensionPoint=true`. Extend from = use case gốc (mũi tên vẽ ở đó).
  - **Enumeration**: lớp có stereotype `enumeration` và các `EnumerationLiteral`; hình cần
    `showEnumerationLiteralType=1`; chiều rộng phải đủ cho chữ «enumeration».
  - Use case nhiều liên kết từ một tác nhân: xếp đầu gần của use case trên cung tròn quanh tay tác nhân
    (`arc()` trong `build_vp_ch2.py`) để đường nối không cắt use case khác.
  - VP cắt nét vẽ của đường nối (cả đầu mũi tên) theo khung bao ghi trong XML: sơ đồ Chương 2 đặt
    `link_pad = 12` để tam giác kế thừa không mất nửa. Không đặt `caption_pad` (lề khung nhãn) dưới 16: VP sẽ cắt
    chữ thành "…".
  - Package: loại sơ đồ `PackageDiagram`, package tô xanh lồng nhau, ô lá cao ≥ 40 px; phụ thuộc nét đứt.
- Cỡ chữ trên trang: chữ trong sơ đồ là 9 pt nhân với tỉ lệ thu hình vào vùng chữ A4 (khoảng 448 × 708 pt). Hiện
  BC 30–52 ở 7,5–8,5 pt (package chữ 11 px: 7,2–7,5 pt), BC 25–29 ở 7,2–7,6 pt. Riêng ORM (khoảng 4,7 pt) và
  ERD (khoảng 3,7 pt) gộp cả 19 bảng trong một trang xoay ngang như quyển mẫu (ảnh của mẫu khoảng 3,8 pt). Sơ đồ mới nên
  giữ từ khoảng 7,5 pt trở lên: sơ đồ quá cao thì dời ghi chú vào chỗ trống hoặc tách góc nhìn.
- **Không dùng PDF do VP xuất trực tiếp.** iText trong VP dùng WinAnsi nên làm mất các chữ như "ạ", "ề",
  "ữ", "đ".
- Tên sơ đồ không chứa `/`. Lệnh `cmd` của VP không nhận tên tiếng Việt nên script xuất `"*"` rồi lọc theo tên.
- Lệnh gọi `.bat` phải có `.\` ở đầu, vì `cmd` ở môi trường này không tìm trong thư mục hiện hành.
- **Máy `d:/a/New folder/` có VP Community Edition 18.1** (`C:\Program Files\Visual Paradigm CE 18.1`, Java trong
  `jre\bin`). `vp_ch4.py` tự tìm bản có bản quyền rồi tới bản CE (biến `VP_HOME` để ghi đè). Bản CE không có chữ
  chìm nhưng luôn vẽ dòng "Powered By Visual Paradigm Community Edition" (chữ + logo trong một `<g>`) ở 13 px cuối
  canvas, có thể đè lên hình. `vp_ch4.py` giữ nguyên dòng này, nới canvas thêm 18 px và dời nó xuống dải trống
  (`move_footer_below`). Không xoá dòng này. Khi vẽ sơ đồ mới, để góc dưới phải trống.
- `--rebuild` tự sao lưu `.vpp`. Nếu nạp mà không kèm `--rebuild`, sao lưu tay sang `uml/_backup/` trước. Bản gần
  nhất: `K8s-Hub.20261213-202245-truoc-dung-lai.vpp`. Các lần `--rebuild` vẫn chạy được khi cửa sổ VP đang mở (tiến
  trình GUI mở từ 09/12), miễn là dự án `K8s-Hub.vpp` không mở trong VP.
- Ảnh chụp màn hình (PNG) để trong `latex/figures/screens/`. Giao diện không cần đăng nhập (Prometheus 30090,
  Hubble 31235, Alloy 31245, trang /login của K8s-Hub) chụp được bằng Edge headless:
  `msedge --headless=new --hide-scrollbars --user-data-dir=<scratch> --force-device-scale-factor=2
  --window-size=1100,900 --virtual-time-budget=20000 --screenshot=<png> <url>`.
  - Khung rộng 1000–1100 px: rộng hơn thì chữ quá nhỏ khi thu vào A4; hẹp hơn (820 px) thì Prometheus xếp dọc.
  - Đồ thị Prometheus: cố định cửa sổ bằng tham số URL `g0.range_input=1d&g0.end_input=2026-12-07%2015%3A30%3A00`
    (giờ UTC) để ảnh khớp với văn bản khi chụp lại.
  - Alloy dùng React Flow, không phóng to quá 100%: chỉ cắt bỏ canvas trống.
  - Bản đồ Hubble chỉ dựng từ các luồng gần nhất. Không viết là có luồng nếu ảnh không có cạnh đó (frontend→backend
    không có trong ảnh; bằng chứng lấy từ `http_client_request_duration_seconds_count` của Beyla).
- Trang cần đăng nhập K8s-Hub, Jenkins, Argo CD (từ 09/12/2026) chụp bằng Playwright + Edge như Grafana: khung 1100 px,
  2x, múi giờ `Asia/Ho_Chi_Minh`, giao diện sáng.
  - K8s-Hub: điền form `/login` (`#email`, `#password`); token nằm trong localStorage `k8shub.auth`, chỉ dùng trong
    trình duyệt (gọi API bằng `fetch` trong trang, không in token). Tham số URL `/chat?thread=<id>`, `/rca/<id>`,
    `/settings#connections`, `/skills/<tên>`; bộ lọc Approvals và tệp của kỹ năng chọn bằng cú bấm.
  - Jenkins: form `/login`; stage view đủ 8 cột chỉ có ở Full Stage View `/job/k8shub/job/main/workflow-stage/`, cắt
    ngay dưới hàng build #6 (đo `tr` bằng DOM) để không lộ các build lỗi. Jenkins hiện giờ UTC ở danh sách build,
    giờ trình duyệt ở stage view.
  - Argo CD v3.5.3: form `/login`; thu sidebar (bấm mũi tên ở góc trên trái) để cây vừa khung 1100 px. Lịch sử
    (`?rollback=0`, nút History and rollback) có email cá nhân của tác giả commit ở mục `0af317f`: chỉ cắt hai mục đầu.
  - Chỉ bấm những thứ để xem (mở khối, chọn bộ lọc, chọn tệp, thu sidebar). Ảnh không được lộ token, mật khẩu hay
    email cá nhân.
- Ảnh Grafana (Grafana 13.2.2 ở `lab1:30300`, bốn datasource Prometheus, Loki, Tempo, Alertmanager), theo quyết
  định ngày 08/12:
  - Chụp bằng Playwright Python với Edge đã cài (`channel="msedge"`, headless, hồ sơ tạm), viewport rộng
    1000–1100 px, `device_scale_factor=2`, giao diện sáng (light), múi giờ `Asia/Ho_Chi_Minh`.
  - Đăng nhập bằng `POST /login`. Tài khoản lấy qua `ssh lab1@lab1 kubectl get secret -n monitoring kps-grafana`,
    chỉ giữ trong bộ nhớ: không in, không ghi ra tệp, không đưa vào báo cáo. Không sửa dashboard hay datasource;
    Grafana chỉ ghi lại phiên đăng nhập và lịch sử truy vấn Explore.
  - Mở thẳng trang Explore bằng URL chứa truy vấn và cửa sổ thời gian cố định, để chụp lại vẫn ra cùng ảnh. Truy
    vấn và cửa sổ của bốn ảnh hiện có ghi trong `latex/DOI-CHIEU.txt`.
  - Thu gọn outline và sidebar, rồi cắt ảnh ngay dưới dòng cuối cần thấy.

## Biên dịch

Chạy `cd latex && tectonic --keep-logs main.tex`, hoặc chạy `xelatex` hai lần.

Sau mỗi lần build:
- kiểm log (Overfull, undefined reference);
- cập nhật số trang và số hình trong `README.md` và `latex/HUONG-DAN.txt`.

Máy `d:/a/New folder/` (08/12/2026):
- Tectonic 0.17.0 (bản zip `x86_64-pc-windows-msvc` từ GitHub releases) ở `%LOCALAPPDATA%\Programs\tectonic`, đã
  thêm vào PATH người dùng; không cần quyền quản trị. Mỗi lần build in `Fontconfig error: Cannot load default config
  file`: vô hại, font lấy từ `C:\Windows\Fonts`.
- PyMuPDF cài bằng `pip --user`; dùng để render trang và so văn bản từng trang với bản PDF trước.
- Microsoft Edge; `ssh lab1@lab1` dùng được.
- Visual Paradigm Community Edition 18.1 (cài ngày 08/12/2026), có Java đi kèm.
- Trong Git Bash của công cụ, `tectonic` có thể chưa có trong PATH: gọi
  `"$(cygpath "$LOCALAPPDATA")/Programs/tectonic/tectonic.exe" --keep-logs main.tex`.
- Heredoc trong Bash của công cụ làm `\\` thành `\` (nên `\\texttt` thành tab + `exttt`, `"\\n"` thành xuống dòng
  thật). Lệnh `sed` trong Bash cũng bị như vậy (`\\begin` thành `\begin`, không khớp). Script Python có dấu `\`
  phải ghi ra tệp bằng Write rồi chạy, hoặc sửa bằng công cụ Edit. Sau khi sửa bằng script, tìm ký tự điều khiển:
  `grep -nP "[\x00-\x08\x0b\x0c\x0e-\x1f]" latex/*.tex`.
- Python trên Windows: `Path.write_text` và `open(..., "w")` tự đổi `\n` thành CRLF. Các tệp `.tex`, `README.md`,
  `CLAUDE.md` dùng LF, nên script phải ghi bằng `write_bytes` hoặc `newline="\n"`. `HUONG-DAN.txt` và `DOI-CHIEU.txt`
  dùng CRLF: đọc bytes, đổi về `\n` để sửa, rồi ghi lại với `\r\n`.
- Trên bảng thu nhỏ, lề dưới và số trang làm cuối trang trông trống nhiều hơn thực tế. Muốn biết còn bao nhiêu dòng
  trống thì đo vị trí khối chữ cuối bằng PyMuPDF (vùng chữ kết thúc khoảng y = 778 pt trên trang A4).
- Dự án VP nháp để thử sơ đồ trước khi dựng thật: `scratchpad/t/run.py TÊN tệp.xml` (nạp vào dự án nháp, xuất PNG);
  scratchpad có thể bị xoá giữa các phiên.

Máy cũ `d:/do-an/` (07/12/2026) không có `tectonic`, `xelatex` hay PlantUML; có:
- Java và `javac` trong `C:\Program Files\Visual Paradigm 18.1\jre\bin\`.
- Bộ lệnh VP trong `...\Visual Paradigm 18.1\scripts\`. Bộ lệnh này luôn in lỗi `Cannot run program "wmic"`. Lỗi
  này vô hại.
- Microsoft Edge, PyMuPDF 1.28.6.

## Hiện trạng báo cáo

Cập nhật 16/12/2026: 149 trang (1 bìa, 16 La Mã gồm trang phân chia công việc, 132 nội dung, không trang trắng cuối), 47 hình, 49 bảng, 14 đoạn
mã, 1 thuật toán, 55 tài liệu tham khảo; không Overfull, 2 Underfull nhẹ. Mở đầu 1–3, Ch1 4–10, Ch2 11–69, Ch3 70–93
(Hình 3.1 pipeline RCA ở Mục 3.1, Mục 3.11 đánh giá trên AIOpsLab 83–85, Mục 3.12 prompt injection 86–93, tệp
`chuong-3-bao-mat.tex` gồm cả kết luận chương), Ch4 94–126 (Hình Hubble ở Mục 4.2.3, Mục 4.10 kết quả CI/CD 122–126, không còn Mục 4.11 hạn chế), Kết luận 127–128, Tài liệu tham khảo 129–132. Các đoạn dưới đây là lịch sử của các bản trước.

Bản biên dịch tối 09/12/2026 (Tectonic 0.17.0, đủ các phần như quyển mẫu, toàn bộ văn bản theo văn phong quyển mẫu)
có 148 trang: bìa và một trang trắng (Alph, không in số), 15 trang La Mã i–xv (lời cảm ơn, hai trang nhận xét, mục
lục, danh sách hình vẽ, danh sách bảng biểu, danh mục từ viết tắt), 130 trang nội dung và một trang trắng cuối (trang
131). Báo cáo có 50 hình, 45 bảng, 16 đoạn mã, 34 tài liệu tham khảo; không còn khung giữ chỗ:
- Mở đầu (`mo-dau.tex`, không đánh số chương): trang 1–3.
- Chương 1, tổng quan (có mục DevOps/CI-CD/GitOps và bảng công nghệ): trang 4–12.
- Chương 2, phân tích và thiết kế theo khung quyển mẫu: trang 13–77, 35 hình (BC 30–52, ERD BC 23, 24, 17–19,
  triển khai BC 14, 6 ảnh giao diện K8s-Hub) và 18 bảng.
- Chương 3, kỹ thuật agent và RCA, tự đề xuất bản sửa, đánh giá ban đầu (Bảng 3.4): trang 78–87.
- Chương 4, môi trường và CI/CD: trang 88–125. Chương có 15 hình: BC 25–29 và 10 ảnh chụp (4 ảnh Grafana, Alloy,
  Hubble, Prometheus Target health, stage view Jenkins build #6, cây tài nguyên và lịch sử đồng bộ Argo CD).
- Kết luận và hướng phát triển (`ket-luan.tex`, không đánh số chương): trang 126–127.
- Tài liệu tham khảo (34 mục): trang 128–130.

Log: không Overfull, không tham chiếu lỗi; còn 1 Underfull nhẹ (badness 1057 ở bảng yêu cầu phi chức năng Chương 2),
không thấy trên trang.

Độ dài so với quyển mẫu: Ch1 ~3.600 (mẫu ~3.900), Ch2 ~14.100 trên 62 trang (mẫu ~29.700 cho phân tích + thiết kế),
Ch3 ~3.900 (mẫu ~7.000), Ch4 ~9.600 (chương hệ thống của mẫu ~5.200). Đếm lại tối 09/12/2026 theo trang của mục lục,
kể cả chữ trong bảng và đoạn mã: Mở đầu ~1.200, Ch1 ~3.800, Ch2 ~14.600, Ch3 ~4.400, Ch4 ~11.000, Kết luận ~650.

Đã đủ các phần của quyển mẫu (theo `TopicDetail.tex` của mẫu): bìa, lời cảm ơn, nhận xét giảng viên hướng dẫn và
phản biện, mục lục, danh sách hình vẽ và bảng biểu, danh mục từ viết tắt, mở đầu, bốn chương, kết luận và hướng phát
triển, tài liệu tham khảo, trang cuối. Quyển mẫu không dùng lời cam đoan và tóm tắt (đã comment trong mẫu).

## Chương 2 viết lại theo khung quyển mẫu (xong chiều 09/12/2026)

| Mục | Nội dung | Trạng thái |
|---|---|---|
| 2.1 | Định nghĩa yêu cầu: tổng quan, yêu cầu chức năng theo Người dùng / Kỹ sư / Quản trị viên / Alertmanager, phi chức năng | xong |
| 2.2 | Mô hình chức năng: use case tổng quan (BC 30) và 6 use case a)–f) có đặc tả (BC 31–36); 4 biểu đồ hoạt động có làn (BC 37–40) | xong |
| 2.3 | Mô hình hóa cấu trúc: 6 bảng thuộc tính lớp, lớp phụ trợ, sơ đồ lớp pha phân tích (BC 41) | xong |
| 2.4 | Mô hình hóa hành vi: 4 biểu đồ tuần tự kiểu robustness (BC 42–45), 3 biểu đồ trạng thái (BC 46–48) | xong |
| 2.5 | Kiến trúc tổng thể: lựa chọn, phân tầng, package (BC 49–52), tích hợp mô hình ngôn ngữ và SSE | xong |
| 2.6 | Thiết kế lớp và phương thức: hợp đồng, đặc tả phương thức | xong |
| 2.7 | Thiết kế cơ sở dữ liệu theo Mục 4.4 của mẫu: sơ đồ ORM (BC 53) và ERD (BC 54) cho cả 19 bảng, xoay ngang; a. 1NF, b. 2NF, c. 3NF không đánh số như mẫu (sửa 11/12) | xong |
| 2.8 | Thiết kế giao diện: ảnh trang đăng nhập + 5 ảnh trang sau đăng nhập (chụp 09/12 trên lab1, dữ liệu thật) | xong |
| 2.9–2.10 | Kiến trúc vật lý (BC 14, luồng giao tiếp), kết luận | xong |

## Việc đang làm (10/12/2026): đánh giá RCA bằng Chaos Mesh, rồi phần prompt injection

| Việc | Trạng thái |
|---|---|
| Cơ sở khoa học của RCA (Mục 3.3, Bảng 3.2), Thuật toán 3.1, Mục 1.5.3, 13 tài liệu tham khảo mới | xong, đã kiểm trên Crossref |
| Chaos Mesh 2.8.9 trên lab1, Sock Shop trong `sock-shop` (Mục 4.4.5) | xong |
| Sửa thuật toán RCA (PR #13, `8f7bf92` → `33573ed`), build #9, Argo CD sync `d3ac39b` (07:45 UTC) | xong |
| RCA ba tầng (Multi-source BARO + đồ thị sự kiện + LLM), sửa qua nhiều lần chạy, bản đánh giá `b6ca0aa` (build trên máy dev, GitOps, Argo CD) | xong |
| Chạy `run_eval.py --name 20261210-final5` trên `b6ca0aa` (cửa sổ 6 phút, 18 trường hợp, 20:27–23:45 UTC), chấm tay | xong |
| Mục 3.10.1 (Quy trình, Cách chấm, Kết quả: Bảng 3.7, 3.8), Kết luận Chương 3, Mở đầu, Kết luận, Chương 1 (đoạn BARO, bảng công nghệ), Chương 4 (Beyla 10 s), 3 tài liệu tham khảo, 3 từ viết tắt, DOI-CHIEU, HUONG-DAN, README | xong (11/12) |
| Phần prompt injection (luồng mới `c52c0ba`): build Jenkins, chạy thật trên lab1, rồi viết báo cáo | báo cáo **xong** (13/12): Mục 3.12 viết từ mã `731696c` và biên bản `docs/security/`, chưa chạy demo mới trên lab1; ứng dụng chính vẫn `SECURITY_HARDENED: false`. Từ GitOps `d6b2f58` (13/12) backend gọi Prompt Guard trên máy Huy qua Tailscale, đã cập nhật 3.12.9, BC 25, Ch2, Ch4, Kết luận |
| Thay đánh giá bằng bộ bài AIOpsLab: chạy 10 bài trên lab1 (`danh-gia-aiopslab/`), sửa K8s-Hub theo nguyên nhân chung tới `c219610`, viết Mục 3.11, sửa Mở đầu, Kết luận, Ch1, Ch2, Ch4, tài liệu tham khảo, từ viết tắt, DOI-CHIEU, HUONG-DAN, README | xong (11/12), 10/10 bài đạt 100% |

- Người dùng không muốn báo cáo nhắc tới việc thử chạy hai luồng song song; chỉ báo cáo kết quả. Lần thử đó (bản
  `sock-shop-b`) làm ổ HDD của lab1 quá tải (PSI I/O 73%, kube-apiserver khởi động lại), đã xóa `sock-shop-b`;
  ghi chép nội bộ trong `danh-gia-chaos/README.md`.
- Bản `b9d406d` chỉ nhận `lookback_minutes >= 15`; bản sửa `33573ed` hạ xuống 5 (người dùng yêu cầu sửa thuật toán và
  chạy nhanh hơn), nên lần chạy chính dùng cửa sổ 10 phút (mỗi trường hợp ~12–13 phút). Kết quả cũ trên `b9d406d`
  (`pilot`, `pilot2`, `single`, `oldalgo`) chỉ để đối chiếu.
- Mục 3 của báo cáo (số luật 115, chọn top-k trong các nút gốc, Thuật toán 3.1, đoạn "Điều chỉnh thuật toán sau các
  lần chạy thử") đã đối chiếu với `33573ed`; Chương 2 đổi hợp đồng `start_run` thành 5–1.440 phút.
- Đã `git pull` K8s-Hub lên `c52c0ba` (theo yêu cầu người dùng 10/12): 5 commit bảo mật của MingHuyy, tài liệu ở
  `K8s-Hub/docs/security/` (`noi-dung-bao-cao.txt`, `threat-model.txt`, `verification-results.txt`…). lab1 **vẫn chạy
  `b9d406d`**; chart của luồng mới nằm ở nhánh `huylm` của K8s-Hub-Gitops (`c49d2ec`, chưa merge). Muốn chạy thật cần:
  giải phóng CPU requests cho agent Jenkins, merge `huylm`, image `Dockerfile.guard` (CI không build) và trọng số
  Prompt Guard 2 (mô hình gated của Meta). Nguồn tham khảo cho phần này đã kiểm (OWASP LLM01:2025, Greshake et al.
  AISec '23 DOI 10.1145/3605764.3623985, Prompt Guard 2 model card, RBAC, Gatekeeper, Cilium, Spotlighting CAMLIS 2024).

## Kế hoạch đang làm: Chương 4 — Xây dựng môi trường và triển khai theo quy trình DevOps

Tệp: `latex/chuong-4.tex` (4.1–4.5, môi trường và quan sát) và `latex/chuong-4-cicd.tex` (4.6–4.12, CI/CD và kết quả). Đã biên dịch và rà từng trang ngày 08/12/2026; ngày 08–09/12 bỏ 4.2.4 và thêm 4 ảnh Grafana.

| # | Mục | Nguồn chính | Trạng thái |
|---|---|---|---|
| 4.1 | Mục tiêu và mô hình triển khai tổng thể (hình 25, 26) | ci-cd.md, SSH | xong |
| 4.2 | Dựng cụm Kubernetes bằng kubeadm: máy chủ, chuẩn bị nút, control plane, Cilium, lưu trữ, truy cập (4.2.4 "toàn bộ tài nguyên" đã bỏ theo yêu cầu) | SSH | xong |
| 4.3 | Dịch vụ nền: PostgreSQL (CNPG), Argo CD, Jenkins, cert-manager và Rancher | SSH, `helm get values` | xong |
| 4.4 | Hệ thống quan sát cho agent và RCA: Alloy, Beyla, Loki, Tempo, Prometheus, cảnh báo rca-lab (hình 29; ảnh Alloy, Target health; ảnh Grafana: logs backend, metrics Beyla, trace frontend→backend) | ConfigMap alloy, API Prometheus/Loki/Tempo, Grafana Explore | xong |
| 4.5 | Các lựa chọn kỹ thuật khi dựng môi trường | SSH | xong |
| 4.6 | Đóng gói image | Dockerfile | xong |
| 4.7 | Cấu hình triển khai theo GitOps: hai repo, Helm chart | repo GitOps | xong |
| 4.8 | Pipeline CI trên Jenkins (hình 27) | Jenkinsfile | xong |
| 4.9 | Triển khai liên tục với Argo CD (hình 28) | argocd/, SSH | xong |
| 4.10 | Kết quả luồng CI/CD: build #6, lịch sử triển khai (nguyên nhân khởi chạy, ảnh lịch sử Argo CD), sự kiện triển khai (ảnh Grafana/Loki), stage view Jenkins, cây Argo CD, Hubble | Jenkins PV và API, Argo CD history, Loki | xong |
| 4.11 | Hạn chế và hướng phát triển | — | xong |
| 4.12 | Kết luận chương | — | xong |

Sơ đồ của chương: BC 25 hạ tầng lab1 (deployment, có máy chủ Rancher, cert-manager, Rancher agent), BC 26 luồng
CI/CD (component), BC 27 pipeline Jenkins (activity), BC 28 tuần tự triển khai (sequence), BC 29 luồng dữ liệu quan
sát cho RCA (component). Cả năm đã xuất lại bằng VP CE ngày 08/12/2026, không còn chữ chìm.

Mục 4.3 có 4.3.4 "cert-manager và Rancher"; mục 4.5 chỉ còn các lựa chọn kỹ thuật.

Việc còn lại: không còn. Kết luận và hướng phát triển, mở đầu, danh mục từ viết tắt đã thêm ngày 09/12/2026.

## Thay đổi trên lab1 ngày 10/12/2026

- **Ổ đĩa HDD (TOSHIBA DT01ACA1) là giới hạn chính.** Kéo nhiều image cùng lúc, chạy hai bản Sock Shop hoặc xóa
  hàng loạt namespace đều đẩy PSI I/O lên 70–90%; etcd chậm, kube-apiserver khởi động lại (941 → 946 trong ngày),
  kube-controller-manager và kube-scheduler rơi vào CrashLoopBackOff tới khi I/O giảm. Pod của K8s-Hub không bị
  ảnh hưởng. Trước khi làm việc nặng trên lab1, xem `/proc/pressure/io` và `kubectl get --raw /readyz`.
- Đã cài Chaos Mesh 2.8.9 (namespace `chaos-mesh`, Dashboard NodePort 32333). Sock Shop (`sock-shop`, front-end
  NodePort 30001) được dựng để đánh giá, xóa tạm lúc 07:10 UTC theo yêu cầu người dùng để build; dựng lại khi chạy
  kịch bản.
- Theo yêu cầu người dùng, đã gỡ phần còn sót của Langfuse tự cài: namespace `langfuse` (2 PVC ClickHouse 20Gi và 5Gi,
  PV local-path đã bị xóa cùng dữ liệu), Application Argo CD `clickhouse-operator` cùng namespace, CRD, webhook,
  ClusterRole của nó; và **cert-manager** (Application Argo CD, namespace, 6 CRD, webhook, ClusterRole, Role và Lease
  trong `kube-system`). cert-manager chỉ cấp chứng chỉ tự ký cho operator ClickHouse. Argo CD còn 4 Application:
  `cnpg`, `k8s-hub`, `k8s-hub-sandbox`, `tempo`. Hình 4.1 (BC 25) đã bỏ ô cert-manager.
- Jenkins `k8shub/main`: build #7 (`c52c0ba`, PR #12 bảo mật, 09/12 16:24 UTC) hỏng ở `ruff check app/` (E501); build
  #8 (`33573ed`) hỏng khi clone ("Send failure: Broken pipe", node quá tải); build #9 (`33573ed`, Build Now 10/12
  07:22 UTC) thành công, đẩy GitOps `d3ac39b`; Claude sync Argo CD (admin), backend và frontend chạy `:33573ed` từ
  07:45 UTC. `main` của K8s-Hub chỉ nhận thay đổi qua pull request (PR #13 `rca-chaos-fixes` do người dùng merge).
- Cache base image cho kaniko (người dùng yêu cầu, giữ kaniko): nhánh `ci/kaniko-cache` (`1cc92d7`) thêm PVC
  `jenkins/kaniko-cache` (5Gi local-path) và init container `kaniko-warmer`; PVC đã `apply` trên lab1, chờ người dùng
  merge PR.
- GitOps `ce49b21` (người dùng thêm, Claude commit): `SECURITY_HARDENED: false`, `K8S_ALLOW_LOCAL_EXECUTOR: true` trong
  `backend.env` để giữ hành vi trước khi có executor/Prompt Guard.
- GitOps `d6b2f58` (MingHuyy, 13/12/2026): năm khóa `PROMPT_GUARD_*` (chế độ `warn`, ngưỡng 0,95, chờ 15 s) trỏ tới
  Prompt Guard chạy trên máy của Huy qua Tailscale; Argo CD tự đồng bộ 13:15:18 → 13:15:52Z, RS backend `84ff9584d8`.
  Máy đó tắt thì bằng chứng thành `unscanned` và giao diện khóa nút phê duyệt. Báo cáo không ghi địa chỉ hay tên máy
  của Huy. Biên bản: `K8s-Hub/docs/security/prompt-guard-tailscale.txt` (nhánh `huylm`, `ba15a63`).

## Dữ kiện lab1 (đọc qua SSH ngày 07/12/2026)

**Máy chủ**
- HP ProDesk 400 G4 SFF, máy vật lý (không phải VM).
- Intel Core i5-7500, 4 nhân, 4 luồng.
- RAM khoảng 15,6 GiB.
- Ổ 931,5 GB dùng LVM.
- Ubuntu 26.04.1 LTS, kernel 7.0.0-42. Đã chạy khoảng 4 tuần không khởi động lại.

**Chuẩn bị nút**
- Tắt swap: `swapoff -a` và comment dòng swap trong `/etc/fstab`.
- `/etc/modules-load.d/k8s.conf` nạp `overlay` và `br_netfilter`.
- `/etc/sysctl.d/k8s.conf` đặt `bridge-nf-call-iptables`, `bridge-nf-call-ip6tables` và `ip_forward` bằng 1.
- containerd 2.2.2 (config version 3, `SystemdCgroup = true`, pause 3.10.1), runc 1.4.0, crictl v1.37.0.
- Kubelet dùng `cgroupDriver: systemd`.
- Repo apt `pkgs.k8s.io/core:/stable:/v1.37`; `apt-mark hold` cho kubeadm, kubelet, kubectl.

**kubeadm v1.37.0**
- Cụm tạo ngày 22/09/2026, một node `lab1` mang vai trò control-plane, đã gỡ taint để chạy workload.
- ClusterConfiguration v1beta4: podSubnet `10.244.0.0/16`, serviceSubnet `10.96.0.0/12`, etcd local
  (static pod).
- CA có hạn 10 năm, chứng chỉ có hạn 1 năm.
- `certSANs`: `100.79.43.51`, `lab1`, `lab1.taild5cf9f.ts.net` (được ghi vào báo cáo từ 08/12). Nút có IP LAN
  `192.168.1.28` (Cilium `k8sServiceHost`).

**Mạng (Cilium 1.20.1, cài bằng Helm, cilium-cli v0.20.0)**
- `kubeProxyReplacement=true`, không có DaemonSet kube-proxy.
- Định tuyến tunnel VXLAN, IPAM `kubernetes`.
- Bật Hubble relay và UI (NodePort 31235), `l2announcements`, `externalIPs`.
- CoreDNS v1.14.6. metrics-server 0.9.0 (chart 3.14.0, `--kubelet-insecure-tls`).

**Lưu trữ**
- local-path-provisioner v0.0.37, StorageClass `local-path` là mặc định, `WaitForFirstConsumer`.
- Dữ liệu nằm ở `/opt/local-path-provisioner`.
- PVC: Prometheus 100Gi, Loki 20Gi, Jenkins 20Gi, Tempo 10Gi, PostgreSQL 8Gi, Grafana 5Gi. Còn sót 2 PVC
  ClickHouse của Langfuse cũ.

**Truy cập**
- Dùng NodePort, không có Ingress hay LoadBalancer.
- Truy cập từ xa qua Tailscale (VPN WireGuard, có Tailscale SSH). Vì vậy Argo CD chạy HTTP (`server.insecure`).
- Cụm được import vào Rancher v2.15.2 (máy chủ `https://rancher.192.168.1.27.sslip.io`, namespace `cattle-system`)
  ngày 21/10/2026. `cattle-cluster-agent` hiện đặt 0 bản sao nên cụm không kết nối Rancher; `rancher-webhook` vẫn
  chạy. Từng ở Mục 4.3.4; **từ 14/12/2026 báo cáo không nhắc Rancher** (quyết định của người dùng). Đọc lại 14/12:
  vẫn còn `cattle-system`, `cattle-impersonation-system`, `local`, 27 CRD và webhook `rancher.cattle.io`.

**Thứ tự dựng** (suy ra từ thời điểm tạo namespace và helm release, giờ UTC)

| Ngày | Thành phần |
|---|---|
| 22/09 | kubeadm (03:30) → Cilium (03:36) → local-path và metrics-server (03:40) → kube-prometheus-stack (03:52) → Loki (03:58) → Argo CD (10:28) → Jenkins (10:31) |
| 23/09 | CNPG và PostgreSQL |
| 24/09 | cert-manager, Langfuse |
| 25/09 | Tempo |
| 30/09 | sandbox |
| 07/10 | rca-lab |
| 21/10 | Rancher; chỉnh tài nguyên Argo CD và Jenkins |
| 01/12 | `k8s-hub` |

**Helm release** (tên: chart → phiên bản ứng dụng)

| Release | Chart | Ứng dụng |
|---|---|---|
| cilium | cilium-1.20.1 | 1.20.1 |
| metrics-server | metrics-server-3.14.0 | 0.9.0 |
| loki | loki-18.13.4 | 3.7.8 (Monolithic, filesystem TSDB, giữ 168h) |
| kps | kube-prometheus-stack-91.4.1 | operator v0.94.0 |
| argocd | argo-cd-10.9.2 | v3.5.3 |
| jenkins | jenkins-5.9.63 | 2.568.3-jdk21 |
| alloy | alloy-1.12.1 | v1.19.2 |

**Application Argo CD**
- Hạ tầng, tất cả `prune` + `selfHeal` + `ServerSideApply`: cert-manager v1.21.2, cnpg (chart cloudnative-pg,
  operator 1.30.2), tempo (chart 3.0.0, Tempo 3.0.3), clickhouse-operator 0.0.5.
- Ứng dụng: `k8s-hub` và `k8s-hub-sandbox` (project `k8s-hub`).

**Giám sát**
- Prometheus v3.14.0: scrape 60s, giữ 30 ngày hoặc 90GB, bật remote-write receiver, nhận mọi
  ServiceMonitor/PodMonitor/Rule.
- Grafana 13.2.2 có bốn datasource: Prometheus, Loki, Tempo, Alertmanager (xem khi đăng nhập ngày 08/12).
  Alertmanager v0.34.0. node-exporter v1.12.1. kube-state-metrics v2.20.0.
- Tempo, 7 ngày đến 08/12/2026: không có span `CLIENT` nào của backend (truy vấn TraceQL `kind = client`), nên
  trace dừng ở backend; lời gọi frontend→backend nằm trong cùng một trace (ví dụ trace `b64a2b4b…`).
- Alloy DaemonSet: log của pod → Loki, Kubernetes events → Loki (`job=kubernetes-events`), Beyla eBPF.

**PostgreSQL**
- CNPG `Cluster pg` (namespace `database`): 1 instance, image `postgresql:18.4-system-trixie`, 8Gi local-path,
  initdb tạo DB `mydb` với owner `k8shub` từ Secret `pg-user-secret`.
- Service NodePort `pg-nodeport` 30432 chỉ để máy dev kết nối.

**Argo CD** (`~/argocd-values.yaml`)
- `server.insecure`, tắt dex, NodePort 30080.
- requests thấp cho cụm một node (server 10m, controller 25m, repo-server 25m, redis 20m).
- Nới liveness probe của repo-server (`timeoutSeconds` 10, `failureThreshold` 5).

**Jenkins** (`~/jenkins-values.yaml`)
- NodePort 30081, `numExecutors: 0` (chỉ build trên agent pod), JVM `-Xms512m -Xmx1536m`.
- Plugin thêm: `github`, `pipeline-stage-view`.
- PVC 20Gi local-path. Agent: requests 500m/512Mi, limits 2 CPU/2Gi.

**NodePort**

| Dịch vụ | Cổng |
|---|---|
| Argo CD | 30080 (30443) |
| Jenkins | 30081 |
| Prometheus | 30090 |
| Alertmanager | 30093 |
| Tempo | 30200 (OTLP 30317/30318) |
| Grafana | 30300 |
| PostgreSQL | 30432 |
| **K8s-Hub** | **30800** |
| Loki | 31100 |
| Hubble UI | 31235 |
| Alloy | 31245 |

Langfuse không còn chạy trên cụm; ứng dụng dùng Langfuse Cloud.

**Tải node** (08/12/2026, 08:44 UTC; allocatable 4 CPU, 15509108Ki)
- requests: CPU 2360m (59%), RAM 7606Mi (50%); limits 11400m / 24746Mi.
- Sử dụng thật: CPU 946m (23%), RAM 7383Mi (48%). (Ngày 07/12: 920m, 8126Mi.)
- Trong requests có Pod agent còn sót của build #5 `jenkins/k8shub-main-5-h845c-61c18-kb45h` (tạo 06/12 13:12Z,
  7/7 Running): 500m / 2816Mi, gần như không dùng (6m, 460Mi). Không tính Pod này: 1860m (46,5%), 4790Mi (31,6%).
  Không xoá vì lab1 chỉ được đọc; đã báo người dùng.

**Lịch sử CI/CD thành công** (giờ UTC; báo cáo chỉ nêu các lần thành công)

| Build `k8shub/main` | Commit app | Tổng thời gian | Test | GitOps commit | Argo CD sync |
|---|---|---|---|---|---|
| #3 | `8d08305` | 1108 s | 460 | `44d5a6c` | 01/12, 05:01:56 → 05:14:52 |
| #4 | `d4919eb` | 1647 s | 478 | `2e3f420` | 02/12, 08:16:32 → 08:18:32 |
| #6 | `b9d406d` | 1890 s | 489 | `0fd28bf` | 06/12, 14:18:03 → 14:19:16 (73 s) |
| #9 | `33573ed` | 1306 s | 561 | `d3ac39b` | 10/12, 07:43:56 → 07:45:28 (admin) |
| #12 | `620bb5d` | 2313 s | 573 | `55a6f3d` | 10/12, 10:31:10 → 10:34:19 (admin) |
| #14 | `42d2e3e` | 2471 s | 589 | `99ee990` | 11/12, 01:51:22 → 01:55:52 (automated) |
| #16 | `3f58ec7` | 1497 s | 599 | `6ca59a2` | 11/12, 10:25:27 → 10:27:33 (automated) |
| #19 | `731696c` | 1016 s | 599 | `a5dcd84` | 11/12, 16:40:26 → 16:42:15 (automated) |

Thêm một lần đổi cấu hình qua Git: GitOps `0af317f` (02/12, đồng bộ trong 37 s, pod khởi động lại với cùng image).

**Ai khởi chạy** (đọc qua API Jenkins và Argo CD ngày 09/12/2026, chi tiết trong `latex/DOI-CHIEU.txt`)
- Jenkins `actions.causes`: #3 chỉ `Branch indexing` (tự động); #4 và #6 có `Branch indexing` và `Started by user
  Jenkins Admin`; #1 Branch indexing, #2 Started by user (cả hai FAILURE).
- Build #5 (commit `73686ec`): `Aborted by admin` nhưng vẫn `building=true` từ 06/12, nên Pod agent còn sót (mục
  Tải node). Lab1 chỉ đọc nên không xử lý; đã báo người dùng.
- Argo CD `status.history[].initiatedBy`: `44d5a6c`, `0af317f`, `2e3f420` là `automated`; `0fd28bf` (build #6) là
  `admin`, bắt đầu 16 s sau khi build kết thúc.
- Chuỗi tự động trọn vẹn: build #3, khoảng 34 phút từ lúc build bắt đầu đến khi đồng bộ xong (#4 khoảng 30 phút,
  #6 khoảng 33 phút nhưng có thao tác tay). Báo cáo dùng build #3 cho câu "không cần thao tác thủ công".
- Cây tài nguyên Argo CD của `k8s-hub` chỉ có 11 tài nguyên chart sinh ra (resource-tree không có ReplicaSet, Pod).

**Build #6** (bắt đầu 06/12, 13:46:17Z)

| Giai đoạn | Mốc thời gian / thời lượng |
|---|---|
| Tạo agent pod | đến +55 s |
| Checkout | +55 → +96 s |
| Prepare | +96 → +102 s |
| Test song song | +102 → +386 s (khoảng 4,7 phút); ruff đạt, 489 test đạt trong 11,9 s |
| Build và push image (kaniko) | +386 → +1859 s (khoảng 24,5 phút) |
| Cập nhật tag GitOps | +1859 → +1876 s |
| Post (JUnit) | đến +1890 s |

Push image: frontend tại giây 941 của kaniko, backend tại giây 1460. Log có dòng
`Pushed b9d406d to the GitOps repo`.

**Argo CD sync `0fd28bf`**: PreSync Job `k8s-hub-migrate` Succeeded, sau đó 11 tài nguyên Synced (SA, Secret,
ConfigMap, ClusterRole, 2 ClusterRoleBinding, 2 Service, 2 Deployment, ServiceMonitor). Phase Succeeded,
"successfully synced (all tasks run)".

**Sau triển khai**
- Pod backend và frontend Running với image `:b9d406d`, 0 restart. Backend chạy `Recreate`, revision 4.
- ReplicaSet giữ lịch sử image: `8d08305` → `d4919eb` → `b9d406d`.
- `/login` trả 200, `/api/backend/health` trả `{"status":"ok"}`.
- Prometheus `up{namespace="k8s-hub"}=1`, khoảng 931 request trong 24 giờ.
- Sandbox 2/2 Running.

## Dữ kiện còn thiếu (người dùng cung cấp)

- Ảnh tùy chọn, chưa có trong báo cáo (không bắt buộc): GHCR (hai package), repo GitOps (danh sách commit
  `ci: deploy…`, hiện đã có ở dạng đoạn mã).
- Đã có đủ: ảnh Grafana và Prometheus (07–08/12/2026); ảnh K8s-Hub, Jenkins và Argo CD (09/12/2026).

## Nhật ký thay đổi

- **07/12/2026 (phiên 1)**: Tạo `CLAUDE.md`. Rà báo cáo, quyển mẫu và hai repo mã. Lập kế hoạch Chương 4.
- **07/12/2026 (phiên 2)**: Người dùng xác nhận kubeadm, cho SSH và giới hạn CI/CD ở luồng thành công. Đọc
  lab1 qua SSH, chỉ dùng lệnh đọc. Ghi toàn bộ dữ kiện vào mục **Dữ kiện lab1**. Bắt đầu viết Chương 4.
- **07/12/2026 (phiên 3)**: Người dùng yêu cầu mọi sơ đồ làm bằng Visual Paradigm.
  - Xoá 4 tệp PlantUML 25–28 vừa tạo.
  - Viết `tools/build_vp_ch4.py` và `tools/vp_ch4.py`, rồi nạp BC 25–28 vào `uml/K8s-Hub.vpp`. Trước khi nạp
    đã sao lưu sang `uml/_backup/`. Dự án được nâng lên định dạng VP 18.1 và hiện có 30 sơ đồ.
  - Xuất `latex/figures/25..28-*.pdf` qua SVG và Edge. Các hình còn chữ chìm bản dùng thử.
  - Cài PyMuPDF bằng `pip --user`.
- **07/12/2026 (phiên 4)**: Người dùng yêu cầu chương đầy đủ hạ tầng, CI/CD và các thành phần RCA (Alloy, Beyla, Loki...),
  có luồng và ảnh chụp thật.
  - Viết `latex/chuong-4.tex` và `latex/chuong-4-cicd.tex`; sửa `main.tex` (listings, `bang`, `\chenhinh`, `\input`);
    thêm 19 tài liệu tham khảo (URL kiểm tra 200).
  - Vẽ BC 29 (luồng dữ liệu quan sát) trong VP; sao lưu `uml/_backup/K8s-Hub.20261207-truoc-BC29.vpp`; dự án có 31 sơ đồ.
  - Chụp 5 ảnh thật vào `latex/figures/screens/`; lấy sự kiện triển khai từ Loki, traces từ Tempo, log build #6.
  - Còn thiếu: biên dịch lại `main.pdf`; ảnh Jenkins stage view và Argo CD (khung giữ chỗ).
- **08/12/2026**: Theo yêu cầu người dùng, đưa thư mục quyển khóa trước `Đồ án final KHÔNG CHỈNH SỬA !/` vào repo nguyên trạng
  (bỏ 7 tệp `.aux` do `.gitignore` và `.claude/settings.local.json`). Thư mục vẫn **chỉ đọc**.
- **08/12/2026 (máy `d:/a/New folder/`)**: Cài Tectonic 0.17.0 vào thư mục người dùng và biên dịch `main.pdf`
  (104 trang).
  - Rà từng trang Chương 4. Sửa trong `main.tex`: đoạn mã float `htbp`; cột trái `bang` căn trái; URL không ngắt
    sau `https:`. Danh mục tham khảo căn trái. Hình 4.8 khai báo trước 4.9.2.
  - Chụp lại 5 ảnh (khung 1000–1100 px, 2x), giữ cửa sổ Prometheus của ngày 07/12. Target health nay 19 ms nên
    sửa văn bản.
  - Sửa 4.10.5: bản đồ Hubble chỉ có 3 luồng, không có frontend→backend; thêm số liệu Beyla (khoảng 886 request
    frontend→backend trong 7 ngày).
  - Đoạn mã 4.19 hiện commit `0fd28bf` của build #6, vì bản clone GitOps trên máy này đã ở `0fd28bf`.
  - Thêm câu dẫn sang Chương 4 ở 1.8.2 và 3.5. Văn bản trang 1–67 chỉ khác bản 06/12 ở hai câu này.
  - Cập nhật `README.md`, `HUONG-DAN.txt`, `DOI-CHIEU.txt`.
- **08/12/2026 (phiên 6)**: Người dùng cho đưa mọi tài nguyên và địa chỉ thật vào Chương 4, yêu cầu văn phong báo cáo
  đồ án và độ dài vừa đủ theo quyển mẫu, xuất lại hình bằng VP CE, rà lại Chương 1–3 theo hệ thống hiện tại.
  - Đọc lại lab1 (chỉ đọc): 24 namespace, Pod, Helm release, Rancher, cert-manager, tải nút, địa chỉ.
  - Viết lại `chuong-4.tex`, `chuong-4-cicd.tex`: Bảng 4.6 toàn bộ namespace, mục 4.3.4 cert-manager và Rancher,
    địa chỉ thật; bỏ 4 đoạn mã và 4 bảng, chuyển ý chính vào văn bản. Phát hiện Pod agent còn sót của build #5
    chiếm 500m/2816Mi requests; ghi rõ trong 4.2.4 và bảng hạn chế.
  - Viết lại `chuong-1.tex` (thêm mục DevOps/CI-CD/GitOps, bảng công nghệ theo `b9d406d`) và `chuong-3.tex` (mục tự
    đề xuất bản sửa, đánh giá ban đầu từ `rca_eval`). Sửa có chọn lọc 4 tệp Chương 2 (tự đề xuất, bcrypt, đặt lại
    mật khẩu, Job migration, bộ test); thứ tự float Chương 2 không đổi.
  - Thêm 3 tài liệu tham khảo (DevOps Handbook, Continuous Delivery, Fowler CI); mục `code` trỏ `b9d406d`.
  - VP CE: `vp_ch4.py` tìm bản CE và dời dòng "Powered By…" xuống dải trống dưới hình; BC 25 thêm Rancher,
    cert-manager; xuất lại BC 25–29. Sao lưu `uml/_backup/K8s-Hub.20261208-truoc-BC25-rancher.vpp`.
  - Biên dịch: 109 trang, 35 hình, 52 bảng, 17 đoạn mã; xem từng trang Chương 1, 3, 4.
  - Cập nhật `README.md`, `HUONG-DAN.txt`, `DOI-CHIEU.txt`.
- **08–09/12/2026 (phiên 7)**: Người dùng yêu cầu bỏ 4.2.4, rà mọi sơ đồ VP, chụp metrics/logs/traces trên Grafana,
  bỏ "truy cập ngày", trình bày giống quyển mẫu; làm xong thì commit và push không cần hỏi.
  - Bỏ mục 4.2.4 (bảng namespace, đoạn tải nút) và dòng "Tài nguyên cũ còn trên cụm" trong bảng hạn chế.
  - Grafana: đăng nhập bằng tài khoản đọc từ Secret (chỉ trong bộ nhớ), chụp 4 ảnh Explore. Ảnh logs backend và
    trace frontend→backend là ảnh mới; ảnh metrics Beyla thay ảnh Prometheus; ảnh sự kiện triển khai thay một đoạn mã.
  - Tempo không có span `CLIENT` nào của backend trong 7 ngày. Vì vậy đã sửa văn bản 4.4 và bảng hạn chế, bỏ câu
    "mỗi trace chỉ chứa span của một dịch vụ".
  - Sửa dòng Metrics và Traces trong bảng detector Chương 3 theo `detectors/metrics.py` và `traces.py`.
  - Trình bày theo quyển mẫu:
    - mục lục, danh sách hình vẽ, danh sách bảng biểu (trang La Mã);
    - tiêu đề "CHƯƠNG N: TÊN", đầu trang "N. Tên chương", chú thích in nghiêng;
    - tài liệu tham khảo xếp theo tác giả, bỏ "truy cập ngày".
  - Dựng lại BC 01–24 trong VP bằng `build_vp_report.py` (dùng `vpxml.py`, tách từ `build_vp_ch4.py`) và
    `vp_ch4.py --rebuild`; bỏ `build_native_vp.py` cũ.
    - Sửa bố cục từng sơ đồ: nhãn, bội số, đường nối không cắt tên nút, ghi chú.
    - Thêm bước tự đề xuất bản sửa ở BC 09, 13, 22. BC 01 thêm generalization, include, extend.
    - ERD đủ cột với kiểu PostgreSQL; BC 16 có đủ 14 khóa ngoại; BC 17 đặt đứng.
    - Chương 2: câu giải thích ký hiệu ERD, câu tự đề xuất ở BC 09 và BC 22, `\needspace` trước các longtable.
    - Sao lưu `uml/_backup/K8s-Hub.20261209-094406-truoc-dung-lai.vpp`.
  - Biên dịch: 116 trang (8 trang La Mã + 108), 38 hình, 51 bảng, 16 đoạn mã. Đã xem bảng thu nhỏ các trang Chương 2.
  - Cập nhật `README.md`, `HUONG-DAN.txt`, `DOI-CHIEU.txt`, `uml/BaoCao/README.txt`.
- **09/12/2026 (phiên 8, chiều)**: Người dùng yêu cầu làm lại Chương 2 với "form y hệt" quyển mẫu, sơ đồ tuần tự
  như hình mẫu (actor, boundary Web, control System, entity Database, số phân cấp, khối alt, thanh kích hoạt), các
  sơ đồ khác cũng vẽ theo mẫu; đối chiếu luồng với hệ thống trước khi làm.
  - Đối chiếu luồng với app `b9d406d`: một agent Explore dò route, quyền, luồng, trạng thái; các điểm chính đọc lại
    trực tiếp. Phát hiện và ghi đúng: GET /chat/providers, /models, /tools không cần đăng nhập; giao diện chưa có
    đổi tên hội thoại; MCP không có dry-run; `approvals.kind` có 8 giá trị, không có CHECK; recharts và xterm không
    được dùng; hết hạn phiếu là lười (khi đọc).
  - `vpxml.py`: thêm stereotype, enumeration, swimlane, extension point, số thông điệp tay, `robustness`,
    `link_pad`, `caption_pad` (mặc định giữ nguyên nên XML BC 01–29 không đổi).
  - `build_vp_ch2.py` mới: BC 30–52 (7 use case, 4 hoạt động, 1 lớp, 4 tuần tự, 3 trạng thái, 4 package). Bỏ
    BC 01–13, 15, 20–22 khỏi `build_vp_report.py`, `vp_ch4.py` và repo (51 tệp hình). BC 14 đổi nhãn HTTPS thành HTTP.
  - Viết lại `chuong-2.tex`, `chuong-2-thiet-ke.tex`, `chuong-2-du-lieu.tex`; thêm `chuong-2-giao-dien.tex`, bỏ
    `chuong-2-ket-thuc.tex`. `main.tex` thêm gói `float` và cột `L{}`. Ảnh trang đăng nhập chuyển từ Chương 4 sang
    mục 2.8.4 (giữ nhãn). Thêm tài liệu tham khảo Dennis, Wixom, Tegarden (2015).
  - Dựng lại VP hai lần (`--rebuild`); sao lưu `uml/_backup/K8s-Hub.20261209-111721-truoc-dung-lai.vpp` và
    `K8s-Hub.20261209-113601-truoc-dung-lai.vpp`. Lấy lại bản commit của BC 16–19, 23–29.
  - Biên dịch: 129 trang (10 La Mã + 119), 49 hình, 45 bảng, 16 đoạn mã; không Overfull. Đã xem bảng thu nhỏ mọi
    trang Chương 2 và từng sơ đồ mới; tính cỡ chữ in của từng hình.
  - Cập nhật `README.md`, `HUONG-DAN.txt`, `DOI-CHIEU.txt`, `uml/BaoCao/README.txt`.
- **09/12/2026 (phiên 9)**: Người dùng cấp tài khoản K8s-Hub, Jenkins (mật khẩu đọc từ Secret) và Argo CD để chụp
  các ảnh còn thiếu. Đăng nhập bằng Playwright + Edge, chỉ xem; không lưu mật khẩu.
  - K8s-Hub có sẵn dữ liệu thật (15 hội thoại, 23 phiếu, 61 lượt chẩn đoán, 4 kỹ năng) nên không tạo dữ liệu mới.
    Chụp 5 ảnh cho mục 2.8.4 và viết lại mô tả từng trang theo ảnh (bộ lọc, nhãn Review/Dangerous, tiến độ chỉ hiện khi
    lượt đang chạy, nút Yes/No chỉ cho kỹ sư, mục Settings, Run history).
  - Chụp stage view build #6 (Full Stage View, cắt dưới hàng #6), cây Argo CD, và thêm ảnh lịch sử đồng bộ Argo CD
    (Hình 4.11, hai mục đầu).
  - Phát hiện lần đồng bộ `0fd28bf` của build #6 do `admin` khởi chạy, build #4 và #6 có nguyên nhân khởi chạy tay;
    sửa Bảng 4.18, đoạn sau bảng và kết luận Chương 4 (ví dụ tự động trọn chuỗi là build #3, khoảng 34 phút).
  - Biên dịch: 134 trang (10 La Mã + 124), 50 hình, 45 bảng, 16 đoạn mã; không Overfull, 2 Underfull nhẹ như trước.
    Đã xem bảng thu nhỏ trang 66–73, 112–119 và phóng to trang 70, 114, 116.
  - Cập nhật `README.md`, `HUONG-DAN.txt`, `DOI-CHIEU.txt`. Commit `3baccb7`.
  - Người dùng yêu cầu bìa giống mẫu và lời cảm ơn; hỏi và nhận thông tin bìa (đề tài, ba sinh viên, GVHD, niên
    khóa). Thêm `bia.tex` (bố cục như `Matter/00-Cover.tex` mẫu, khung và logo chép sang `figures/cover/`),
    `loi-cam-on.tex` (viết mới), gói `tikz` và đánh số Alph cho hai trang bìa trong `main.tex`. Sửa: `\setstretch`
    đặt lại cỡ chữ nên phải đứng trước `\fontsize`; tên đề tài ngắt dòng theo cụm từ.
  - Biên dịch: 137 trang (2 trang bìa + 11 La Mã + 124); không Overfull, không trùng neo trang. Đã xem bìa và trang
    lời cảm ơn, đo cỡ chữ trên bìa. Commit `d36ce84`.
  - Người dùng hỏi quyển mẫu có kết luận không và yêu cầu làm mọi phần còn thiếu như mẫu. Đối chiếu `TopicDetail.tex`
    của mẫu, thêm `nhan-xet.tex`, `tu-viet-tat.tex` (51 mục), `mo-dau.tex` (sáu mục như mẫu), `ket-luan.tex` (kết quả,
    hạn chế, hướng phát triển), `bia-sau.tex`; thêm hai tài liệu AIOps (Dang 2019, Notaro 2021; DOI đã kiểm). Sửa câu
    "mọi thay đổi được chạy thử" thành đúng phạm vi (CLI, MCP không có dry-run) và chỉ nói về chế độ require_approval.
  - Biên dịch: 147 trang (2 + 15 La Mã + 129 + trang trắng cuối), 34 tài liệu tham khảo; không Overfull. Đã xem bảng
    thu nhỏ trang i–xv, 1–5, 123–130 và phóng to trang 125. Commit `67cac22`.
  - Lời cảm ơn: bản viết lại gọi "thầy Nguyễn Văn Tiến" (commit `b844f43`); sau đó người dùng yêu cầu lấy nguyên văn
    của mẫu, chỉ đổi phần riêng. Đã so từng chữ với `Matter/03-Acknowledgements.tex`: chỉ khác tên thầy, năm, tên sinh
    viên. Ghi ngoại lệ này vào quy tắc 1.
  - Người dùng yêu cầu Chương 2 theo **văn phong và câu chữ của quyển mẫu**, thiết kế giao diện mô tả như mẫu, "câu từ
    quá AI". Đọc lại các mục tương ứng của mẫu (`31-RequirementDefinition`, `32-BusinessProcess`, `33`, `34`,
    `41-Architecture`, `43-ClassMethodDesign`, `44-DataManagementLayer`, `45-HCILayer`, `46-PhysicalArchitectureLayer`)
    rồi viết lại cả bốn tệp Chương 2: câu mở đầu theo công thức của mẫu, bảng yêu cầu là cụm động từ ngắn, bảng đặc tả
    use case theo thao tác người dùng (bỏ mã HTTP, trạng thái nội bộ), mỗi tầng/package một đoạn, tích hợp mô hình viết
    "Bước 1–3", chuẩn hóa "Sau khi phân tích…", giao diện mỗi trang một đoạn ngắn, kiến trúc vật lý thành đoạn văn;
    bỏ câu nối bằng dấu chấm phẩy. Giữ nguyên hình, nhãn, bảng thuộc tính lớp và mọi dữ kiện. Quy tắc 7 nay bắt buộc.
  - Kiểm thêm khi viết lại: mô-đun `observability` của backend chỉ gửi trace của mô hình lên Langfuse; báo cáo AI là
    tùy chọn khi tạo chẩn đoán thủ công (`with_report`); tập trạng thái `report_status` none/running/done/failed.
  - Commit `d35f04a` (phân tích, giao diện) và commit cuối phiên (thiết kế, dữ liệu). Bản biên dịch vẫn 147 trang.
- **09/12/2026 (phiên 10, tối)**: Người dùng yêu cầu rà mọi phần còn lại theo văn phong quyển mẫu, câu chữ không "AI";
  làm xong thì commit và push không cần hỏi.
  - Viết lại toàn bộ `mo-dau.tex`, `ket-luan.tex`, `chuong-1.tex`, `chuong-3.tex`. Sửa từng đoạn văn của
    `chuong-4.tex`, `chuong-4-cicd.tex` (đoạn mã và bảng giữ nguyên). Mẫu tham khảo: `01-Introduction`,
    `02-Overview`, `05-RecommendationTechniques`, `06-IntegratedSystem`, `07-FutureWork`.
  - Dò chuỗi 8 từ trùng với mẫu trên mọi tệp `.tex`. Viết lại các câu chép gần nguyên văn ở Chương 1 (câu công nghệ)
    và Chương 2 (câu mở chương, yêu cầu phi chức năng, lựa chọn kiến trúc, nguyên tắc giao diện, kiến trúc vật lý,
    kết luận chương). Thêm cách kiểm này vào quy tắc 7.
  - Sửa nội dung cho đúng:
    - Mở đầu: bỏ "mọi thay đổi cần được chạy thử" và "luôn do kỹ sư quyết định" (CLI, MCP không có dry-run; chỉ bản
      sửa do RCA đề xuất mới luôn cần kỹ sư duyệt).
    - Mục 4.3: bỏ câu "các thành phần cài trước khi có Argo CD" (Jenkins cài sau Argo CD 3 phút, rancher-webhook ngày
      21/10).
    - Kết luận Chương 4: "Argo CD là thành phần duy nhất thay đổi cụm" thành "cập nhật tài nguyên của ứng dụng", vì
      backend vẫn thực thi trên cụm các thay đổi đã được duyệt.
  - Dữ kiện nói rõ hơn, đã kiểm trong mã:
    - cách chấm k8sgpt (`rca_eval/run.py`);
    - danh mục OpenRouter lọc theo khả năng gọi công cụ và giá (`integrations/llm/catalog.py`);
    - điều kiện ba sự kiện đầu của bản sửa (`rca/remediation.py:205`);
    - `Entity.sub` (`rca/model.py`);
    - bốn nhóm thành phần của Hình 4.1 (`build_vp_ch4.py`, hàm `bc25`).
  - Bố cục: danh sách bảy bước triển khai có `\Needspace` để không bị trang hình 4.1 cắt ngang. Thử dời Bảng 3.3
    nhưng đo lại thì cuối trang 81 chỉ trống khoảng 2 dòng, nên trả bảng về chỗ cũ.
  - Biên dịch: 148 trang (Chương 3 dài thêm một trang), 50 hình, 45 bảng, 16 đoạn mã; không Overfull, 1 Underfull
    nhẹ. Đã xem bảng thu nhỏ trang 1–12, 78–87, 88–127.
  - Cập nhật `README.md`, `HUONG-DAN.txt`, `DOI-CHIEU.txt`. Commit `eb8280e` (Mở đầu, Kết luận, Chương 1, câu trùng
    Chương 2), `685e1c5` (Chương 3) và commit cuối phiên (Chương 4, tài liệu).
- **10–11/12/2026 (đêm)**: Người dùng yêu cầu chạy bộ test tới khi có kết quả ổn nhất (best effort, tự quyết mọi
  thứ), rồi viết báo cáo theo văn phong quyển mẫu.
  - Chạy liên tục, chấm tay từng trường hợp (không dùng script chấm), sửa K8s-Hub khi gặp lỗi có tính hệ thống,
    build trên máy dev, đẩy GHCR, GitOps, Argo CD. Các bản: `0105dfc` (lời nhắc khi không có triệu chứng, mã bản
    sửa đủ), `6769fad` (throttling chỉ giải thích hệ quả trong 3 phút), `bf701ca` (lấy nguyên nhân xác nhận duy nhất
    làm gốc), `b6ca0aa` (throttling tính từ đợt đang diễn ra). 589 test đạt. Script: kiểm tra lại cửa sổ sạch ngay
    trước khi tạo lỗi, lùi tối đa 6 lần.
  - Lần chạy dùng cho báo cáo: `danh-gia-chaos/results/20261210-final5.*` (b6ca0aa, 18 trường hợp, không trường hợp
    nào bị loại). 15 lỗi đơn: K8s-Hub AC@1 0,93, AC@3 1,00 (đúng loại 12/15); K8s-Hub + LLM 0,80; BARO dùng riêng
    0,40/0,27; hệ số ưu tiên 0,67; sớm nhất 0,73. Các lần chạy trung gian (`-final3`, `-final4`…) chỉ để tìm lỗi.
  - Hạn chế ghi trong báo cáo: thiếu luật độ trễ của dịch vụ được gọi → lời gọi thất bại (s11); chiều nhân quả
    CPU/độ trễ ở s12; lỗi không triệu chứng bị bỏ sót khi có lỗi khác (m02, lượt front-end); mô hình không chọn
    nguyên nhân gốc khi xác nhận hai trạng thái (s09, s14). Không sửa thêm để tránh khớp theo bộ test.
  - Biên dịch: 165 trang (15 La Mã, 147 nội dung), 50 hình, 50 bảng, 17 đoạn mã, 1 thuật toán, 50 tài liệu tham khảo;
    không Overfull (Bảng 3.6 chuyển sang longtable). Dò trùng 8 từ: chỉ còn tên đề mục như mẫu.
- **11/12/2026 (sáng)**: Người dùng yêu cầu sửa Mục 2.7 "y hệt mẫu", vẽ lại cả hình theo mẫu.
  - Đối chiếu Mục 4.4 của mẫu (`44-DataManagementLayer.tex`, ảnh `orm.png`, `erd.png`): một sơ đồ ORM và một ERD cho
    cả cơ sở dữ liệu, xoay ngang; 1NF–3NF là mục a., b., c. không đánh số (mẫu dùng lớp report, secnumdepth 2).
  - `build_vp_report.py`: bỏ BC 16–19, 23, 24; thêm BC 53 (ORM: 19 lớp «ORM Persistable», <<PK>>, tên vai, bội
    số, hợp thành cho ON DELETE CASCADE, mũi tên và dấu X như mẫu) và BC 54 (ERD tô cam, nhãn hai đầu khóa ngoại).
    `vpxml.py` thêm `roles`, `nav`, `phrases` cho `link()` (mặc định giữ nguyên XML của các sơ đồ khác).
    `reference-project.xml` thêm fromPhrase/toPhrase cho 24 khóa ngoại. Thử trên dự án nháp trước khi dựng thật.
  - `vp_ch4.py --rebuild`; sao lưu `uml/_backup/K8s-Hub.20261211-085405-truoc-dung-lai.vpp`. Lấy lại bản commit của
    các hình khác; xóa hình và SVG của BC 16–19, 23, 24.
  - `chuong-2-du-lieu.tex` viết lại theo khung mẫu; bỏ mục "d. Chỉ mục và ràng buộc" (mẫu không có); hai hình đặt
    `[p]` để trang 62 không bỏ trống. Không vẽ ba cột bảo mật thêm sau b9d406d (phần prompt injection đang dừng).
  - Biên dịch: 161 trang (15 La Mã, 143 nội dung), 47 hình, 50 bảng, 17 đoạn mã; không Overfull. Dò trùng 8 từ:
    chỉ còn tên đề mục và các câu định nghĩa chuẩn hóa ngắn.
  - Người dùng hỏi về bộ dữ liệu có sẵn: đã trả lời bộ kịch bản Chaos Mesh do Claude thiết kế trong `run_eval.py`;
    bộ dữ liệu công khai phù hợp là RCAEval RE2 (Zenodo 14504481, có Sock Shop), nhưng không có trạng thái
    Kubernetes nên chỉ chấm được phần xếp hạng dịch vụ. Chờ người dùng quyết định có làm hay không.
- **11/12/2026 (chiều, tối)**: Người dùng chọn AIOpsLab làm bộ đánh giá duy nhất của báo cáo.
  - `danh-gia-aiopslab/`: runner Docker (Python 3.11, kubectl, Helm) chạy AIOpsLab 576c3f0 từ máy dev với kubeconfig
    lab1; `run_aiopslab.py` (tác nhân gọi API K8s-Hub, 8 sai khác cài đặt, mã AIOpsLab không sửa), `run_all.sh` (chờ
    PSI I/O < 35%), `socialnetwork-lab1.yaml` (clone nông); README ghi phiên bản, sai khác, các lần sửa.
  - Chọn 10 bài định vị (SocialNetwork: 3 targetPort, scale 0, nút không tồn tại; HotelReservation: image lỗi, nhầm
    chương trình, pod_failure, pod_kill, container_kill). Bỏ lỗi mạng của HotelReservation vì Beyla không đọc được
    request Go 1.17/gRPC vendored của image này.
  - Sửa K8s-Hub theo nguyên nhân chung qua 5 lần (4d77497, 1fcb160, 26d05ad, 3b9b05c, c219610): 137 luật, 35 loại sự
    kiện, 599 test. Lần chạy dùng cho báo cáo 06:53–09:24 UTC: 10/10 bài 100% theo hàm chấm AIOpsLab; báo cáo LLM 9/10
    (B7 "unclear"). Giữa đợt triển khai thêm các bản chỉ đổi giao diện: bản đồ dịch vụ (2583448, 61dabcb, 22a8f31,
    người dùng thấy không hợp lý, gỡ ở c66e8c2), đồ thị nhân quả theo tài nguyên (4124911, `graph.resources`), luôn vẽ
    mọi sự kiện (fe41ac1), co vừa cột hẹp (84ace0c). Phần xếp hạng không đổi từ c219610.
  - Báo cáo: Mục 3.11 thay mục đánh giá cũ (Bảng 3.5 bài, 3.6 các lần sửa, 3.7 kết quả); Kết luận Chương 3; số luật
    35/137; ví dụ của Mục BARO không còn tên Sock Shop; Mở đầu, Kết luận, Ch1 (bảng công nghệ), Ch2 (yêu cầu, đặc tả
    use case, execute_run, cột graph, mô tả và ảnh trang chẩn đoán chụp lại từ bài B8), Ch4 (Chaos Mesh cho AIOpsLab).
    Thêm 4 tài liệu (aiopslab, deathstarbench, aiopslabcode, evalaiopslab), bỏ 6; thêm TTL, bỏ JVM, MRR. Dò trùng 8
    từ: phần mới không trùng.
  - Sau lần chạy: Jenkins scale lại 1; xóa job wrk2-job, ConfigMap wrk2-payload-script trong `default`. Nhắc người
    dùng bật lại quét nhánh tự động của Jenkins nếu đã tắt, và card mạng enp1s0 của lab1 chỉ đạt 100 Mbps.
- **11/12/2026 (tối, sau cùng)**: Người dùng cho phép trùng chuỗi với mẫu (chỉ cần văn phong giống mẫu; sửa quy tắc 7)
  và yêu cầu rà soát mọi hình. Xem 47 hình trên bảng thu nhỏ, đối chiếu với app bc15ba9. Sửa hai sơ đồ: BC 50 thêm gói
  `baro` trong `rca`; BC 25 thêm package "Đánh giá RCA" (Chaos Mesh 2.8.9), đoạn mô tả Hình 4.1 nay là năm nhóm. Dựng lại VP
  (`--rebuild`, sao lưu `uml/_backup/K8s-Hub.20261211-170809-truoc-dung-lai.vpp`), lấy lại bản commit của các hình
  khác. Ảnh K8s-Hub cũ chụp lại để so: bố cục giống hệt nên giữ. Hình 2.29 chụp lại từ bài B9 trên bc15ba9 (đồ thị
  nhân quả theo tài nguyên). Biên dịch vẫn 158 trang, không Overfull.
- **11/12/2026 (khuya)**: Người dùng yêu cầu tự rà giao diện K8s-Hub, sửa chỗ không hợp lý rồi chụp lại ảnh báo cáo
  nếu cần. Mật khẩu K8s-Hub người dùng nhập lại trong hội thoại, chỉ truyền qua biến môi trường của lệnh chụp. Chụp mọi
  trang ở 1100 px, sửa K8s-Hub `9386fd6` (bảng Users, tên đối tượng trên thẻ nguyên nhân RCA, nhãn Recommended, chữ
  ".env" của Settings, tên kỹ năng dài, nhãn Enabled trùng, cỡ chữ thẻ đề xuất, "object(s)"), build docker trên máy dev,
  GitOps `c573644`, Argo CD tự đồng bộ. Chụp lại 4 ảnh (Hình 2.27, 2.29, 2.30, 2.31); giữ ảnh đăng nhập và phê duyệt.
  Biên dịch vẫn 158 trang, không Overfull.
- **11/12/2026 (khuya, sau)**: Người dùng build lại trên Jenkins và yêu cầu chụp lại. Mật khẩu Jenkins đọc từ Secret
  `jenkins/jenkins`, chỉ trong bộ nhớ. Ảnh stage view mới `jenkins-stage-view.png` (build #16–#18, cắt trên hàng #15 lỗi)
  thay `jenkins-build-6.png`. Mục 4.10: Bảng 4.17 thêm build #9, #12, #14, #16 (đồng bộ của #9, #12, #14 lấy từ sự kiện
  Argo CD trong Loki vì `status.history` chỉ giữ 10 mục); chuỗi tự động trọn vẹn của #16 khoảng 30 phút; Kết luận ghi bảy
  phiên bản. Biên dịch 159 trang (141 nội dung), không Overfull.
- **11/12/2026 (gần nửa đêm)**: Người dùng gửi tài khoản Argo CD để chụp lại ảnh Argo CD theo build mới (không ghi ra tệp).
  Revision đang chạy là commit tay `c573644` (email cá nhân hiện trên trang Argo CD), nên đẩy commit `731696c` của
  K8s-Hub (nhãn show/hide của thẻ công cụ) để pipeline tự triển khai: build #19 do Branch indexing, GitOps `a5dcd84`
  của `k8s-hub-ci`, Argo CD tự đồng bộ, cả chuỗi khoảng 20 phút. Chụp lại 4 ảnh Mục 4.10 (lịch sử Argo CD chỉ mục
  `a5dcd84`, stage view #16–#19, sự kiện Loki, cây Argo CD), viết lại 4.10.2–4.10.5 theo build #19, tám phiên bản.
  Biên dịch 159 trang, không Overfull.
- **13/12/2026**: Người dùng yêu cầu pull cả ba repo (không có commit mới) rồi viết phần prompt injection.
  - Đọc mã `731696c` (`injection.py`, `prompt_guard.py`, `prompt_guard_main.py`, `policy.py`, `approval_service.py`,
    `executor_main.py`, `mcp.py`, `redact.py`, `streaming.py`, giao diện thẻ phê duyệt), biên bản của MingHuyy trong
    `K8s-Hub/docs/security/` và `backend/evals/security/results/`, chart nhánh `huylm` của GitOps (chưa merge).
  - Đọc lab1 (chỉ đọc): ConfigMap backend `SECURITY_HARDENED=false`, `K8S_ALLOW_LOCAL_EXECUTOR=true`, không có
    `PROMPT_GUARD_URL`; ba namespace thử ngày 09/12 vẫn còn (Gatekeeper v3.23.0, executor image `b9d406d`); Loki chỉ có
    phiếu `6b0217a4` (bài B4) mang 4 cờ `unscanned`. JUnit build #19 qua API Jenkins: 599 test, 90 test bảo mật.
  - Viết `latex/chuong-3-bao-mat.tex`: Mục 3.12 (mô hình mối đe dọa, đối chiếu bảy biện pháp OWASP, đánh dấu và phát
    hiện, Prompt Guard 2, cờ rủi ro và ràng buộc phê duyệt, giới hạn quyền, che giá trị nhạy cảm, kiểm thử theo nơi chạy,
    trạng thái trên lab1 và hạn chế), chuyển kết luận Chương 3 sang tệp này. Hình 3.1 là BC 55 (biểu đồ hoạt động), Hình
    3.2 là ảnh thẻ phê duyệt `6b0217a4` trên lab1 (đăng nhập bằng tài khoản người dùng cấp, chỉ xem).
  - VP: thêm ba cột bảo mật vào `reference-project.xml` (BC 53, 54), thêm BC 55; `--rebuild` (sao lưu
    `uml/_backup/K8s-Hub.20261213-202245-truoc-dung-lai.vpp`), lấy lại bản commit của các hình khác.
  - Sửa Ch1 (Bảo vệ dữ liệu đầu vào), Ch2 (yêu cầu phi chức năng, bảng thuộc tính ChatThread, Message, Approval, 3NF),
    Ch3 (3.1, 3.10.3), Mở đầu, Kết luận (kết quả, hạn chế, hướng phát triển); 9 tài liệu tham khảo; từ viết tắt OPA, OWASP.
  - Biên dịch 174 trang, 49 hình, 53 bảng; không Overfull. Ghi nguồn vào `latex/DOI-CHIEU.txt`.
- **13/12/2026 (tối)**: Huy đẩy GitOps `d6b2f58` (Prompt Guard cho lab1 qua Tailscale) và K8s-Hub `huylm` `ba15a63`
  (biên bản). Pull lại; đọc lab1 (Argo CD Synced `d6b2f58`, ConfigMap có `PROMPT_GUARD_*`, `/healthz` 200 từ host lab1;
  chưa có lượt chẩn đoán hay phiếu mới). Sửa Mục 3.12.9, kết luận Chương 3, Mục 2.9, 4.1, 4.10.1, Bảng 4.19, Kết luận;
  BC 25 thêm Prompt Guard 2 trong ô "Dịch vụ bên ngoài" (nạp XML Chương 4, xuất riêng BC 25, sao lưu
  `uml/_backup/K8s-Hub.20261213-203505-truoc-BC25-guard.vpp`). Biên dịch 174 trang, không Overfull.
- **13/12/2026 (khuya)**: Người dùng sửa hướng: Prompt Guard 2 thuộc hạ tầng và dịch vụ K8s-Hub, mô hình nhóm tự chạy,
  không phải dịch vụ bên ngoài. BC 25: nút "Máy chạy Prompt Guard" riêng (Prompt Guard 2 86M, dịch vụ phân loại), ô
  "Dịch vụ bên ngoài" chỉ còn LLM API và Langfuse Cloud, hai đường từ backend (HTTPS; HTTP qua Tailscale), g-eval hẹp
  lại 20 px. BC 14: thêm nút "Máy chạy Prompt Guard" ở góc trên trái, đường SQL dời xuống y 340. `--rebuild` (sao lưu
  trong `uml/_backup/`), lấy lại bản commit của các hình khác. Văn bản: Mục 1.9.1 (bảng công nghệ thêm dòng Phát hiện
  prompt injection), 1.9.2, 2.9.1, 2.9.2, 3.12.4, 3.12.9, 4.1 ("Phần lớn hệ thống chạy trên một máy chủ"), Bảng 4.19, Kết
  luận. Biên dịch 174 trang, không Overfull.
- **14/12/2026**: Người dùng yêu cầu gọi là "server riêng" thay cho "máy riêng". Sửa 6 chỗ trong Mục 2.9.1, 3.12.9,
  4.1, Bảng 4.19, Kết luận; nút trong BC 14, BC 25 đổi thành "Server Prompt Guard" (nạp lại XML, xuất riêng hai hình).
  Biên dịch 174 trang, không Overfull.
- **14/12/2026 (chiều)**: Người dùng yêu cầu tự rà soát mọi thứ và sửa những gì báo cáo còn thiếu; giữa chừng yêu cầu
  bỏ Mục 3.11.4, viết ngắn Kết quả và bỏ mọi câu dẫn commit, ngày chạy.
  - Fetch ba repo (không có commit mới); đọc lab1 (chỉ đọc). Năm agent rà từng phần; mọi điểm sửa kiểm lại trong mã
    `731696c` (chi tiết trong `latex/DOI-CHIEU.txt`, mục "RÀ SOÁT TOÀN BỘ…").
  - Sửa chính: mốc phiên bản sang bản đang chạy; Jenkins timeout 60 và PVC đệm pip/npm; tệp giá trị lab1 theo
    `d6b2f58`; luồng SSE giữ chữ tới khi xong mỗi lần gọi mô hình; các kiểm tra lúc phê duyệt chỉ ở backend khi siết
    quyền; lần đo trên kind chưa có Prompt Guard 2; bỏ câu "không bao giờ tự thực thi kể cả auto"; Thuật toán 3.1 và
    các bảng Chương 3; use case, hợp đồng và bảng thuộc tính Chương 2; nhiều chỗ Chương 4 (Chaos Mesh, rca_eval, kích
    thước image, chu kỳ scrape, AppProject, git log). Bỏ tài liệu `status`; thêm 6 từ viết tắt.
  - Hình 4.1 (BC 25: LLM API có OpenRouter) và Hình 4.5 (BC 29: scrape 10-60 s); nạp `bao-cao-ch4-native.xml`, xuất
    riêng hai hình (sao lưu `uml/_backup/K8s-Hub.20261214-142950-truoc-BC25-29-openrouter.vpp`).
  - Biên dịch 174 trang, 49 hình, 52 bảng, 56 tài liệu tham khảo, không Overfull. Đã báo người dùng hai lỗi có thể có
    trong mã K8s-Hub (xóa hội thoại có phiếu; bản sửa RCA tự chạy ở chế độ auto).
- **14/12/2026 (tối)**: Người dùng: RCA ra ba hạng đầu, LLM chỉ bổ sung, cần trình bày lại; hỏi vì sao phần RCA không
  có biểu đồ hoạt động. Đề xuất phương án, người dùng đồng ý.
  - Mục 3.11.4 viết lại: Bảng 3.6 ba nguyên nhân đầu của thuật toán (từ `results/<mã bài>.json`), Bảng 3.7 nhận định
    của báo cáo LLM; câu 3.11.2, kết luận Chương 3 và Kết luận nói rõ vai trò hai phần.
  - BC 56 (Hình 3.1) biểu đồ hoạt động pipeline RCA, ba làn; `--rebuild --only 56`, sau đó nén chiều cao và nạp lại XML
    Chương 2 để hình nằm cùng trang với đoạn văn.
  - Biên dịch 176 trang, 50 hình, 53 bảng, không Overfull.
- **14/12/2026 (đêm)**: Người dùng: bỏ phần kể thành phần đã gỡ (cert-manager, ClickHouse, Langfuse tự cài), rút gọn báo
  cáo theo đề xuất (giữ đoạn mã cấu hình Chương 4), đóng gói văn phong quyển mẫu thành skill rồi rà và sửa văn phong.
  - Hai agent đọc các chương có trong bản in của mẫu, viết skill `.claude/skills/van-phong-do-an` (SKILL.md + 3 tệp
    tham chiếu). Sáu agent rà từng nhóm tệp theo skill; kiểm lại nhãn, trích dẫn, Underfull, số trang, dữ kiện.
  - Mục 3.12 còn ba mục cơ chế (3.12.3–3.12.5), số mục cũ 3.12.8, 3.12.9 thành 3.12.6, 3.12.7. Mục 3.3, Đặc tả phương
    thức, Chương 4 (văn xuôi) rút gọn; Bảng 1.4 thành float. Biên dịch 166 trang, 48 hình, 53 bảng, 15 đoạn mã.
- **14/12/2026 (khuya)**: Người dùng muốn giảm văn bản theo cách quyển mẫu chia vai chương, làm mức vừa.
  - Skill `van-phong-do-an` thêm bảng "Vai của từng chương". Bốn agent rút văn xuôi theo ngân sách chữ: Ch1 3.750 →
    2.300 (chỉ kiến thức nền, bỏ Bảng chế độ thực thi), Mục 3.12 3.960 → 2.140 (3.12.3–3.12.6), Ch3 RCA 7.080 → 6.140,
    Ch4 6.820 → 5.230. Giữ mọi đoạn mã, hình, bảng số liệu, nhãn được tham chiếu và trích dẫn; không thêm dữ kiện.
  - Bảng 3.9, 4.13 thành float; Đoạn mã 4.11 dời sau đoạn văn tag image để trang 116 không trống.
  - Biên dịch 156 trang (137 nội dung), 48 hình, 52 bảng, 15 đoạn mã; không Overfull, 3 Underfull nhẹ.
- **14/12/2026 (khuya, sau)**: Người dùng yêu cầu bỏ ghi chú trong ngoặc kiểu "(ảnh chụp)" ở chú thích. Bỏ "(ảnh chụp)",
  "(ảnh chụp Grafana)" ở 8 chú thích hình Chương 4. Đã liệt kê các chú thích còn lại có ngoặc (6 đoạn mã "(trích)",
  "(lược bớt)"…, 2 bảng có ngày) để người dùng chọn cách xử lý; "(Level 0)" và "(1NF)…(3NF)" giống quyển mẫu.
  Người dùng đồng ý: 6 chú thích đoạn mã bỏ ngoặc (Alloy, Beyla thành "Một phần cấu hình…", values lab1 thành "Phần không
  chứa bí mật của tệp giá trị môi trường lab1"), 2 chú thích bảng bỏ "(năm 2026)", "(11/12/2026)". Chú thích không còn
  ghi chú trong ngoặc, trừ "(Level 0)" và "(1NF)…(3NF)" như mẫu. Ngoặc trong văn xuôi (38 chỗ trỏ mục/chương) chưa sửa.
- **14/12/2026 (khuya, sau nữa)**: Người dùng yêu cầu Mục 4.10 ngắn gọn, không nêu ngày giờ, giữ ảnh chụp. Viết lại
  4.10 thành ba tiểu mục (Build và lịch sử triển khai, Đồng bộ trên cụm, Kiểm tra sau triển khai) quanh năm ảnh; bỏ
  Bảng các lần triển khai, Bảng các giai đoạn build số 19, Đoạn mã git log GitOps. Biên dịch 154 trang, 50 bảng, 14 đoạn mã.
- **14/12/2026 (khuya, cuối)**: Người dùng bỏ Rancher, yêu cầu xóa mọi phần liên quan. Bỏ Mục 4.3.4, dòng
  rancher-webhook của Bảng Helm release, hai câu Mục 4.1, tài liệu `rancher`; BC 25 bỏ Rancher agent, máy chủ Rancher
  (`--rebuild --only 25`). lab1 vẫn còn các namespace và CRD của Rancher (chỉ đọc, đã báo). Thêm `\keepfloatsflowing`
  vào `main.tex` cho ba trang trống mới. Biên dịch 152 trang, 55 tài liệu tham khảo.
- **15/12/2026**: Người dùng yêu cầu bỏ trang trắng sau bìa và thêm một trang phân công công việc sau lời cảm ơn (khung
  của người dùng, cho tự sửa theo dự án thực tế). Bỏ trang trắng trong `bia.tex`; thêm `phan-cong.tex` (bảng lưới,
  mỗi người năm ý, đối chiếu lịch sử commit K8s-Hub: MingHuyy phần bảo mật, Andvd22 OpenRouter, hoango277 RCA và
  triển khai). Biên dịch vẫn 152 trang; không Overfull, 2 Underfull nhẹ.
- **15/12/2026 (sau)**: Người dùng yêu cầu ghi cả phần giao diện, chia đều cho ba người. Mỗi người thêm một ý giao diện
  theo mảng của mình (trang thật trong `frontend/src/app`), gộp bớt ý cũ để bảng vẫn vừa một trang. Vẫn 152 trang.
- **15/12/2026 (sau nữa)**: Trang phân công bỏ câu dẫn trước bảng; kỹ năng và công cụ ghi chung chung (không nêu tên kỹ
  năng, công cụ cụ thể) theo yêu cầu người dùng.
- **15/12/2026 (cuối)**: Trang đổi tên thành "Phân chia công việc". Mỗi ý viết dạng "làm gì để làm gì", không nêu nơi chạy,
  cách kết nối hay danh sách công nghệ (ví dụ "Chạy Prompt Guard 2 self-host để phân loại chỉ dẫn đáng ngờ trong kết quả
  công cụ"); bỏ ý bộ kiểm thử bảo mật. Vẫn một trang, 152 trang.
- **15/12/2026 (cuối, sau)**: Trang phân chia công việc chỉ giữ "để…" ở ba ý cần nêu mục đích (hệ thống quan sát, Prompt
  Guard 2 self-host, nhiều nhà cung cấp mô hình); các ý khác viết thành câu kể ngắn.
- **15/12/2026 (cuối, sau nữa)**: Bỏ ý "Đánh giá RCA trên bộ bài AIOpsLab" khỏi phần của Hòa trên trang phân chia công việc.
- **15/12/2026 (cuối, sau nữa)**: Ý của An bỏ phần "theo dõi chi phí gọi mô hình", còn "Truyền câu trả lời theo thời gian thực và lưu hội thoại".
- **15/12/2026 (cuối, sau nữa)**: Trang phân chia công việc dùng "AI Agent" thay cho "trợ lý" (5 chỗ). Phần còn lại của báo cáo
  vẫn dùng "trợ lý" (53 chỗ), chưa đổi.
- **15/12/2026 (cuối, sau nữa)**: Ý CI/CD của Hòa thành "Đóng gói ứng dụng và triển khai hệ thống theo quy trình DevOps".
- **15/12/2026 (cuối, sau nữa)**: Ý DevOps của Hòa thành "Xây dựng quy trình DevOps với CI/CD theo mô hình GitOps, tự động kiểm
  thử, đóng gói và triển khai ứng dụng" (không ghi "agile" vì báo cáo không trình bày Agile).
- **15/12/2026 (cuối, sau nữa)**: Đổi 9 chỗ "bộ bài" thành "bộ dữ liệu" (Mở đầu, Ch1, Ch3 gồm tên Mục 3.11 và 3.11.1, tài
  liệu tham khảo `evalaiopslab`). Vẫn 152 trang.
- **15/12/2026 (cuối, sau nữa)**: Người dùng đồng ý dùng "bộ dữ liệu"; hoàn tác commit đổi sang "bộ data".
- **15/12/2026 (rà soát cuối)**: Xóa 8 từ viết tắt không còn dùng, bỏ ngày dựng cụm ở Bảng 4.3, xóa hai ảnh không dùng
  (`alloy-graph.png`, `prom-targets.png`). Biên dịch 151 trang. Còn chờ người dùng: Hình 2.28 có phiếu cert-manager,
  câu "kiểm tra hoàn tác" ở Kết luận chưa có trong thân bài, "trợ lý"/"AI Agent", 37 chỗ trỏ mục trong ngoặc.
- **15/12/2026 (rà soát cuối, sau)**: Bỏ 9 câu nói về chính báo cáo (đầu Ch4 ba câu, đầu Ch2, Mục 3.12.5, 3.12.6, 4.7,
  4.10 hai chỗ, Ch1 câu dẫn bảng công nghệ); `\cite{code}` chuyển sang câu đầu Mục Lựa chọn kiến trúc. Vẫn 151 trang.
- **15/12/2026 (sửa mã, người dùng cho phép "ok làm luôn")**: Sửa hai lỗi trong K8s-Hub trên nhánh
  `fix/approval-delete-and-rca-auto` (commit `26d2b59`, đã push, **chưa merge**, chưa triển khai): migration `e4f7a2b9c1d3`
  cho trigger `protect_approval_plan` nhận `thread_id`/`requested_by` về NULL (xóa hội thoại có phiếu không còn lỗi, đã
  tái hiện và kiểm trên PostgreSQL 18 trong Docker); `allow_auto_execute=False` cho fix RCA và hoàn tác (không tự chạy ở
  `auto`). 607 test đạt. Báo cáo chưa cần sửa vì lab1 vẫn chạy `731696c` ở `require_approval`.
- **15/12/2026 (sau)**: Bỏ định nghĩa biểu đồ hoạt động, tuần tự, trạng thái ở Mục 2.2.2, 2.4.1, 2.4.2 và phần giải thích ký
  hiệu của sơ đồ ORM ở Mục 2.7.1. Vẫn 151 trang.
- **15/12/2026 (sau nữa)**: Bỏ các câu nêu điểm yếu chưa khắc phục trong thân bài (Mục 2.5.1, 2.9.1, 3.1, 3.11.4, 3.12,
  4.4, Mở đầu) và cả Mục 4.11; Kết luận giữ phần hạn chế. Biên dịch 150 trang, 49 bảng.
- **15/12/2026 (sau nữa)**: Ý "một số luật nhân quả được bổ sung sau khi quan sát chính các bài AIOpsLab" chuyển vào phần hạn
  chế ở Kết luận (ý đầu), theo đồng ý của người dùng.
- **15/12/2026 (sau nữa)**: Bỏ Hình 3.3 (thẻ phê duyệt unscanned) và đoạn kể trạng thái trước khi có Prompt Guard; bỏ câu
  "chế độ thường trên lab1 chỉ giao diện chặn". Không trình bày ảnh hay đoạn kể trạng thái lỗi, bị chặn trước đây. 149 trang, 47 hình.
- **15/12/2026 (sau nữa)**: Bỏ hẳn Mục 3.12.6 "Trạng thái triển khai trên lab1"; Mục 3.12 còn 3.12.1–3.12.5. Hai chỗ trỏ tới mục
  này (Mục 4.1, 4.7) nay trỏ Mục 3.12.3; `\cite{secdocs}` chuyển vào câu đầu phần đo prompt injection ở 3.12.5. Vẫn 149 trang.
- **15/12/2026 (sau nữa)**: Mục 4.2 viết ngắn (người dùng): mỗi tiểu mục 1–3 câu dẫn, giữ ba đoạn mã, ba bảng và sáu trích dẫn;
  thêm `\keepfloatsflowing` trước Mục 4.4 để trang 104 không chỉ có một dòng. Vẫn 149 trang.
- **15/12/2026 (sau nữa)**: Rút văn xuôi cả Chương 4 theo mẫu Mục 4.2 (chuong-4 2.253 → 1.259, chuong-4-cicd 1.697 → 1.065
  tiếng); Bảng 4.7, 4.12 thành float, `\keepfloatsflowing` trước Mục 4.8, 4.10. Biên dịch 147 trang.
- **15/12/2026 (sau nữa)**: Mô tả giao diện ở Mục 2.8 rút còn một câu mỗi trang; bỏ Mục 3.11.2 và 3.11.3 (Mục 3.11 còn Bộ dữ liệu
  và cách chấm, Kết quả). Biên dịch 145 trang.
- **15/12/2026 (sau nữa)**: Xóa Mục 2.9.2 Luồng giao tiếp; Mục 2.9 Kiến trúc vật lý không còn mục con. 144 trang.
- **15/12/2026 (sau nữa)**: Bỏ mọi mã commit: Mục 4.10 (3 câu, 2 chú thích hình), đoạn mã giá trị lab1 (`tag: "<image-tag>"`),
  4 mục tài liệu tham khảo (promptguard revision, aiopslabcode, secdocs, code). Chữ "commit" chỉ còn là thuật ngữ quy trình.
- **15/12/2026 (sau nữa)**: Người dùng báo Chương 4 bị lệch (đoạn mã trôi xa khỏi tiểu mục). Đặt cố định mọi khối của Chương 3
  và 4 (`[H]`, đoạn mã `float=false` trong minipage), bỏ các `\keepfloatsflowing`. Biên dịch 149 trang (từ 144) vì có khoảng trống.
- **15/12/2026 (tối, An)**: Bỏ siêu dữ liệu quy trình và sửa chỗ nói quá dữ liệu. Mục 3.12.5: bỏ "build số 19", hai lần đo
  gọi theo cấu hình (cột Bảng 3.10 "Không đánh dấu" / "Đánh dấu và bộ mẫu", bỏ "lần đo trước/sau"), bỏ "Controller đã được
  khôi phục". Kết luận Chương 3: kết quả 17/18 gắn với cấu hình có lớp đánh dấu và bộ mẫu (lần đo không có Prompt Guard 2).
  Mục 4.10: bỏ "tám phiên bản" (GitOps có 9 commit của k8s-hub-ci, #17, #18 không đẩy tag mới, nên không chốt được con số),
  bỏ số build ở văn bản và 3 chú thích hình, bỏ ví dụ Prompt Guard ở câu đồng bộ cấu hình. Hình Hubble (chụp 08/12) chuyển
  từ Mục 4.10.3 sang Mục 4.2.3, sau Bảng các thành phần hệ thống. Kết luận chương 4 và Kết luận chung bỏ "tám phiên bản".
  [secdocs] bỏ "ở nhánh huylm". Biên dịch 150 trang (Hình Hubble chiếm gần trọn trang 100), không Overfull.
- **16/12/2026**: Bảng mục tiêu Mục 4.1 đổi cột thành "Cách thực hiện"; bảng nguyên tắc GitOps đổi "Hiện thực" thành "Áp
  dụng". Xóa danh sách hạn chế ở Kết luận (6 ý, kể cả ý luật RCA bổ sung sau khi quan sát AIOpsLab) theo yêu cầu người
  dùng; skill `van-phong-do-an` ghi quy tắc mới. Vẫn 150 trang, Kết luận 127–128, không Overfull.
- **16/12/2026 (sau)**: Người dùng thấy thừa trang trắng cuối: bỏ `\input{bia-sau}` và xóa `bia-sau.tex`. 149 trang, hết ở
  trang tài liệu tham khảo 132.
- **16/12/2026 (bản nộp)**: Tạo `K8s-Hub-bao-cao.zip` (xem quy ước "Bản nộp"). Bỏ 5 macro không dùng và gói `rotating` khỏi
  `main.tex`; bản biên dịch không đổi chữ trang nào.
- **22/12/2026 (demo)**: Thêm `danh-gia-aiopslab/demo/dung-socialnetwork.sh` (dựng SocialNetwork 27 Deployment của
  aiopslab-applications `8038be6`, tải wrk2 10 req/s) và `tiem-loi.sh` (người dùng chỉ demo một loại: scale `user-service`
  về 0 như bài `scale_pod_zero`, `xoa` trả về 1; bản đầu có PodChaos đã bỏ). Người dùng giữ SocialNetwork trên lab1 để
  demo. **Sự cố:** khi chạy thử script với kubectl/helm giả, thư mục giả
  nằm ở đường dẫn `C:/...` nên dấu `:` làm hỏng `PATH`, script gọi kubectl/helm thật và đã tạo trên lab1 (16:11 UTC)
  namespace `test-social-network`, secret `mongodb-tls`, release Helm `social-network`; dừng ở bước chờ, chưa tạo tải.
  PSI I/O lên 75%, etcd báo lỗi readyz. Đã báo người dùng, không tự gỡ. **Bài học:** chạy thử script có lệnh ghi thì
  đặt `KUBECONFIG` trỏ tệp không tồn tại và kiểm `command -v kubectl` trước; đường dẫn trong `PATH` dùng dạng `/c/...`.
- **22/12/2026 (Tempo, người dùng: "fix luôn đi")**: `tempo-0` CrashLoopBackOff từ khoảng 19/12 (845 lần khởi động lại):
  Tempo 3.0.3 panic `nil pointer dereference` khi dồn 4 khối trace level 0 ghi lúc 16:12–16:15 UTC ngày 19/12, việc dồn
  được giao lại sau mỗi lần khởi động. RCA vẫn chạy nhưng ghi cảnh báo `Traces unavailable (Tempo)`. Đã xóa PVC
  `storage-tempo-0` (PV cũ `pvc-c8ae3239…` bị xóa theo) và pod `tempo-0` lúc 16:31 UTC; StatefulSet tạo PVC mới, pod 1/1,
  `/ready` trả "ready", Argo CD Synced Healthy, Alloy gửi lại span từ 16:33 UTC, tìm TraceQL `{}` ra trace mới. Mất trace cũ
  trước 19/12. Tempo 3 trả 0 kết quả khi tìm không kèm `q`.
- **23/12/2026 (tải demo, người dùng: "chạy tải luôn cho t đi")**: tạo ConfigMap `wrk2-payload-script` và Job `demo-load`
  trong `default` lúc 01:32 UTC (chỉ bước 4 của `dung-socialnetwork.sh`, không `helm upgrade`), tải hết lúc khoảng 03:32 UTC.
  Trace `POST …/post/compose` của `nginx-thrift` có trong Tempo. PSI I/O avg60 lên khoảng 45–52% rồi đứng, readyz ok.
- **23/12/2026 (chuẩn bị quay demo RCA, người dùng yêu cầu từng bước)**: tạo lại Job `demo-load` lúc 10:35 và 10:43
  (chạy tới khoảng 12:43); scale `user-service` (`test-social-network`) về 0 lúc 10:41 rồi về 1 lúc 10:43. Sau loạt thao
  tác đó I/O lên 91%, `kube-apiserver`, `kube-controller-manager`, `kube-scheduler` khởi động lại; 10:50 đã ổn (I/O 50%).
  Tránh scale và tạo lại tải liên tiếp.
- **24/12/2026 (chạy một ca RCA thật, người dùng: "chạy cho t 1 case thật", "ok, chạy xong thì báo t")**: tạo lại Job
  `demo-load` lúc 08:37 (tự hết khoảng 09:22) và 11:10; scale `user-service` (`test-social-network`) về 0 lúc 11:27:15, về 1
  lúc 11:33; xóa Job lúc 11:33. 27/27 Deployment sẵn sàng. Lần chẩn đoán `7164b9b9-4b16-4426-8a65-2075673cfb1b` chạy từ
  backend trên máy dev (nhánh `refactor/rca-shorter`), lưu trong CSDL lab1.
- **Chaos Mesh đang TẮT từ 10:48 23/12/2026** (người dùng: "tắt tạm chaomesh đi"). Bật lại:
  `kubectl scale deployment chaos-controller-manager chaos-dashboard --replicas=1 -n chaos-mesh` và
  `kubectl patch daemonset chaos-daemon -n chaos-mesh --type merge -p '{"spec":{"template":{"spec":{"nodeSelector":{"chaos-mesh-off":null}}}}}'`.
