# 2. Các thành phần của Nmap

## 2.1. Sơ đồ chức năng

![Sơ đồ kiến trúc do bộ tài liệu biên soạn](../thuc-nghiem/hinh-anh/kien-truc.svg)

Sơ đồ mô tả quan hệ chức năng; không phải mọi khối đều chạy trong mọi lệnh. Ví dụ `-Pn` bỏ bước xác định host sống, còn `-sV` mới yêu cầu nhận diện phiên bản. NSE có các pha trước và sau quá trình quét, nên không thể hiểu toàn bộ NSE chỉ là một bước cuối.

## 2.2. Bản đồ file và trách nhiệm

Các đường dẫn dưới đây trỏ tới commit `d9965ad9db62968ff7ae4c932d29376b8af4e4b4`.

| Thành phần | File tiêu biểu | Đầu vào → đầu ra |
|---|---|---|
| Điểm vào | [main.cc:107](https://github.com/nmap/nmap/blob/d9965ad9db62968ff7ae4c932d29376b8af4e4b4/main.cc#L107) | Tham số tiến trình → lời gọi nmap_main |
| Điều phối | [nmap.cc:1862](https://github.com/nmap/nmap/blob/d9965ad9db62968ff7ae4c932d29376b8af4e4b4/nmap.cc#L1862) | Tùy chọn, mục tiêu → các pha quét được chọn |
| Tùy chọn | [NmapOps.cc](https://github.com/nmap/nmap/blob/d9965ad9db62968ff7ae4c932d29376b8af4e4b4/NmapOps.cc) | Cấu hình → trạng thái dùng chung của lần quét |
| Scan engine | [scan_engine.cc:2735](https://github.com/nmap/nmap/blob/d9965ad9db62968ff7ae4c932d29376b8af4e4b4/scan_engine.cc#L2735) | Nhóm mục tiêu, danh sách cổng, kiểu quét → trạng thái và lịch thăm dò |
| TCP Connect | [scan_engine_connect.cc:455](https://github.com/nmap/nmap/blob/d9965ad9db62968ff7ae4c932d29376b8af4e4b4/scan_engine_connect.cc#L455) | Địa chỉ/cổng → kết quả kết nối qua socket API |
| Gói tin thô | [scan_engine_raw.cc:1602](https://github.com/nmap/nmap/blob/d9965ad9db62968ff7ae4c932d29376b8af4e4b4/scan_engine_raw.cc#L1602) | Gói nhận được → đối chiếu probe và kết luận |
| Nhận diện dịch vụ | [service_scan.cc:2793](https://github.com/nmap/nmap/blob/d9965ad9db62968ff7ae4c932d29376b8af4e4b4/service_scan.cc#L2793) | Cổng phù hợp, probe → thông tin dịch vụ |
| Nhận diện OS | [osscan2.cc](https://github.com/nmap/nmap/blob/d9965ad9db62968ff7ae4c932d29376b8af4e4b4/osscan2.cc) | Quan sát TCP/IP → dữ liệu fingerprint IPv4 |
| NSE | [nse_main.cc:992](https://github.com/nmap/nmap/blob/d9965ad9db62968ff7ae4c932d29376b8af4e4b4/nse_main.cc#L992), [nse_main.lua](https://github.com/nmap/nmap/blob/d9965ad9db62968ff7ae4c932d29376b8af4e4b4/nse_main.lua) | Mục tiêu, rule và script → kết quả bổ sung |
| Xuất kết quả | [output.cc:481](https://github.com/nmap/nmap/blob/d9965ad9db62968ff7ae4c932d29376b8af4e4b4/output.cc#L481) | Trạng thái host/cổng → nội dung trình bày |

Đây là bản đồ chọn lọc theo phạm vi nghiên cứu, không phải danh sách đầy đủ mọi file hay một khẳng định rằng mỗi chức năng chỉ có một file.

## 2.3. Vì sao cần một scan engine riêng?

Trong đoạn `ultra_scan`, chương trình tạo đối tượng quản lý lần quét, kiểm tra danh sách mục tiêu, khởi tạo việc bắt gói cho kiểu quét thô và lặp cho tới khi xử lý xong các host. Trong vòng lặp có công việc phát probe mới, gửi lại probe, chờ phản hồi và xử lý dữ liệu. Như vậy engine phải quản lý cả thời gian và trạng thái đang chờ, không đơn thuần chạy một vòng `for` rồi in kết quả. Xem [scan_engine.cc:2735](https://github.com/nmap/nmap/blob/d9965ad9db62968ff7ae4c932d29376b8af4e4b4/scan_engine.cc#L2735).

Tách điều phối khỏi cách gửi probe cho phép nhiều kiểu quét dùng cùng bộ quản lý tiến độ, trong khi cơ chế I/O khác nhau. TCP Connect giao tiếp qua socket của hệ điều hành; raw scan cần đối chiếu trực tiếp gói trả về. Quan hệ này nhìn thấy tại các lời gọi `sendConnectScanProbe` và `sendIPScanProbe` trong nguồn.

## 2.4. Mã thực thi và cơ sở dữ liệu

Nmap không chỉ là tập hợp thuật toán C/C++. Các file dữ liệu cung cấp kiến thức để diễn giải phản hồi:

| Dữ liệu | Vai trò | Giới hạn cần nhớ |
|---|---|---|
| nmap-services | Ánh xạ tên dịch vụ và thông tin tần suất theo cổng/giao thức | Tên theo cổng không chứng minh ứng dụng thật |
| nmap-service-probes | Nội dung thăm dò, quy tắc khớp phản hồi | Phụ thuộc phản hồi và độ phủ quy tắc |
| nmap-os-db | Cơ sở fingerprint cho nhận diện OS | Kết quả cần điều kiện mạng và dấu vân tay phù hợp |
| scripts/ | Script NSE | Mỗi script có mục tiêu và tác động riêng |
| nselib/ | Thư viện dùng bởi script | Tránh lặp lại logic giao thức trong từng script |

Nguồn: [nhận diện dịch vụ](https://nmap.org/book/man-version-detection.html), [nhận diện OS](https://nmap.org/book/man-os-detection.html), [NSE](https://nmap.org/book/nse.html).

## 2.5. Các lớp hỗ trợ

Mã nguồn cho thấy service scan khởi tạo `nsock_pool` để quản lý các phép I/O đồng thời và gọi `launchSomeServiceProbes`. Trong nhánh raw scan, engine sử dụng lớp bắt gói. NSE kết nối C++ và Lua: `script_scan` gọi vào môi trường Lua và xử lý lỗi khi thực thi. Đây là các phụ thuộc phục vụ những pha khác nhau, không nên trình bày như mọi kết nối của Nmap đều chạy qua một lớp duy nhất. Xem [service_scan.cc:2793](https://github.com/nmap/nmap/blob/d9965ad9db62968ff7ae4c932d29376b8af4e4b4/service_scan.cc#L2793) và [nse_main.cc:992](https://github.com/nmap/nmap/blob/d9965ad9db62968ff7ae4c932d29376b8af4e4b4/nse_main.cc#L992).

## 2.6. Nmap, giao diện và công cụ đi kèm

Trong bài này, “Nmap” chỉ chương trình dòng lệnh dùng cho các phép quét. Có thể mở rộng phần giới thiệu về giao diện hoặc các công cụ khác của dự án, nhưng không dùng ảnh giao diện thay cho phân tích engine. Lab được thiết kế quanh CLI để giữ chính xác lệnh đã chạy và dễ lưu XML.

## 2.7. Ví dụ một đường đi

Với `nmap -n -Pn -sT -sV -p 18080 127.0.0.1`:

1. Chương trình nhận lựa chọn TCP Connect, bỏ host discovery và bật service detection.
2. Bộ điều phối gọi engine với kiểu CONNECT_SCAN.
3. Kết quả socket được chuyển thành trạng thái cổng.
4. Service scan tiếp tục gửi thăm dò đến cổng phù hợp.
5. Bộ xuất kết quả trình bày trạng thái cùng thông tin dịch vụ.

Nếu bỏ `-sV`, bước 4 không được yêu cầu. Chính khác biệt này được kiểm tra trong ca 02 và 03 của lab.
