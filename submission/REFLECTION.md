# Phản tư sau bài lab

## 1. Công cụ và cách sử dụng

Bài làm có sử dụng OpenAI Codex để đọc cấu trúc repo, hỗ trợ cài đặt các hàm NumPy, rà lỗi, chạy kiểm tra và soạn báo cáo từ kết quả thực nghiệm. Phạm vi hỗ trợ gồm cả mã nguồn và nội dung báo cáo. Các số liệu trong báo cáo lấy từ chương trình chạy trên dữ liệu sinh bằng MSHV 2A202603999, không điền theo số tham chiếu của lớp.

## 2. Kiểm chứng kết quả

Các phép kiểm chứng được thực hiện trong quá trình hoàn thiện gồm 25 test công khai, bộ chấm P1/P2 và kiểm tra hash tệp đóng băng. Ví dụ ECE với chín mẫu có xác suất 0,85 và một mẫu có xác suất 0,05, tất cả mang nhãn 1, được kiểm tra lại bằng phép tính 0,9 × 0,15 + 0,1 × 0,95 = 0,23. Lấy trung bình đều hai bin sẽ cho 0,55 và không phản ánh tỷ trọng mẫu.

Tôi cũng đối chiếu trực tiếp hai tệp `cp5_mixing.json` và `candidate_v2.json`. Tại α = 0,30, F1 ban ngày ở ngưỡng 0,5 là 92,82%, nhưng sau nâng ngưỡng lên 0,65 chỉ còn 92,26%; Recall ban ngày giảm xuống 89,44%. Phát hiện này cho thấy hoàn thành pipeline và đạt test chưa đồng nghĩa ứng viên đã đủ điều kiện phát hành. Việc kiểm tra sau hiệu chuẩn cần được thực hiện riêng.

Điều đáng lưu ý nhất với tôi là nhãn sim đúng vẫn có thể làm mô hình kém đi nếu phân phối đặc trưng sai. Thêm dữ liệu chỉ có ích khi biết dữ liệu đó đang bổ sung thông tin gì và đánh đổi điều gì ở nhóm đã hoạt động tốt. Phần hard mining cũng không thắng lựa chọn ngẫu nhiên trên gói này, nên báo cáo giữ nguyên kết quả thay vì chỉ chọn thí nghiệm thuận lợi.

Những kiểm tra trên do quy trình có công cụ hỗ trợ thực hiện, không phải bằng chứng về một lần tự kiểm chứng tách biệt của học viên. Trước khi nộp và vấn đáp, tôi cần tự chạy lại các lệnh, giải thích được bốn lỗi B1–B4, cách tính ESS, ngân sách trọng số và đánh đổi sau đổi ngưỡng.
