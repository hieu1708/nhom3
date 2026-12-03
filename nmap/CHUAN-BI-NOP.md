# Hoàn thiện bộ repo trước khi nộp

## 1. Những việc đã có trong gói

- Tài liệu tổng quan, thành phần, nguyên lý và phân tích mã nguồn.
- Link nguồn cố định tới các hàm đã nghiên cứu.
- Lab tự động có đối chứng và kiểm tra kết quả.
- Log thực trên máy soạn tài liệu, metadata và phân tích.
- Sơ đồ tự biên soạn, hướng dẫn tái hiện và kế hoạch mở rộng.

## 2. Những việc nhóm phải hoàn thiện

- [ ] Điền trường, lớp, học phần, giảng viên, nhóm và thành viên.
- [ ] Chạy lại lab, giữ kết quả của nhóm tách biệt với lần chạy tham khảo.
- [ ] Tự chụp ảnh minh họa theo danh sách trong thư mục hinh-anh.
- [ ] Ghi phân công thực tế; không ghi tên người vào công việc chưa làm.
- [ ] Kiểm tra mức độ nghiên cứu mã nguồn mà giảng viên yêu cầu.
- [ ] Nếu tuyên bố đã làm SYN/firewall/OS/pcap, thực hiện và bổ sung bằng chứng thật.
- [ ] Chuyển nội dung thành báo cáo Word/PDF, slide và bản in theo yêu cầu.
- [ ] Kiểm tra quy định trích dẫn/sử dụng AI của học phần.

## 3. Đưa repo lên GitHub

Tạo repository mới, đặt tên ví dụ `nmap-nghien-cuu`. Giải nén ZIP, đưa **nội dung bên trong nmap-nghien-cuu** lên gốc repository để README hiển thị ngay. Có thể dùng chức năng tải file của giao diện GitHub hoặc Git nếu đã quen. Giữ nguyên các thư mục con.

Chỉ công khai sau khi đã kiểm tra dữ liệu và bổ sung thông tin cần thiết. Nếu repo riêng tư, cấp quyền cho người chấm theo hướng dẫn lớp. Mở thử link bằng tài khoản có quyền tương đương người chấm; chỉ đăng nhập được bằng tài khoản của mình chưa chứng minh người khác truy cập được.

Không cần upload toàn bộ source Nmap upstream. Dùng các link commit trong bài để chứng minh nguồn tham khảo. Mã do repo này cung cấp là script dựng và kiểm tra thực nghiệm, không tuyên bố Nmap là mã do nhóm viết.

## 4. Ghép vào báo cáo đúng bố cục yêu cầu

| Phần báo cáo | Nội dung dùng làm cơ sở |
|---|---|
| Bìa chính, bìa phụ | Nhóm tự điền đúng mẫu trường |
| Mục lục | Tạo từ heading sau khi biên tập Word |
| Danh mục viết tắt | nghien-cuu/thuat-ngu.md |
| Danh mục bảng, hình | Các bảng/sơ đồ và ảnh thực tế của nhóm |
| Tóm tắt | README và kết quả đã được nhóm kiểm tra |
| Lời nói đầu | Lý do chọn đề tài, mục tiêu học phần |
| Nội dung chương 1 | tong-quan.md |
| Nội dung chương 2 | thanh-phan.md và nguyen-ly-quet.md |
| Nội dung chương 3 | phan-tich-ma-nguon.md |
| Nội dung chương 4 | huong-dan.md và phan-tich-ket-qua.md |
| Kết luận | Những điều kiểm chứng được, hạn chế, hướng mở rộng |
| Tài liệu tham khảo | TAI-LIEU-THAM-KHAO.md và link nguồn trong từng chương |
| Phụ lục | Lệnh, kết quả, phân công công việc thực tế |
| Bìa sau | Theo mẫu trường |

Đây là gợi ý ánh xạ, không phải file Word đã định dạng. Không đưa nguyên các checklist nội bộ vào phần nội dung chính của báo cáo.

## 5. Mẫu bảng phân công để điền trung thực

| Thành viên / MSSV | Nhiệm vụ thực tế | Sản phẩm/bằng chứng | Trạng thái |
|---|---|---|---|
| [Bổ sung] | [Bổ sung] | [File/commit/link] | [Bổ sung] |

Có thể một người làm nhiều phần hoặc nhiều người cùng kiểm tra; không tự chia đều phần trăm khi chưa có thông tin.

## 6. Đối chiếu các hạn trong ảnh

- GitHub: **12:00 ngày 22/12**.
- Slide: **12:00 ngày 22/12**.
- Báo cáo bản mềm: **23:59 ngày 24/12**.
- Yêu cầu chung còn ghi nộp trước khi báo cáo; cần kiểm tra lịch lớp.

Ảnh không nêu năm, nơi nộp ZIP hoặc thời hạn riêng cho bản cứng. Không tự suy ra các thông tin này từ ngày biên soạn repo.

File nén nộp toàn bộ học phần được yêu cầu chứa BAOCAO, SLIDE, MANGUON. Gói hiện tại là **repo nghiên cứu và thực nghiệm**, có thể đặt vào MANGUON. Nó không thay thế BAOCAO, SLIDE hay báo cáo in.
