# 6. Phân tích kết quả thực nghiệm

## 6.1. Nguồn gốc dữ liệu

Dữ liệu trong chương này được sinh bằng script đi kèm trên **máy soạn tài liệu**, không phải máy của nhóm sinh viên. Lần chạy dùng để phân tích: [lan-chay-20261203T093123.137427Z](ket-qua/lan-chay-20261203T093123.137427Z/manifest.json). Năm ca đều hoàn tất với return code 0; năm kiểm tra đã đạt.

- Mục tiêu: 127.0.0.1, TCP 18080 và 18081.
- Nmap: 7.98; Python: 3.14.4.
- Nền tảng ghi trong manifest: `Linux 7.0.0-44-generic`.
- Giờ bắt đầu tên thư mục là UTC, tương ứng khoảng 16:31 ngày 03/12/2026 tại UTC+7.
- Cách quét: TCP Connect, bỏ discovery, không phân giải DNS.
- Không có capture gói tin hoặc kết quả raw scan trong lần chạy này.

## 6.2. Bảng quan sát

| Ca | TCP 18080 | TCP 18081 | Thời gian Nmap báo (giây) |
|---|---|---|---|
| 01-truoc-khi-bat | closed | closed | 0.07 |
| 02-da-bat-http | open | closed | 0.06 |
| 03-nhan-dien-dich-vu | open | closed | 6.45 |
| 04-nse-http-title | open | closed | 6.60 |
| 05-sau-khi-tat | closed | closed | 0.09 |

Thời gian trên là thuộc tính elapsed trong XML của từng ca. Đây không phải benchmark: ca có -sV và NSE làm thêm công việc, môi trường loopback và số cổng quá nhỏ để so sánh hiệu năng chung.

## 6.3. Ca 01 — trước khi bật

[Log normal](ket-qua/lan-chay-20261203T093123.137427Z/01-truoc-khi-bat.nmap) · [XML](ket-qua/lan-chay-20261203T093123.137427Z/01-truoc-khi-bat.xml)

Cả hai cổng đóng, lý do conn-refused. Script đã bind các socket nhưng chưa listen. Kết quả phù hợp với điều kiện đầu vào: chưa có ứng dụng chấp nhận TCP ở hai cổng. Đây cũng là bước phát hiện tình huống môi trường không đúng trước khi phân tích các ca sau.

Không suy ra “máy tắt” từ hai cổng đóng; thực tế mục tiêu là chính máy đang chạy. Dòng Host is up/user-set xuất hiện do dùng -Pn, không phải discovery thành công.

## 6.4. Ca 02 — HTTP được bật

[Log normal](ket-qua/lan-chay-20261203T093123.137427Z/02-da-bat-http.nmap) · [XML](ket-qua/lan-chay-20261203T093123.137427Z/02-da-bat-http.xml)

Cổng 18080 chuyển sang open, cổng 18081 vẫn closed. Biến được thay đổi là trạng thái listen của HTTP server; mục tiêu, hai cổng và loại quét giữ nguyên. Đối chứng giúp loại trừ cách giải thích rằng mọi cổng đều tự chuyển sang open.

Tên dịch vụ của 18080 ở bước này là unknown. Đây là kết quả hữu ích: trạng thái mở không đủ để biết ứng dụng nào đang phục vụ. Dù HTTP server đang hoạt động, phép quét cơ bản chưa yêu cầu pha nhận diện ứng dụng.

Cột REASON ghi syn-ack trong đầu ra này nhưng lệnh vẫn là -sT. Không dùng riêng nhãn đó để gọi đây là SYN scan. Command và scaninfo trong XML mới mô tả kiểu quét đã được yêu cầu.

## 6.5. Ca 03 — thêm nhận diện dịch vụ

[Log normal](ket-qua/lan-chay-20261203T093123.137427Z/03-nhan-dien-dich-vu.nmap) · [XML](ket-qua/lan-chay-20261203T093123.137427Z/03-nhan-dien-dich-vu.xml)

Cùng cổng 18080 được nhận diện là http; phiên bản hiển thị BaseHTTPServer 0.6 (Python 3.14.4). XML ghi method=probed. Kết quả cho thấy pha nhận diện đã thu dữ liệu ứng dụng, thay vì chỉ đoán theo số cổng.

Ground truth do script cung cấp: server sử dụng BaseHTTPRequestHandler của Python và trả trang HTML. Sự phù hợp giữa cấu hình và đầu ra hỗ trợ kết luận nhận diện đúng trong lab này. Banner có thể bị sửa ở ứng dụng khác, nên không mở rộng kết luận thành đảm bảo nhận diện chính xác ở mọi máy.

## 6.6. Ca 04 — chạy NSE http-title

[Log normal](ket-qua/lan-chay-20261203T093123.137427Z/04-nse-http-title.nmap) · [XML](ket-qua/lan-chay-20261203T093123.137427Z/04-nse-http-title.xml)

NSE trả `Nmap Local Lab`, trùng với title trong trang thử nghiệm. Kiểm tra tự động tìm script có id=http-title ở đúng cổng 18080 và kiểm tra nội dung. Như vậy đầu ra được đối chiếu với dữ liệu đầu vào đã kiểm soát, không chỉ kiểm tra có chữ “http” trên màn hình.

Kết quả này chỉ chứng minh việc đọc tiêu đề HTTP. Nó không chứng minh web an toàn, không phải quét lỗ hổng toàn diện và không kiểm tra các chức năng của website.

## 6.7. Ca 05 — sau khi tắt

[Log normal](ket-qua/lan-chay-20261203T093123.137427Z/05-sau-khi-tat.nmap) · [XML](ket-qua/lan-chay-20261203T093123.137427Z/05-sau-khi-tat.xml)

Sau shutdown và đóng socket server, hai cổng trở lại closed. Ca này tạo một vòng đối chứng trước–trong–sau, cho thấy kết quả gắn với sự tồn tại của listener trong điều kiện đang thử nghiệm. Việc gọi lại Nmap ở tiến trình mới cũng tránh diễn giải trạng thái trước đó như dữ liệu cập nhật liên tục.

## 6.8. Trả lời câu hỏi nghiên cứu

| Câu hỏi | Kết luận được hỗ trợ | Bằng chứng |
|---|---|---|
| RQ1 | Có sự tách điều phối và thực hiện phép quét | Phân tích nguồn, không phải log runtime |
| RQ2 | Trạng thái cổng theo vòng đời listener trong lab | Ca 01, 02, 05 và đối chứng 18081 |
| RQ3 | Biết open chưa đủ biết HTTP | Ca 02 so với ca 03 |
| RQ4 | NSE lấy thông tin ứng dụng cụ thể | Ca 04 và title đã đặt |
| RQ5 | Kết quả có giới hạn theo phạm vi quan sát | Chỉ loopback, hai cổng TCP, không firewall |

## 6.9. Hạn chế và kết luận

Chưa đo host discovery, UDP, SYN raw, OS detection, router, NAT hoặc mất gói. Chưa có screenshot và pcap của nhóm. Binary 7.98 chưa được chứng minh là build của commit đọc nguồn. Một lần chạy đạt không chứng minh tính ổn định đa nền tảng; đã kiểm tra thành công trên Linux trong môi trường hiện tại.

Trong phạm vi đã kiểm tra, Nmap phản ánh đúng việc bật/tắt HTTP, phân biệt cổng đối chứng và cung cấp thêm thông tin khi được yêu cầu nhận diện dịch vụ/NSE. Phần nguồn giúp giải thích các cơ chế có liên quan nhưng không thay thế việc quan sát trực tiếp đường thực thi. Bước tiếp theo hợp lý là nhóm tự tái hiện và bổ sung thí nghiệm hai máy theo kế hoạch riêng nếu cần mở rộng phạm vi.
