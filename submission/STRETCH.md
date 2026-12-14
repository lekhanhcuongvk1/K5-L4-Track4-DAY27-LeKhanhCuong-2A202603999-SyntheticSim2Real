# Thử thêm hai cách tuyển chọn dữ liệu

## ST1. Chọn ngưỡng Label Trust từ tập kiểm tay

Chạy từ thư mục gốc:

```powershell
$env:PYTHONUTF8='1'
.venv\Scripts\python -m stretch.tune_trust
```

Tôi quét min_iou từ 0,30 đến 0,90 và min_score từ 0,20 đến 0,90, cùng bước 0,05. Chỉ dùng nhãn của 60 mẫu kiểm tay để chọn ngưỡng: precision mẫu giữ phải đạt ít nhất 98%, sau đó tối đa số mẫu giữ trong tập kiểm tay. Khi hoà, ưu tiên min_iou nhỏ rồi min_score nhỏ. Nhãn validation thật chỉ dùng đánh giá tác động downstream, không dùng chọn ngưỡng lọc.

Ngưỡng được chọn là min_iou = 0,30 và min_score = 0,20. Nó giữ 35 mẫu kiểm tay với precision 100%, bằng cấu hình mặc định. Cả hai cấu hình cùng giữ 442/640 mẫu trên toàn kho; cùng chọn α = 0,30, Recall đêm mưa 96,67% và F1 ban ngày 92,82%. Thay đổi Recall là 0 điểm phần trăm. Chi tiết được lưu trong `stretch/trust_results.json`. Tập kiểm tay nhỏ và nhiều cấu hình đồng hạng, vì vậy chưa có cơ sở xem cấu hình thắng trên tập này là tối ưu cho mọi lô dữ liệu tương lai.

## ST2. Hard mining so với chọn ngẫu nhiên

```powershell
.venv\Scripts\python -m stretch.hard_mining
```

Kho sau làm sạch gồm 737 mẫu: 330 gen và 407 sim đã Targeted DR. Cả hai cách đều lấy 368 mẫu, tức làm tròn xuống 50% kho, rồi quét cùng lưới α với tổng trọng số huấn luyện bằng 684. Chọn ngẫu nhiên dùng seed 42, không hoàn lại. Hard mining lấy những mẫu có |p − 0,5| nhỏ nhất theo v1; khi hoà, ưu tiên chỉ số nhỏ.

| Cách chọn | α được chọn | Recall đêm mưa | F1 ban ngày |
|---|---:|---:|---:|
| Ngẫu nhiên 50% | 0,30 | 96,67% | 92,82% |
| Hard mining 50% | 0,30 | 91,67% | 93,04% |

Hard mining giảm Recall đêm mưa 5 điểm phần trăm, đổi lại F1 ban ngày tăng khoảng 0,22 điểm. Kết quả chưa ủng hộ thay thế cách chọn ngẫu nhiên trong gói này. Một khả năng là v1 còn yếu ở đêm mưa, nên độ bất định của nó không phản ánh đầy đủ giá trị của từng mẫu; lấy riêng mẫu gần biên cũng có thể làm mất độ phủ. Cần thử thêm nhiều seed và dữ liệu cảnh mới trước khi kết luận rộng hơn.

![Đường cong so sánh](../stretch/hard_mining.png)

Các script tự sinh JSON và biểu đồ trong `stretch/`, không sửa kết quả pipeline chính hay tệp đóng băng. Kết quả ST1/ST2 phản ánh gói dữ liệu cá nhân, không bảo đảm điểm bonus do giảng viên đánh giá.
