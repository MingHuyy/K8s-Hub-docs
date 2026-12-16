---
name: van-phong-do-an
description: Văn phong, cách viết và cách trình bày của quyển đồ án mẫu PTIT (trong `Đồ án final KHÔNG CHỈNH SỬA !/`), đóng gói để viết và rà soát báo cáo đồ án K8s-Hub (`latex/*.tex`). Dùng skill này mỗi khi viết mới, viết lại, rút gọn hay rà soát bất kỳ đoạn văn, mục, bảng, chú thích hình nào của báo cáo; khi người dùng nói "văn phong", "câu chữ AI", "viết như mẫu", "rút gọn", "rà lại cách viết"; và trước khi sửa nội dung kỹ thuật trong các tệp chương, kể cả khi người dùng không nhắc tới văn phong.
---

# Văn phong đồ án theo quyển mẫu

Quyển mẫu là đồ án PTIT về gợi ý việc làm (lớp `IPLeiriaThesis`). Báo cáo K8s-Hub phải **đọc như cùng một người viết với
quyển mẫu**: câu tiếng Việt tự nhiên, khách quan, nói ở mức chức năng, ít chi tiết cài đặt trong văn xuôi, không kể quá
trình làm. Skill này tóm các đặc điểm đo được trên quyển mẫu và các quyết định riêng của người dùng cho K8s-Hub.

Quyển mẫu **chỉ đọc**: không sửa, không đổi tên. Được dùng lại tiêu đề mục và các công thức ngắn (khoảng 8 tiếng trở
xuống); không chép cả câu hay đoạn dài của mẫu.

## Khi viết hoặc rà một đoạn, làm theo thứ tự này

1. **Xác định loại nội dung**: chương văn xuôi (Mở đầu, Ch1 tổng quan, Ch3 kỹ thuật, Ch4 hệ thống, Kết luận) hay chương
   phân tích thiết kế (Ch2). Đọc tệp tham chiếu tương ứng:
   - `references/chuong-van-xuoi.md`: cấu trúc, công thức, mức chi tiết, cách trình bày kết quả cho các chương văn xuôi.
   - `references/chuong-phan-tich-thiet-ke.md`: khuôn của use case, biểu đồ, lớp, hợp đồng, cơ sở dữ liệu, giao diện.
   - `references/vi-du-viet-lai.md`: các cặp "trước → sau" để hiệu chỉnh giọng văn.
2. **Giữ dữ kiện, đổi cách nói.** Mọi con số, tên, phiên bản, kết quả phải giữ đúng như bản đang có và như bằng chứng
   (`latex/DOI-CHIEU.txt`, mã nguồn). Không thêm dữ kiện mới khi viết lại. Bớt chi tiết thì được; đổi dữ kiện thì không.
3. **Áp các quy tắc chung** ở mục dưới, rồi chạy danh sách kiểm tra ở cuối tệp này.

## Vai của từng chương (người dùng chọn 14/12/2026): mỗi ý chỉ nói ở một chỗ

Quyển mẫu chia vai rõ cho từng chương. Báo cáo K8s-Hub theo đúng cách chia này. Khi một ý đã có ở chương "nhà" của nó,
chương khác chỉ nhắc một câu và dẫn `\ref`, không kể lại.

| Chương | Nội dung thuộc về chương | Không đặt ở đây |
|---|---|---|
| Mở đầu | bối cảnh, lý do chọn đề tài, mục tiêu, phạm vi, nội dung, cấu trúc, đều ngắn | mô tả hệ thống làm gì |
| Ch1 Tổng quan | bài toán, kiến thức nền (Kubernetes, dữ liệu quan sát, LLM agent và gọi công cụ, phê duyệt thay đổi, RCA, DevOps/GitOps), công nghệ sử dụng | chức năng chi tiết của K8s-Hub (Ch2), cơ chế RCA (Ch3) |
| Ch2 Phân tích thiết kế | hệ thống làm gì, được thiết kế ra sao (yêu cầu, use case, lớp, kiến trúc, dữ liệu, giao diện) | giải thích kỹ thuật, thuật toán |
| Ch3 Kỹ thuật | các kỹ thuật hoạt động thế nào (điều phối trợ lý, RCA, kiểm soát prompt injection) và đánh giá | kể lại kiến trúc, luồng tích hợp đã có ở Ch2 |
| Ch4 Hệ thống | môi trường, triển khai, CI/CD, kết quả chạy thật | giải thích lại thiết kế, câu lặp lại nội dung đoạn mã và bảng |
| Kết luận | kết quả, hướng phát triển, ngắn (không có danh sách hạn chế, người dùng 16/12/2026) | số liệu chi tiết |

## Quy tắc chung (đo trên quyển mẫu)

**Câu và đoạn**
- Câu dài vừa phải, trung bình khoảng 25–28 tiếng. Câu dài do liệt kê, không do mệnh đề lồng nhau. Không chia câu vụn.
- Đoạn ngắn: thường 2–3 câu. Đoạn một câu dùng để dẫn bảng hoặc hình.
- Chủ ngữ chủ đạo là "Hệ thống", tên thành phần, "Biểu đồ", "Lớp X", "Phần này". Bị động với "được" dùng nhiều và tự
  nhiên ("được lưu dưới dạng…", "được cấu hình qua…").
- Người viết tự gọi là "nhóm" (ít dùng). Không dùng "chúng em", "em", "chúng tôi".
- Từ nối hay dùng: "Tuy nhiên", "Điều này…", "đồng thời", "từ đó", "Cụ thể,", "Tương tự,", bộ "Thứ nhất… Thứ hai…
  Cuối cùng", bộ "Đầu tiên… Tiếp theo… Sau đó… Cuối cùng". Ý hệ quả nối bằng động từ "cho phép", "đảm bảo", "giúp",
  hoặc mệnh đề mục đích "nhằm…", ", giúp…".
- "Nhờ đó", "Nhờ vậy" rất hiếm: tối đa một lần trong vài trang. "Bên cạnh đó", "Ngoài ra" dùng ít.

**Dấu câu**
- Không nối các vế bằng chuỗi dấu chấm phẩy hay dấu hai chấm trong văn xuôi. Ngoại lệ có trong mẫu: liệt kê mục tiêu,
  phạm vi, nội dung ở Mở đầu ("Cụ thể: …; …; …").
- Dấu hai chấm chỉ để dẫn liệt kê hoặc công thức ("bao gồm:", "như sau:"). Gạch ngang "--" chỉ cho đồng vị ngữ ngắn.
- Không câu hỏi tu từ, không dấu chấm than, không in đậm để nhấn mạnh giữa câu.

**Giọng văn**
- Khách quan, khiêm tốn, nói thẳng. Hạn chế viết bằng "chưa…", "còn hạn chế". Không tính từ phóng đại ("vượt trội",
  "liền mạch", "toàn diện", "mạnh mẽ", "thông minh"), không cấu trúc ba vế đối xứng cho kêu, không câu rào đón
  ("có lẽ", "phần nào", "trong một số trường hợp nhất định").
- Không từ lạ hoặc hoa mỹ ("gom", "khép lại", "trái tim của hệ thống", "đóng vai trò then chốt").

**Mức chi tiết trong văn xuôi**
- Có: tên module, tên lớp, tên bảng và cột, tên mô hình, giá trị cấu hình quan trọng, số liệu kết quả.
- Không: tên hàm, tên tệp mã, tên biến môi trường cụ thể (viết chung "biến môi trường", "cấu hình"), lệnh shell, mã
  HTTP, endpoint, danh sách từng hằng số. Các chi tiết này nếu cần thì đặt trong bảng, đoạn mã hoặc bảng đặc tả.
- Thuật ngữ: tiếng Việt trước, tiếng Anh trong ngoặc ở lần đầu ("khởi động nguội (cold start)"); viết tắt kèm tên đầy
  đủ lần đầu. Từ mượn quen thuộc để nguyên, không in nghiêng (embedding, framework, pipeline, dashboard). In nghiêng
  cho tên mô hình, tên sách, khái niệm lần đầu. Tên định danh kỹ thuật trong `\texttt{}`.
- Số: dấu phẩy thập phân (0,95), dấu chấm hàng nghìn (1.585); số đếm nhỏ của bước, thành phần viết bằng chữ ("ba tầng").

**Không kể quá trình**
- Không kể thử–sai, lỗi đã gặp, phiên bản trung gian, việc đã gỡ khỏi hệ thống. Chỉ mô tả cái đang có và kết quả.
- Không ghi ngày giờ chạy, mã commit trong văn xuôi (quyết định của người dùng 14/12/2026).
- **Không viết câu nói về chính báo cáo** (người dùng 15/12/2026: "chỉ trình bày những gì làm thôi", câu kiểu này "hơi AI").
  Ví dụ phải bỏ: "Số liệu trong chương được đọc trực tiếp trên cụm…", "Thời gian ghi theo giờ Việt Nam (UTC+7)…",
  "Mật khẩu, token… không được đưa vào báo cáo", "…được đối chiếu với mã nguồn của phiên bản đang chạy", "Lệnh và kết
  quả gốc được lưu trong kho mã nguồn", "Đoạn mã lược bỏ…", "…tới khi hoàn thành báo cáo", "Theo biên bản…",
  "Bản đồ chỉ dựng từ các luồng trong lúc chụp…". Nguồn đặt vào `\cite{}` cuối câu dữ kiện, không thành câu riêng.
- **Không nêu điểm yếu chưa khắc phục trong thân bài** (người dùng 15/12/2026). Không viết "backend chỉ chạy một bản sao…
  cần chuyển sang hàng đợi", "chưa được bật trên lab1", "vẫn bỏ sót…", đoạn "Đánh giá này có bốn giới hạn" hay mục
  "Hạn chế" trong chương. Từ 16/12/2026 Kết luận cũng không có danh sách hạn chế (người dùng xóa); việc chưa làm chỉ
  xuất hiện gián tiếp qua Hướng phát triển. Vẫn không được viết sai: điều chưa chạy trên lab1 thì không
  nói là đang chạy, mà nói nơi đã chạy (ví dụ "đã được kiểm trên cụm thử").
- **Không định nghĩa loại biểu đồ hay giải thích ký hiệu UML** (người dùng 15/12/2026: người đọc đã biết). Không viết
  "Biểu đồ tuần tự (sequence diagram) thể hiện…", "các khối alt, opt, loop biểu diễn…", "chia thành các làn…", "hình
  thoi đặc". Mở mục bằng một câu "Phần này trình bày biểu đồ … cho …" rồi vào từng biểu đồ.
- Chú thích hình, bảng, đoạn mã không có ghi chú trong ngoặc như "(ảnh chụp)", "(trích)", "(lược bớt)", "(năm 2026)".

## Quyết định riêng của người dùng cho K8s-Hub (ưu tiên hơn mẫu khi khác nhau)

- **Chỉ viết điều có bằng chứng**; phân biệt rõ "thiết kế", "đã kiểm cục bộ", "đã chạy trên lab1".
- **Không có mã commit ở bất cứ đâu** (người dùng 15/12/2026): văn xuôi, chú thích, bảng, đoạn mã (tag ghi `<image-tag>`) và
  tài liệu tham khảo đều không ghi mã commit hay revision. Chữ "commit" chỉ dùng như thuật ngữ quy trình GitOps. Không ghi ngày chạy.
- **Chỉ mô tả thành phần đang có trên cụm**, không kể thành phần đã gỡ.
- **Chương 4 giữ các đoạn mã cấu hình** (yêu cầu của người dùng), dù quyển mẫu rất ít đoạn mã. Chương 4 được ghi địa chỉ
  thật (IP LAN, Tailscale, NodePort, URL Jenkins/Rancher); không bao giờ ghi bí mật, token, mật khẩu, địa chỉ hay tên
  server Prompt Guard.
- **RCA**: kết quả chính là ba nguyên nhân đầu do thuật toán xếp hạng; báo cáo LLM là phần bổ sung, trình bày tách riêng.
- **Prompt Guard 2** là thành phần của K8s-Hub chạy trên "server riêng của nhóm" (không viết "máy riêng", không gọi là
  dịch vụ bên ngoài).
- Khi CI/CD chỉ trình bày luồng thành công.
- Trùng chuỗi ngắn với mẫu được phép; điều bắt buộc là văn phong giống mẫu.
- Kết luận chương: 2–3 đoạn ngắn, nêu đã trình bày gì và kết quả chính bằng lời, không nhắc lại bảng số chi tiết.

## LaTeX khi sửa

- Không xóa `\label` đang được `\ref` ở nơi khác; không xóa `\cite` duy nhất của một tài liệu (chuyển nó sang câu còn
  giữ lại). Giữ nguyên bảng dữ liệu, hình, đoạn mã trừ khi nhiệm vụ cho phép bỏ.
- Câu dẫn đoạn mã gọi số hiệu ("Đoạn mã \ref{…} là…"), không kết bằng dấu hai chấm (đoạn mã là float).
- Tệp `.tex` dùng LF. Sửa bằng công cụ Edit hoặc script Python ghi ra tệp; heredoc của Bash làm hỏng dấu `\`.

## Danh sách kiểm tra trước khi xong

- [ ] Không còn chuỗi vế nối bằng `;` hoặc `:` trong văn xuôi (trừ liệt kê ở Mở đầu).
- [ ] Không có "nhờ đó/nhờ vậy" dày đặc, không tính từ phóng đại, không câu rào đón, không câu hỏi tu từ.
- [ ] Không tên hàm, tên tệp mã, tên biến môi trường, mã HTTP trong văn xuôi của Ch1–Ch3 và phần mô tả của Ch2.
- [ ] Không mã commit (kể cả tài liệu tham khảo, chú thích, đoạn mã), không ngày chạy.
- [ ] Không kể thử–sai, thành phần đã gỡ, phiên bản trung gian.
- [ ] Không câu nói về chính báo cáo (nguồn số liệu, múi giờ, phần đã lược, "khi hoàn thành báo cáo"); chú thích không ngoặc.
- [ ] Mỗi hình, bảng được dẫn bằng một câu theo công thức của mẫu; mô tả biểu đồ đúng độ dài của mẫu.
- [ ] Dữ kiện, con số, tên giữ nguyên; mọi `\ref`, `\cite` còn hợp lệ; biên dịch không có Overfull mới.
