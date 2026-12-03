# 3. Nguyên lý quét và diễn giải kết quả

## 3.1. Trạng thái là kết luận từ vị trí quan sát

Nmap mô tả những gì máy quét quan sát được; thay đổi đường truyền hoặc bộ lọc có thể làm kết quả khác đi. `open` nghĩa là có dịch vụ nhận giao tiếp; `closed` nghĩa là đích phản hồi nhưng cổng không phục vụ; `filtered` nghĩa là chưa xác định được trạng thái mở vì lọc gói. `unfiltered` xác nhận khả năng tiếp cận nhưng chưa phân biệt mở/đóng. Hai trạng thái `open|filtered` và `closed|filtered` biểu thị sự chưa phân định giữa hai khả năng. Không đọc ký hiệu `|` thành “đồng thời chắc chắn cả hai”. [Nguồn](https://nmap.org/book/man-port-scanning-basics.html).

## 3.2. Phát hiện host khác quét cổng

Host discovery tìm bằng chứng máy đang hoạt động; quét cổng khảo sát từng cổng của mục tiêu. `-sn` yêu cầu discovery mà không quét cổng; `-Pn` bỏ discovery và tiếp tục coi mục tiêu là đối tượng cần quét. Discovery có thể sử dụng nhiều loại probe, không chỉ ICMP ping. Trong mạng Ethernet cục bộ, ARP/Neighbor Discovery cũng có vai trò. [Nguồn](https://nmap.org/book/man-host-discovery.html).

Lab dùng `-Pn` để tập trung vào cổng. Vì vậy dòng “Host is up” với lý do `user-set` trong log **không phải kết quả một thí nghiệm phát hiện host**.

## 3.3. TCP Connect scan (-sT)

Nmap yêu cầu hệ điều hành thử kết nối bằng socket API. Kết nối thành công cho phép kết luận cổng mở; kết nối bị từ chối thường tương ứng cổng đóng. Kỹ thuật này không đòi hỏi Nmap tự xây dựng toàn bộ gói TCP và có thể dùng khi không có quyền raw socket. Một kết nối thành công hoàn thành quá trình thiết lập TCP; dịch vụ có thể ghi log việc kết nối rồi đóng. [Nguồn](https://nmap.org/book/scan-methods-connect-scan.html).

```mermaid
sequenceDiagram
    participant N as Nmap
    participant K as TCP stack máy quét
    participant T as Máy đích
    N->>K: connect(địa chỉ, cổng)
    K->>T: SYN
    T-->>K: SYN/ACK nếu chấp nhận
    K->>T: ACK
    K-->>N: Kết nối thành công
    N->>N: Cập nhật trạng thái cổng
```

Sơ đồ là trường hợp thành công thông thường, không phải ảnh bắt gói của lần chạy. Chi tiết không chặn, chờ sự kiện và kiểm tra lỗi được phân tích trong [chương mã nguồn](phan-tich-ma-nguon.md).

## 3.4. TCP SYN scan (-sS)

SYN scan gửi probe SYN và phân loại phản hồi. SYN/ACK thường chỉ cổng mở, RST chỉ cổng đóng; không phản hồi sau các lần thử hoặc một số lỗi ICMP dẫn đến kết luận bị lọc. Không hoàn thành kết nối như Connect scan trong trường hợp thông thường. Kỹ thuật này cần khả năng gửi/nhận gói thô; tên gọi “stealth” không có nghĩa không bị phát hiện. [Nguồn](https://nmap.org/book/synscan.html).

| Điểm so sánh | TCP Connect | TCP SYN |
|---|---|---|
| Cơ chế chính | Socket connect của OS | Probe và phản hồi gói thô |
| Nhánh nguồn đọc trong bài | scan_engine_connect.cc | scan_engine_raw.cc |
| Bằng chứng trong bộ ZIP | Có log thực nghiệm | Phân tích nguồn và lý thuyết |
| Quan sát gói tin | Chưa thu pcap | Chưa thu pcap |

Không suy ra lệnh dùng `-sS` chỉ vì cột REASON có `syn-ack`. Trong lab, lệnh ghi rõ `-sT`; nhãn lý do không thay thế bằng chứng về kiểu quét.

## 3.5. UDP scan (-sU)

UDP không có quá trình thiết lập kết nối như TCP. Một phản hồi UDP là bằng chứng cổng mở; ICMP port unreachable (IPv4 type 3/code 3) thường cho biết cổng đóng. Không có phản hồi có thể do dịch vụ không trả lời probe hoặc gói bị lọc, nên kết quả có thể là `open|filtered`. Payload phù hợp giao thức giúp thu thêm bằng chứng. [Nguồn](https://nmap.org/book/scan-methods-udp-scan.html).

Bộ lab hiện tại không dùng UDP. Không lấy kết luận “hai cổng TCP đóng” để suy ra UDP cùng số cổng cũng đóng.

## 3.6. Nhận diện dịch vụ (-sV)

Sau khi biết cổng phù hợp, Nmap có thể trao đổi probe với ứng dụng rồi đối chiếu phản hồi. Số cổng chỉ là gợi ý; dịch vụ có thể chạy ở cổng khác thường. `nmap-service-probes` chứa probe và quy tắc nhận diện. [Nguồn](https://nmap.org/book/man-version-detection.html).

Quá trình có thể bắt đầu bằng chờ banner, rồi chọn probe tiếp theo. Việc không thấy banner không có nghĩa không có dịch vụ: nhiều ứng dụng chỉ trả lời sau khi nhận yêu cầu. [Nguồn](https://nmap.org/book/vscan-technique.html).

Trong lab, ca 02 thấy `unknown` tại cổng mở 18080; ca 03 dùng `-sV` nhận ra HTTP. XML còn ghi `method="probed"`, là bằng chứng nhận diện qua thăm dò. Banner BaseHTTPServer/Python là dữ liệu quan sát từ máy thử nghiệm, không phải bằng chứng tuyệt đối về phần mềm hay hệ điều hành ở mọi môi trường.

## 3.7. Nhận diện hệ điều hành (-O)

Nmap dùng phản hồi TCP/IP để tạo fingerprint và so với cơ sở dữ liệu. Có ít nhất một cổng mở và một cổng đóng giúp tạo điều kiện nhận diện tốt hơn. Đây là suy luận, không phải truy cập trực tiếp tên hệ điều hành của đích. [Nguồn](https://nmap.org/book/man-os-detection.html).

Các đặc trưng có thể liên quan tới tùy chọn TCP, kích thước cửa sổ và phản hồi của các phép thử được thiết kế riêng. Không nên suy ra OS chỉ bằng một giá trị TTL vì đường đi mạng và cấu hình ảnh hưởng quan sát. [Nguồn](https://nmap.org/book/osdetect-methods.html).

## 3.8. NSE và đầu ra

NSE cho phép bổ sung logic bằng Lua, với rule xác định khi nào script phù hợp và action thực hiện công việc. Script `http-title` đọc tiêu đề trang mặc định của HTTP server. Bài dùng chính script này, không bật một tập script rộng mà không biết tác động. [NSE](https://nmap.org/book/nse.html), [http-title](https://nmap.org/nsedoc/scripts/http-title.html).

Lab xuất normal output bằng `-oN` để đọc và XML bằng `-oX` để kiểm tra cấu trúc. Không viết bộ phân tích dựa trên vị trí cột của màn hình khi đã có XML. [Định dạng đầu ra](https://nmap.org/book/man-output.html).

## 3.9. Thời gian, thử lại và giới hạn suy luận

Engine phải thích nghi với phản hồi trễ, mất gói và nhiều probe đang chờ. Việc chưa nhận phản hồi ngay không đủ để kết luận cổng đóng. Sử dụng phép quét quá nhanh hoặc giảm số lần thử có thể thay đổi độ tin cậy. [Thuật toán quét](https://nmap.org/book/port-scanning-algorithms.html).

Bài này không đánh giá tốc độ Nmap. Hai cổng loopback và một lần chạy ngắn không đủ để tuyên bố kỹ thuật nào nhanh hơn trên mạng thật. Kết quả cần được trình bày đúng phạm vi: kiểm chứng trạng thái dịch vụ và thông tin ứng dụng trong lab đã thiết lập.
