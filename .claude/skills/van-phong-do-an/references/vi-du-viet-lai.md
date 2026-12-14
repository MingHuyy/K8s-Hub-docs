# Ví dụ viết lại theo văn phong quyển mẫu

Các câu "trước" là kiểu câu hay gặp khi viết vội hoặc viết theo giọng "AI". Các câu "sau" theo văn phong quyển mẫu. Số
liệu chỉ để minh họa.

## Văn xuôi

1. Trước: "Hệ thống không chỉ là công cụ giám sát mà là nền tảng toàn diện, giúp đội vận hành chủ động, linh hoạt và
   hiệu quả hơn."
   Sau: "Hệ thống thu thập log và metrics của các dịch vụ, từ đó giúp đội vận hành phát hiện sự cố sớm hơn."
2. Trước: "Cache được hiện thực tại `cache/redis_client.py` với `CACHE_TTL=300`; nhờ đó độ trễ giảm mạnh: p95 cải
   thiện rõ rệt."
   Sau: "Hệ thống sử dụng bộ nhớ đệm để lưu kết quả của các truy vấn thường dùng. Thời gian lưu được cấu hình qua biến
   môi trường, với giá trị mặc định 5 phút."
3. Trước: "Vậy làm sao để dữ liệu luôn nhất quán? Câu trả lời nằm ở khóa lạc quan."
   Sau: "Để đảm bảo dữ liệu nhất quán khi nhiều người cùng cập nhật, hệ thống sử dụng cơ chế khóa lạc quan (optimistic
   locking)."
4. Trước: "Sau nhiều lần thử thất bại (ngày 03/11, commit a1b2c3d), nhóm cuối cùng đã tìm ra cấu hình tối ưu."
   Sau: "Bộ lập lịch chạy với chu kỳ 10 phút. Chu kỳ này đủ ngắn để kết quả được cập nhật kịp thời mà không làm tăng
   tải cơ sở dữ liệu."
5. Trước: "Ưu điểm: – Nhanh – Dễ mở rộng – An toàn."
   Sau: "Việc tách dịch vụ xác thực mang lại hai lợi ích. Thứ nhất, các dịch vụ khác không cần tự kiểm tra mật khẩu.
   Thứ hai, có thể thay đổi cách đăng nhập mà không sửa các dịch vụ còn lại."
6. Trước: "Kết quả thật ấn tượng, vượt xa mọi kỳ vọng và khẳng định tính đột phá của phương pháp."
   Sau: "Bảng 3.2 trình bày kết quả trên tập kiểm thử. Độ chính xác đạt 0,82, cao hơn phương pháp cơ sở nhưng mức cải
   thiện không lớn."
7. Trước: "Module Notifier — trái tim của hệ thống — gom, lọc và phân phối sự kiện một cách thông minh, liền mạch."
   Sau: "Module Notifier chịu trách nhiệm gửi thông báo cho người dùng khi trạng thái đơn hàng thay đổi."
8. Trước: "Trong phần này, chúng em sẽ cùng khám phá kiến trúc đầy thú vị của hệ thống."
   Sau: "Hệ thống được thiết kế theo kiến trúc ba tầng. Hình 2.5 minh họa các tầng và mối quan hệ giữa chúng."
9. Trước: "Có lẽ phương pháp này phần nào giúp cải thiện hiệu năng trong một số trường hợp nhất định."
   Sau: "Khi thêm bộ nhớ đệm, thời gian phản hồi trung bình giảm từ 420 ms xuống 180 ms. Điều này cho thấy phần lớn truy
   vấn lặp lại được phục vụ từ bộ nhớ."
10. Trước: "Pipeline gồm: build; test; push image; deploy — tự động hoàn toàn, nhờ vậy giảm sai sót, nhờ vậy tiết kiệm
    thời gian."
    Sau: "Quy trình triển khai gồm bốn bước chính. Đầu tiên, hệ thống build mã nguồn. Tiếp theo, bộ kiểm thử được chạy.
    Sau đó, image được đẩy lên registry. Cuối cùng, ứng dụng trên máy chủ được cập nhật."
11. Trước: "Thành phần đã được cài thêm ngày 10/12, trước đó từng dùng bản tự cài nhưng đã gỡ do quá tải."
    Sau: "Hệ thống dùng dịch vụ Langfuse Cloud, nên cụm không phải chạy các thành phần lưu trữ của Langfuse."

## Phân tích thiết kế

1. Yêu cầu. Trước: "Hệ thống phải cung cấp khả năng tìm kiếm sản phẩm thông minh, nhanh chóng và hiệu quả."
   Sau: "\textbullet\space Tìm kiếm sản phẩm theo từ khóa, danh mục hoặc khoảng giá"
2. Dẫn use case. Trước: "Đặt hàng là trái tim của hệ thống, mang lại trải nghiệm liền mạch."
   Sau: "Use case này mô tả quy trình cho phép khách hàng đặt mua sản phẩm. Thông qua chức năng này, khách hàng có thể
   chọn địa chỉ giao hàng và phương thức thanh toán."
3. Ngoại lệ. Trước: "Nếu DB lỗi, OrderService ném DatabaseException, API trả 500 và transaction bị rollback."
   Sau: "6a. \textbf{Nguồn ngoại lệ:} mất kết nối khi tạo đơn hàng → Hệ thống thông báo không tạo được đơn và cho phép
   thử lại."
4. Hoạt động. Trước: "(1) Người dùng nhấn Thanh toán; (2) frontend gọi POST /api/orders; (3) token hết hạn thì trả 401…"
   Sau: "Biểu đồ mô tả luồng xử lý khi khách hàng đặt hàng, bao gồm các bước kiểm tra giỏ hàng, nhập thông tin giao
   hàng, chọn phương thức thanh toán và nhận thông báo đặt hàng thành công hoặc không thành công."
5. Tuần tự. Trước: "LoginPage gửi submit() tới AuthController, AuthController gọi UserRepository.findByEmail()…"
   Sau: "Biểu đồ mô tả luồng tương tác khi người dùng đăng nhập, bao gồm các bước gửi yêu cầu từ giao diện, xử lý tại
   backend, đối chiếu tài khoản trong cơ sở dữ liệu và nhận kết quả đăng nhập."
6. Trạng thái. Trước: "Khi webhook thanh toán bắn về, cờ isPaid bật và trạng thái nhảy sang PAID…"
   Sau: "Biểu đồ mô tả vòng đời của đơn hàng từ khi được tạo đến khi kết thúc, bao gồm các trạng thái: Pending (chờ xác
   nhận), Shipping (đang giao), Completed (hoàn thành) và Cancelled (đã hủy)."
7. Lớp. Trước: "Lớp Order cực kỳ then chốt; OrderItem gắn bó đến mức không thể sống thiếu Order."
   Sau: "Lớp Order đại diện cho đơn đặt hàng của khách hàng trong hệ thống." và trong mục quan hệ: "Order -- OrderItem:
   một Order gồm nhiều OrderItem (1..*). Khi Order bị xóa, các OrderItem cũng bị xóa theo."
8. Màn hình. Trước: "Màn hình giỏ hàng dùng màu #1E88E5, font Inter 14px, component CartItemCard, gọi GET /cart…"
   Sau: "Giao diện giỏ hàng cho phép khách hàng xem sản phẩm đã chọn, thay đổi số lượng, xóa sản phẩm và tiến hành đặt
   hàng. Mỗi sản phẩm hiển thị trên một dòng kèm ảnh, đơn giá và thành tiền."
