# 1. Tổng quan và thiết kế nghiên cứu

## 1.1. Vấn đề đặt ra

Một máy có địa chỉ IP không đồng nghĩa mọi dịch vụ trên máy đều có thể truy cập. Một cổng có thể nhận kết nối, từ chối kết nối hoặc không cung cấp đủ phản hồi để kết luận. Công việc khảo sát mạng cần biến các quan sát đó thành thông tin có thể giải thích, thay vì chỉ liệt kê địa chỉ và cổng.

Đề tài chọn Nmap để nghiên cứu cách một công cụ thực hiện chuỗi công việc này. Giá trị của bài không nằm ở số lượng lệnh đã chạy mà ở khả năng nối một kết luận trên màn hình với cơ chế xử lý và bằng chứng thực nghiệm.

## 1.2. Mục tiêu

1. Lập bản đồ các thành phần tham gia vào một lần quét Nmap.
2. Giải thích sự khác nhau giữa xác định trạng thái cổng và nhận diện dịch vụ.
3. Theo dõi TCP Connect scan từ điểm vào chương trình tới cập nhật kết quả trong mã nguồn.
4. Đối chiếu cơ chế trên với SYN scan để thấy vai trò của hệ điều hành và gói tin thô.
5. Xây dựng lab có đầu vào, đầu ra, điều kiện đối chứng và các kiểm tra tự động.
6. Xác định rõ điều đã được kiểm chứng và điều chỉ được nghiên cứu từ tài liệu/mã nguồn.

## 1.3. Câu hỏi nghiên cứu

| Mã | Câu hỏi | Cách trả lời |
|---|---|---|
| RQ1 | Ai nhận tùy chọn, ai thực hiện phép quét? | Đọc main.cc, nmap.cc và scan_engine.cc |
| RQ2 | Vì sao cổng được ghi open hoặc closed? | Đọc nhánh xử lý lỗi socket; bật/tắt HTTP |
| RQ3 | Biết cổng mở có đồng nghĩa biết giao thức? | So sánh cùng cổng trước/sau -sV |
| RQ4 | NSE bổ sung điều gì? | So sánh kết quả có và không có http-title |
| RQ5 | Kết quả có phản ánh toàn bộ mạng hay không? | Phân tích giới hạn loopback, quyền và phạm vi quét |

## 1.4. Phương pháp

**Nghiên cứu tài liệu:** dùng tài liệu Nmap chính thức để giải thích giao diện và ý nghĩa kết quả. Danh mục nguồn đặt tại [tài liệu tham khảo](../TAI-LIEU-THAM-KHAO.md).

**Đọc mã nguồn:** cố định commit để file/hàm có thể tìm lại. Đi từ một lệnh cụ thể qua bộ điều phối, scan engine, lớp kết nối và lớp trình bày. Không suy đoán tên module chỉ từ chức năng trên giao diện.

**Thực nghiệm có đối chứng:** giữ nguyên địa chỉ, cổng và loại quét; chỉ thay đổi trạng thái HTTP hoặc bổ sung tùy chọn nhận diện. Cổng 18081 không lắng nghe được giữ làm đối chứng. Dùng XML để kiểm tra kết quả thay vì chỉ tìm chữ trong ảnh.

**Phân tích giới hạn:** tách nghiên cứu mã nguồn khỏi chứng minh thực thi. Một hàm tồn tại trong nguồn chưa có nghĩa đã được quan sát bằng debugger trong lần chạy. Bộ này chưa thu call trace hay biên dịch bản Nmap được phân tích.

## 1.5. Ranh giới đề tài

Đối tượng chính là Nmap CLI và các thành phần liên quan tới quét TCP, nhận diện dịch vụ, NSE và xuất kết quả. Không phát triển lại Nmap, không khai thác lỗ hổng và không khảo sát hệ thống bên ngoài lab.

Lab tự động chỉ dùng IPv4 loopback và hai cổng TCP. Điều đó giúp dễ chạy lại và kiểm soát biến, nhưng chưa phản ánh router, NAT, firewall hay mất gói trên mạng thật. Các thí nghiệm hai máy được mô tả riêng, không gộp vào kết quả đã đo.

## 1.6. Tiêu chí đánh giá

- Mỗi kết luận kỹ thuật phải có nguồn hoặc dữ liệu đi kèm.
- Mỗi ca có điều kiện ban đầu và kết quả mong đợi trước khi chạy.
- Kết quả trái dự đoán được giữ lại, không chỉnh file log cho khớp lý thuyết.
- Repo chạy lại được bằng hướng dẫn và script kèm theo.
- Người đọc phân biệt được dữ liệu thực, sơ đồ giải thích và dự kiến cho lab mở rộng.

## 1.7. Đóng góp của bộ tham khảo

Sản phẩm gồm bản đồ cấu trúc, phân tích đường đi TCP Connect, đối chiếu nhánh SYN, script lab và các log thực. Phần mới của repo là tài liệu phân tích và cách tổ chức kiểm chứng; công cụ Nmap và các thuật toán của nó thuộc tác giả Nmap. Đây không phải một phiên bản Nmap mới hay một công cụ phát hiện lỗ hổng tự phát triển.
