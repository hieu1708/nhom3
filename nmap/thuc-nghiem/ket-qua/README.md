# Dữ liệu thực nghiệm

Các thư mục lan-chay-* được sinh từ chay-lab.py trong môi trường soạn tài liệu, không phải máy của nhóm sinh viên. Tên thư mục chứa giờ UTC; log Nmap giữ giờ máy chạy. Không sửa nội dung log gốc.

Mỗi lần hoàn tất có 5 ca × 3 định dạng (.txt, .nmap, .xml) và manifest.json. Manifest ghi nguồn gốc, phiên bản, command, trạng thái và các kiểm tra. Chỉ sử dụng lần chạy có status=passed để minh họa hoàn tất; lần failed cần giữ riêng để tìm lỗi.

Đọc ../phan-tich-ket-qua.md để biết lần nào được dùng trong phân tích. Khi nhóm chạy lại, thư mục mới được tạo tự động. Không ghi đè lần tham khảo hoặc nhận các log tham khảo là do nhóm tự tạo.

SHA256SUMS.txt ở gốc repo kiểm tra tính toàn vẹn các file được đóng gói ban đầu. File mới sinh sau khi tải ZIP không nằm trong danh sách ban đầu.
