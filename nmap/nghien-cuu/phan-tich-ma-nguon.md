# 4. Phân tích mã nguồn Nmap

## 4.1. Mốc nghiên cứu và phương pháp

- Repository: mirror chính thức [nmap/nmap](https://github.com/nmap/nmap).
- Commit: `d9965ad9db62968ff7ae4c932d29376b8af4e4b4`.
- Ngày commit: 30/11/2026 UTC; ngày đọc nguồn: 03/12/2026.
- Danh sách file đã tải và SHA-256: [nguon-ma.json](../nguon-ma.json).
- Binary chạy lab: Nmap 7.98; **không được biên dịch từ commit trên trong công việc này**.

Phần này là phân tích tĩnh: đọc các điểm vào, lời gọi và nhánh điều kiện liên quan. Các liên kết dòng trỏ tới commit cố định để không bị trôi khi nhánh master thay đổi. Không khẳng định đã đặt breakpoint hoặc đo phủ các nhánh.

## 4.2. Từ main tới bộ điều phối

Ở [main.cc:107](https://github.com/nmap/nmap/blob/d9965ad9db62968ff7ae4c932d29376b8af4e4b4/main.cc#L107), chương trình xử lý lớp khởi động và chuyển sang `nmap_main`. Điểm vào nghiệp vụ ở [nmap.cc:1862](https://github.com/nmap/nmap/blob/d9965ad9db62968ff7ae4c932d29376b8af4e4b4/nmap.cc#L1862). Phần điều phối các phép quét được thấy rõ từ [nmap.cc:2233](https://github.com/nmap/nmap/blob/d9965ad9db62968ff7ae4c932d29376b8af4e4b4/nmap.cc#L2233): các lựa chọn scan type được kiểm tra và chuyển vào `ultra_scan`.

Nhánh `o.connectscan` gọi `ultra_scan` với `CONNECT_SCAN` tại [nmap.cc:2259](https://github.com/nmap/nmap/blob/d9965ad9db62968ff7ae4c932d29376b8af4e4b4/nmap.cc#L2259). Đây là liên kết giữa lựa chọn `-sT` và engine. Ngay sau nhóm phép quét cổng, nếu bật service scan thì chương trình gọi `service_scan`; các khối OS scan và script scan được điều kiện hóa riêng.

**Ý nghĩa thiết kế:** người dùng yêu cầu tính năng ở một nơi; cơ chế triển khai nằm ở module chuyên trách. Vì vậy phân tích chỉ `main.cc` sẽ không giải thích được cách kết luận cổng mở.

## 4.3. Vòng đời của ultra_scan

Đọc [scan_engine.cc:2735](https://github.com/nmap/nmap/blob/d9965ad9db62968ff7ae4c932d29376b8af4e4b4/scan_engine.cc#L2735) cho thấy các bước:

1. Gán kiểu quét hiện tại và xử lý danh sách mục tiêu rỗng.
2. Tạo `UltraScanInfo` với mục tiêu, cổng và kiểu quét.
3. Kiểm tra số probe; chuẩn bị bộ thu gói nếu là raw scan.
4. Lặp khi còn host chưa hoàn tất: xử lý probe theo dõi, gửi lại, gửi probe mới, chờ phản hồi và xử lý dữ liệu.
5. Hoàn tất thống kê và trạng thái thời gian.

Đây là mô tả cấu trúc được đọc trực tiếp, không phải mã giả được sao chép từ Nmap. Những hàm như `doAnyOutstandingRetransmits`, `doAnyRetryStackRetransmits`, `doAnyNewProbes`, `waitForResponses` và `processData` cho thấy cần phối hợp gửi, nhận và lịch thử lại.

**Suy luận từ cấu trúc:** tách bước phát probe khỏi chờ phản hồi giúp duy trì nhiều thăm dò đang diễn ra. Không thể từ đó suy ra số luồng hệ điều hành hay độ tăng tốc cụ thể; cần đo riêng nếu muốn kết luận hiệu năng.

## 4.4. Tạo một Connect probe

Tại [scan_engine_connect.cc:455](https://github.com/nmap/nmap/blob/d9965ad9db62968ff7ae4c932d29376b8af4e4b4/scan_engine_connect.cc#L455), `sendConnectScanProbe`:

- Tạo đối tượng probe và gắn số lần thử.
- Ghi loại probe là Connect, lấy socket và chuyển sang chế độ không chặn.
- Thiết lập địa chỉ đích, cổng, các thuộc tính liên quan.
- Gọi `connect`, lưu thời gian gửi và đưa probe vào danh sách đang chờ.
- Nếu kết nối đang tiến hành, đăng ký theo dõi socket; nếu có kết quả ngay, chuyển thẳng sang `handleConnectResult`.

Điểm quan trọng là **connect không luôn hoàn tất ngay và cũng không luôn phải chờ**. Trên localhost kết quả có thể đến rất nhanh. Nguồn xử lý cả hai nhánh thay vì coi mọi lời gọi trả về lỗi tạm thời đều là cổng đóng.

Mã giả do tài liệu biên soạn để giải thích, không dùng thay bản triển khai:

```text
tạo socket không chặn
bắt đầu kết nối đến IP:cổng
nếu đang chờ:
    đăng ký theo dõi sự kiện
ngược lại:
    chuyển kết quả sang bộ phân loại
```

## 4.5. Nhận kết quả bất đồng bộ

`do_one_select_round` bắt đầu ở [scan_engine_connect.cc:526](https://github.com/nmap/nmap/blob/d9965ad9db62968ff7ae4c932d29376b8af4e4b4/scan_engine_connect.cc#L526). Hàm theo dõi các socket và khi có sự kiện, đọc `SO_ERROR` tại [scan_engine_connect.cc:605](https://github.com/nmap/nmap/blob/d9965ad9db62968ff7ae4c932d29376b8af4e4b4/scan_engine_connect.cc#L605).

Một chi tiết đáng chú ý ở commit này: `SO_ERROR == 0` chưa được coi là đủ trong mọi tình huống. Code còn kiểm tra kết nối bằng `getpeername`, và có đường dự phòng thử đọc khi cần. Đây là xử lý tính khác biệt của API/nền tảng, giúp tránh kết luận thành công chỉ từ một tín hiệu chưa đầy đủ.

Sau đó kết quả được chuyển vào `handleConnectResult`. Không nên rút gọn thuật toán thật thành “socket có thể ghi tức là cổng mở”; sự kiện sẵn sàng có thể báo cả lỗi kết nối.

## 4.6. Chuyển kết quả socket thành trạng thái cổng

Đọc [scan_engine_connect.cc:218](https://github.com/nmap/nmap/blob/d9965ad9db62968ff7ae4c932d29376b8af4e4b4/scan_engine_connect.cc#L218) và các nhánh trong cùng hàm:

| Điều kiện tại handler | Trạng thái được gán trong nhánh | Diễn giải |
|---|---|---|
| Kết quả thành công | PORT_OPEN | Đã chấp nhận kết nối |
| ECONNREFUSED | PORT_CLOSED | Kết nối bị từ chối |
| EACCES | PORT_FILTERED | Có dấu hiệu bị cấm/lọc |
| EHOSTUNREACH, ENETUNREACH | PORT_FILTERED | Không tiếp cận được theo phản hồi socket |
| ETIMEDOUT, EHOSTDOWN | PORT_FILTERED, lý do không phản hồi | Đi qua xử lý timeout, không kết luận đơn giản ngay từ một lần chờ |

Bảng trên chỉ tóm tắt các nhánh tiêu biểu; không thay thế toàn bộ xử lý lỗi. Nguồn còn xử lý các lỗi đặc thù và phân biệt probe phục vụ discovery với probe phục vụ port scan.

Khi có dữ liệu phù hợp, hàm chuyển sang `ultrascan_port_probe_update`; xem [scan_engine_connect.cc:334](https://github.com/nmap/nmap/blob/d9965ad9db62968ff7ae4c932d29376b8af4e4b4/scan_engine_connect.cc#L334). Ngoài trạng thái, code còn quản lý reason, timing và vòng đời probe. Vì vậy việc cập nhật bảng kết quả là một phần của bộ máy theo dõi phép quét, không chỉ một câu lệnh in chữ.

**Liên hệ lab:** ca 01 và 05 có `closed/conn-refused`; ca 02 có cổng 18080 mở. Đây là bằng chứng hành vi phù hợp với mô hình trên, chưa phải bằng chứng profiler xác nhận từng nhánh C++ được chạy trong binary 7.98.

## 4.7. Đối chiếu đường raw/SYN

`sendIPScanProbe` ở [scan_engine_raw.cc:1168](https://github.com/nmap/nmap/blob/d9965ad9db62968ff7ae4c932d29376b8af4e4b4/scan_engine_raw.cc#L1168) thuộc đường gửi probe IP. Phần nhận tại `get_pcap_result`, [scan_engine_raw.cc:1602](https://github.com/nmap/nmap/blob/d9965ad9db62968ff7ae4c932d29376b8af4e4b4/scan_engine_raw.cc#L1602), thực hiện đối chiếu phản hồi với probe đang chờ.

Ở [scan_engine_raw.cc:1705](https://github.com/nmap/nmap/blob/d9965ad9db62968ff7ae4c932d29376b8af4e4b4/scan_engine_raw.cc#L1705), chương trình kiểm tra khớp protocol/cổng và probe trước khi diễn giải cờ TCP. Nhánh SYN/ACK của SYN scan cập nhật trạng thái mở; nhánh RST có cách phân loại phụ thuộc kiểu quét. Ví dụ ACK scan dùng trạng thái `unfiltered`, nên không được áp dụng một quy tắc RST giống hệt nhau cho mọi scan type. Nguồn còn có trường hợp SYN của TCP split handshake.

**Điểm khác biệt cốt lõi:** Connect scan nhận kết quả từ API socket, còn đường raw phải xác định gói nhận được thuộc probe nào và diễn giải nó. Bài chưa chạy raw scan nên phần này chỉ là kết quả đọc nguồn.

## 4.8. Service scan và NSE

Tại [service_scan.cc:2793](https://github.com/nmap/nmap/blob/d9965ad9db62968ff7ae4c932d29376b8af4e4b4/service_scan.cc#L2793), `service_scan` khởi tạo cơ sở probe, tạo nhóm dịch vụ, áp dụng phần cổng loại trừ và chuẩn bị `nsock_pool`. Sau đó các probe dịch vụ được khởi chạy. Đây là pha thăm dò ứng dụng bổ sung trên nền kết quả cổng, không phải đổi tên hiển thị dựa vào số cổng.

`script_scan` tại [nse_main.cc:992](https://github.com/nmap/nmap/blob/d9965ad9db62968ff7ae4c932d29376b8af4e4b4/nse_main.cc#L992) thiết lập trạng thái pha, chuẩn bị Lua stack, gọi phần xử lý Lua và báo lỗi nếu thực thi thất bại. Cách tổ chức này giải thích vì sao có engine C++ nhưng logic script được viết bằng Lua.

Trong lab, `http-title` trả tiêu đề `Nmap Local Lab` do HTTP server thử nghiệm cung cấp. Chỉ kiểm tra script cụ thể này; không kết luận mọi script NSE đều an toàn hay đều hoạt động trong môi trường hiện tại.

## 4.9. Trình bày và lưu kết quả

`printportoutput` tại [output.cc:481](https://github.com/nmap/nmap/blob/d9965ad9db62968ff7ae4c932d29376b8af4e4b4/output.cc#L481) là một điểm vào trình bày cổng trong nguồn. Kết quả đọc trên console là lớp biểu diễn của dữ liệu đã thu, không phải nơi tự thực hiện phép quét. Lab lưu thêm XML và kiểm tra trường `state`, `service` cùng `script` để giữ được thông tin có cấu trúc.

## 4.10. Cách tự kiểm tra lại phần phân tích

Có thể mở trực tiếp các link cố định ở trên. Nếu muốn đọc offline, lấy repo nguồn chính thức rồi checkout commit đã ghi:

```bash
git clone https://github.com/nmap/nmap.git nmap-upstream
cd nmap-upstream
git checkout d9965ad9db62968ff7ae4c932d29376b8af4e4b4
```

Đây là lệnh tùy chọn để lấy mã nguồn, chưa phải hướng dẫn biên dịch. Không đưa thư mục clone lớn này vào repo bài nộp nếu chỉ cần dẫn nguồn. Tra các tên hàm bằng chức năng tìm kiếm của editor và kiểm tra cả caller/callee trước khi viết lại nhận xét.

## 4.11. Kết luận chương

Các file nguồn xác nhận sự phân chia giữa bộ điều phối, engine quản lý probe, cơ chế I/O, phân tích dịch vụ và trình bày. Đọc sâu một đường TCP Connect cho phép giải thích kết quả thực nghiệm bằng cơ chế cụ thể. Giới hạn còn lại là chưa đồng nhất binary với commit nguồn, chưa quan sát call trace và chưa kiểm chứng các nhánh lỗi mạng phức tạp.
