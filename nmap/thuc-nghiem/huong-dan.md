# 5. Hướng dẫn thực nghiệm có thể tái hiện

## 5.1. Mục tiêu và mô hình

Thực nghiệm kiểm tra ba điều: trạng thái cổng thay đổi theo vòng đời dịch vụ; nhận diện giao thức cần dữ liệu ứng dụng; NSE có thể thu thông tin bổ sung. Địa chỉ duy nhất là `127.0.0.1`.

![Mô hình loopback](hinh-anh/mo-hinh-lab.svg)

- Máy quét và HTTP server ở cùng máy.
- TCP 18080: biến thực nghiệm, lúc chưa listen, lúc phục vụ HTTP, sau đó tắt.
- TCP 18081: đối chứng, giữ socket bound nhưng không listen trong khi chạy.
- Nội dung HTTP: trang có tiêu đề `Nmap Local Lab`.
- Không bật host discovery; không đổi firewall; không quét các thiết bị khác.

Mô hình kiểm soát được ground truth nhưng không mô phỏng mạng vật lý. Socket bound mà không listen không phải dịch vụ TCP chấp nhận kết nối.

## 5.2. Chuẩn bị

Cần Python 3.10+ và Nmap đầy đủ dữ liệu/script. Trên Linux dùng trình quản lý gói của bản phân phối hoặc bản Nmap chính thức; Windows/macOS dùng bộ cài từ trang Nmap. Tham khảo [Linux](https://nmap.org/book/inst-linux.html), [Windows](https://nmap.org/book/inst-windows.html), [macOS](https://nmap.org/book/inst-macosx.html).

Sau khi cài, mở terminal mới và kiểm tra:

```bash
nmap --version
python3 --version
```

Trên Windows: `py -3 --version`. Script đã chạy thành công trên Linux; hướng dẫn Windows/macOS là phương án tái hiện cần nhóm tự kiểm tra. Không cần cài thư viện Python ngoài standard library.

## 5.3. Chạy tự động — cách khuyến nghị

Tại thư mục gốc repo:

```bash
python3 thuc-nghiem/chay-lab.py
```

Script lần lượt:

1. Kiểm tra Nmap có trong PATH và tạo thư mục kết quả mới.
2. Giữ hai cổng chưa listen, quét trạng thái ban đầu.
3. Bật HTTP trên 18080, quét lại cả hai cổng.
4. Thêm `-sV --version-light` để nhận diện dịch vụ.
5. Thêm `--script http-title` để lấy tiêu đề.
6. Tắt HTTP, quét lại để xác nhận trở về closed.
7. Ghi metadata, lệnh, kết quả và trạng thái kiểm tra trong manifest.

Nếu đạt, dòng cuối ghi `Trạng thái: passed`. Không coi việc script chỉ chạy tới cuối là đủ: mở manifest để xem từng check và xem log tương ứng. Các lần chạy được lưu riêng theo UTC; giờ trong log Nmap theo đồng hồ máy chạy.

## 5.4. Thiết kế từng ca

| Ca | Điều kiện đầu vào | Thao tác | Tiêu chí đạt |
|---|---|---|---|
| 01 | Chưa có listener trên hai cổng | TCP Connect, chỉ hai cổng | Cả hai closed |
| 02 | HTTP listen ở 18080 | Giữ lệnh quét cơ bản | 18080 open; 18081 closed |
| 03 | HTTP vẫn hoạt động | Thêm nhận diện dịch vụ | XML ghi http, method=probed |
| 04 | HTTP vẫn hoạt động | Nhận diện + http-title | Đọc đúng tiêu đề đã đặt |
| 05 | HTTP đã đóng | Quét cơ bản lần cuối | Cả hai closed |

Các tiêu chí này được kiểm tra ngay trong script; nếu sai, chương trình báo lỗi và manifest ghi failed. Không sửa XML để vượt qua kiểm tra.

## 5.5. Các tùy chọn dùng trong lab

| Tùy chọn | Mục đích trong thiết kế |
|---|---|
| -n | Không tra tên DNS, giảm biến không cần thiết |
| -Pn | Bỏ host discovery, tập trung vào phép quét cổng |
| -sT | Chọn TCP Connect rõ ràng, không phụ thuộc lựa chọn mặc định |
| --reason | Ghi lý do phân loại để đọc cùng trạng thái |
| -p 18080,18081 | Giới hạn phạm vi đúng hai cổng |
| -sV | Yêu cầu thăm dò dịch vụ |
| --version-light | Dùng chế độ nhận diện nhẹ cho lab đơn giản |
| --script http-title | Chỉ chọn script phục vụ câu hỏi nghiên cứu |
| -oN / -oX | Lưu bản đọc được và bản có cấu trúc |

Nguồn các nhóm tùy chọn: [kỹ thuật quét](https://nmap.org/book/man-port-scanning-techniques.html), [dịch vụ](https://nmap.org/book/man-version-detection.html), [đầu ra](https://nmap.org/book/man-output.html).

## 5.6. Xem bằng chứng

Mỗi ca có ba file: `.nmap` là normal output gốc; `.xml` là đầu ra cấu trúc gốc; `.txt` lưu stdout/stderr của tiến trình Nmap. `manifest.json` ghi phiên bản, nền tảng, command thực tế, return code, trạng thái cổng và các checks.

Đường dẫn tuyệt đối trong command là đường dẫn của máy đã chạy; không sao chép nguyên đường dẫn đó sang máy khác. Chạy script để tự tạo đúng đường dẫn cho máy mình. Log kèm ZIP giữ nguyên nội dung thay vì sửa đường dẫn làm mất tính nguyên bản.

## 5.7. Thực hiện thủ công để trình bày

Script phù hợp kiểm tra toàn bộ. Khi thuyết trình muốn dừng ở từng bước, có thể dùng cách thủ công trong [lenh.txt](lenh.txt): tạo thư mục web riêng, mở HTTP bằng Python, quét từ terminal khác và dùng Ctrl+C tại terminal HTTP để dừng. Cách thủ công không giữ cổng đối chứng như script; phải xác nhận cổng 18081 không bị dịch vụ khác sử dụng.

Không chạy đồng thời script tự động và HTTP thủ công trên cùng cổng. Trong cách thủ công, banner có thể là SimpleHTTPServer thay vì BaseHTTPServer, vì lớp handler khác nhau; đó không phải lỗi Nmap.

## 5.8. Chụp ảnh của nhóm

Ảnh cần thấy lệnh, đích, trạng thái cổng và kết quả liên quan. Nên chụp phiên bản môi trường, ca 02, ca 03, ca 04 và ca 05. Nếu chạy script nhanh quá, mở file log trong terminal bằng `cat` rồi chụp, ghi chú rõ đây là ảnh xem lại log của lần chạy nào. Không trình bày ảnh xem log như ảnh Wireshark.

Sơ đồ trong thư mục hinh-anh là minh họa tự biên soạn, không thay thế ảnh chụp màn hình. Bộ ZIP chưa chứa ảnh màn hình của nhóm hoặc file pcap.

## 5.9. Xử lý lỗi

| Hiện tượng | Việc kiểm tra |
|---|---|
| Không tìm thấy nmap | Cài công cụ, kiểm tra PATH, mở lại terminal |
| Address already in use | Kiểm tra ứng dụng đang dùng cổng; dừng lab cũ do mình mở hoặc chọn thời điểm chạy khác |
| Bị chặn bind hoặc kết nối | Kiểm tra chính sách của môi trường; chuyển sang máy lab được phép |
| Không nhận ra HTTP | Xem log 03, XML, bản Nmap và dữ liệu probes |
| Không có http-title | Kiểm tra bộ script được cài đủ, đọc lỗi trong ca 04 |
| Assertion thất bại | Giữ nguyên kết quả failed và tìm nguyên nhân; không sửa log cho khớp |

Script đặt timeout cho mỗi tiến trình Nmap. Khi có lỗi thông thường, tài nguyên HTTP và socket được đóng trong finally. Cưỡng bức tắt cả tiến trình hoặc tắt máy có thể để lại lần chạy chưa đủ bằng chứng; không sử dụng lần đó làm kết quả hoàn tất.
