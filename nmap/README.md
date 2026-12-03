# Nghiên cứu công cụ Nmap và thực nghiệm

**Bộ tài liệu tham khảo hoàn chỉnh cho repository học phần** · Biên soạn ngày 03/12/2026.

## Tóm tắt

Đề tài nghiên cứu Nmap theo ba lớp: kiến trúc và dữ liệu của công cụ; cơ chế xử lý phép quét trong mã nguồn; thực nghiệm có đối chứng. Trọng tâm phân tích là TCP Connect scan, đối chiếu thêm TCP SYN scan. Bộ lab kiểm tra vòng đời một dịch vụ HTTP trên loopback: chưa bật, đang bật, nhận diện dịch vụ, đọc tiêu đề bằng NSE và tắt dịch vụ.

Bộ ZIP chứa tài liệu nghiên cứu, chương trình tái hiện lab và kết quả đã chạy thật trong môi trường soạn tài liệu. **Đây chưa phải bằng chứng nhóm sinh viên đã tự thực hiện.** Trước khi nộp, nhóm cần chạy lại trên máy của mình, tự chụp màn hình theo yêu cầu giảng viên, bổ sung thông tin thành viên và đọc hiểu kết quả. Không có số liệu hay ảnh chụp thực nghiệm giả lập được trình bày như bằng chứng thật.

## Đọc theo thứ tự

1. [Tổng quan, mục tiêu và câu hỏi nghiên cứu](nghien-cuu/tong-quan.md).
2. [Các thành phần và quan hệ giữa chúng](nghien-cuu/thanh-phan.md).
3. [Nguyên lý quét và cách suy luận trạng thái](nghien-cuu/nguyen-ly-quet.md).
4. [Phân tích mã nguồn tại commit cố định](nghien-cuu/phan-tich-ma-nguon.md).
5. [Hướng dẫn dựng và chạy lab](thuc-nghiem/huong-dan.md).
6. [Phân tích kết quả đã chạy](thuc-nghiem/phan-tich-ket-qua.md).
7. [Các bước hoàn thiện để nộp](CHUAN-BI-NOP.md).

## Cấu trúc

```text
nmap-nghien-cuu/
├── README.md
├── CHUAN-BI-NOP.md
├── TAI-LIEU-THAM-KHAO.md
├── nguon-ma.json
├── SHA256SUMS.txt
├── nghien-cuu/
│   ├── tong-quan.md
│   ├── thanh-phan.md
│   ├── nguyen-ly-quet.md
│   ├── phan-tich-ma-nguon.md
│   └── thuat-ngu.md
└── thuc-nghiem/
    ├── huong-dan.md
    ├── lenh.txt
    ├── chay-lab.py
    ├── phan-tich-ket-qua.md
    ├── mo-rong-hai-may.md
    ├── ket-qua/
    │   ├── README.md
    │   └── lan-chay-.../  # .txt, .nmap, .xml, manifest.json
    └── hinh-anh/
        ├── README.md
        ├── kien-truc.svg
        └── mo-hinh-lab.svg
```

## Chạy nhanh

Cần Nmap trong PATH và Python 3.10 trở lên. Mở terminal tại thư mục gốc repo:

```bash
nmap --version
python3 --version
python3 thuc-nghiem/chay-lab.py
```

Trên Windows có thể dùng `py -3` thay `python3`. Script đã được kiểm tra trên Linux với Nmap 7.98 và Python 3.14.4; chưa xác nhận trên Windows/macOS. Nếu cổng 18080 hoặc 18081 đang bị chiếm, chương trình dừng thay vì tắt tiến trình khác.

Script chỉ quét `127.0.0.1`, mở HTTP tại `127.0.0.1:18080`, không đổi cấu hình tường lửa và không cần quyền root cho các ca đã kiểm tra. Mỗi lần chạy tạo thư mục kết quả riêng, không ghi đè bằng chứng cũ. Đọc trường `status` và `checks` trong `manifest.json` để biết kiểm tra có đạt không.

## Phạm vi bằng chứng

| Nội dung | Mức độ hoàn thành trong bộ tham khảo |
|---|---|
| Cấu trúc và luồng điều phối Nmap | Đã đọc mã nguồn, có liên kết cố định |
| TCP Connect và vòng đời dịch vụ | Đã thực nghiệm; có đối chứng cổng đóng |
| Nhận diện HTTP, NSE http-title | Đã thực nghiệm, có kiểm tra XML |
| SYN, UDP, OS detection | Đã trình bày nguyên lý; chưa thực nghiệm |
| Host discovery, tường lửa, packet capture | Có hướng dẫn mở rộng; chưa có dữ liệu đo |
| Ảnh màn hình máy của nhóm | Chưa có; thư mục ảnh chứa sơ đồ và hướng dẫn chụp |
| Báo cáo Word/PDF, slide, bản in | Không thuộc gói repo này |

## Nguồn và phiên bản

Mã nguồn nghiên cứu lấy từ mirror chính thức của Nmap, cố định bằng commit trong [nguon-ma.json](nguon-ma.json). Binary thực nghiệm là Nmap 7.98 có sẵn trên máy. Chưa biên dịch binary từ commit nghiên cứu; không tuyên bố hai bản trùng từng dòng. Mọi mô tả cấp hàm được gắn với commit nghiên cứu, mọi số liệu được gắn với bản thực nghiệm.

Các tài liệu do bộ tham khảo này biên soạn, có hỗ trợ AI. Mã nguồn Nmap không được sao chép trọn bộ vào repository. Nmap và các thành phần liên quan giữ nguyên quyền tác giả và điều kiện cấp phép của tác giả gốc; không gắn giấy phép mới cho chúng. Khi dùng bộ tham khảo, tuân thủ quy định trích dẫn và sử dụng AI của học phần.

## Thông tin nhóm cần điền

- Trường, khoa, học phần: **[nhóm bổ sung]**.
- Giảng viên, lớp, mã nhóm: **[nhóm bổ sung]**.
- Thành viên và phân công thực tế: **[nhóm bổ sung, tối đa 5 người theo ảnh yêu cầu]**.
- Link GitHub, slide, báo cáo: **[bổ sung khi đăng tải]**.
