# 7. Mở rộng hai máy — kế hoạch chưa thực hiện

**Trạng thái:** các bước dưới đây là thiết kế đề xuất. Bộ ZIP không có kết quả SYN, UDP, firewall, OS detection hoặc pcap tương ứng. Chỉ đưa vào chương “kết quả thực nghiệm” sau khi nhóm thực sự chạy và lưu bằng chứng.

## 7.1. Môi trường

Dùng hai máy ảo trong mạng host-only riêng. Máy A chạy Nmap; máy B chạy một HTTP server lab. Ví dụ minh họa: A = 192.168.56.10, B = 192.168.56.20. Địa chỉ phải được kiểm tra lại trên máy thực tế; không giả định subnet này luôn là mạng lab.

Trên B, tạo thư mục chỉ chứa index.html thử nghiệm, sau đó mở server với địa chỉ của card host-only:

```bash
python3 -m http.server 18080 --bind 192.168.56.20 --directory ./web-lab
```

Không phục vụ thư mục chứa tài liệu cá nhân. Mạng host-only và địa chỉ bind phải được cấu hình trước. Xác nhận có cổng mở 18080 và cổng đối chứng không listen 18081 trước khi so sánh.

## 7.2. Discovery

Trên A, chỉ kiểm tra IP của B đã được xác nhận:

```bash
nmap -sn -n 192.168.56.20
```

Lưu đầu ra vào file riêng cùng phiên bản môi trường. Nếu chạy trên Ethernet cùng mạng, cần ghi nhận khả năng ARP tham gia discovery; không gọi mọi hoạt động này là ICMP ping. Nguồn: [Host discovery](https://nmap.org/book/man-host-discovery.html).

## 7.3. So sánh Connect và SYN

```bash
nmap -n -Pn -sT --reason -p 18080,18081 -oN connect.nmap -oX connect.xml 192.168.56.20
sudo nmap -n -Pn -sS --reason -p 18080,18081 -oN syn.nmap -oX syn.xml 192.168.56.20
```

Giữ nguyên dịch vụ khi so sánh. Chỉ dùng sudo trên máy lab được phép. Kết quả mong đợi khi không có bộ lọc can thiệp: cùng xác định cổng dịch vụ mở và cổng đối chứng đóng. Đây là dự đoán, không phải dữ liệu đã thu.

## 7.4. Bắt gói

Dùng Wireshark trên interface host-only của A hoặc B. Bắt đầu capture trước khi chạy từng lệnh và dừng sau khi lệnh xong. Lưu hai file PCAPNG riêng, không ghi đè. Có thể dùng display filter:

```text
ip.addr == 192.168.56.20 && (tcp.port == 18080 || tcp.port == 18081)
```

Display filter chỉ lọc phần đang xem, không tự loại dữ liệu khác khỏi file capture. Kiểm tra phạm vi và dữ liệu trước khi công khai. Đọc hướng gói, cờ TCP và thứ tự tương đối; đừng kết luận chỉ từ màu của dòng Wireshark.

Câu hỏi cần trả lời: có hoàn thành bắt tay không, cổng đóng trả gì, SYN scan và Connect khác nhau ở đâu? Dùng ảnh thật của từng capture; không dùng sơ đồ trong repo để giả làm capture.

## 7.5. Tường lửa và OS detection

Để nghiên cứu filtered, cần một quy tắc DROP áp dụng riêng cho cổng lab trên B, sau đó quét trước/sau từ A và hoàn nguyên. **Không kèm lệnh đổi firewall tự động** vì cú pháp và rủi ro mất kết nối phụ thuộc hệ điều hành. Nhóm phải dùng console máy ảo, ghi rõ rule, phạm vi và cách xóa đúng rule. Không flush toàn bộ ruleset.

Nếu thử nhận diện hệ điều hành:

```bash
sudo nmap -n -Pn -sS -O --reason -p 18080,18081 -oN os.nmap -oX os.xml 192.168.56.20
```

Ghi cả trường hợp không nhận diện được hoặc có cảnh báo. So sánh với hệ điều hành đã biết của B. Không sửa tên OS trong log cho đúng mong đợi. Bài lab loopback hiện tại không cung cấp bằng chứng này.

## 7.6. Mẫu ghi nhận mỗi ca mở rộng

- Mã ca, ngày giờ và người thực hiện.
- Phiên bản Nmap, OS hai máy, sơ đồ và địa chỉ thực tế.
- Điều kiện trước khi chạy, dịch vụ/cổng, trạng thái tường lửa.
- Lệnh đầy đủ và file đầu ra.
- Dự đoán trước khi chạy.
- Quan sát thực tế, ảnh/pcap đi kèm.
- So sánh với dự đoán và giải thích sai khác.
- Việc hoàn nguyên, giới hạn và câu hỏi còn lại.

Không lấy kết quả một lần chạy để khẳng định độ chính xác chung của Nmap. Nếu nghiên cứu thời gian, cần lặp lại trong điều kiện nhất quán và báo cáo cách đo riêng.
