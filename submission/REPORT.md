# Báo cáo Lab Day 27

- **MSHV:** 2A202603999
- **Họ và tên:** Lê Khánh Cường
- **Lớp:** L4

## 1. Dự đoán

| # | Câu hỏi | Dự đoán |
|---|---|---|
| 1 | Chia theo khung thay vì cảnh ảnh hưởng thế nào? | Recall đêm mưa tăng giả tạo vì mô hình có thể ghi nhớ bối cảnh của những khung cùng cảnh ở cả train và val. |
| 2 | Trộn dữ liệu sinh chưa lọc có ích không? | Tôi dự đoán hiệu quả không ổn định: nhãn sai có thể làm giảm khả năng phát hiện đêm mưa và tăng báo động giả ban ngày. |
| 3 | Lặp 24 khung lên 360 lượt có tương đương 360 mẫu mới? | Không. Vẫn chỉ có 24 khung gốc; trọng số lớn không tạo thêm thông tin độc lập và làm ESS thấp hơn số lượt danh nghĩa. |
| 4 | DR quá rộng hay DR khớp log thật tốt hơn? | DR khớp log thật tốt hơn vì điều chỉnh đúng từng kênh và mô phỏng tỷ lệ mất tín hiệu; nhiễu quá rộng sẽ phá tín hiệu phân lớp. |
| 5 | Chỉ số nào cảnh báo khi tăng α lên 85%? | F1 và precision ban ngày; recall có thể vẫn cao khi mô hình báo dương quá nhiều. |

## 2. Kiểm toán ban đầu và rò rỉ cảnh

Khi chia đúng theo cảnh, Recall ban ngày đạt 96,11%, còn đêm mưa chỉ đạt 48,33%. Recall chung là 87,25% và macro recall là 85,28%. Nhìn riêng con số tổng, tôi dễ đánh giá mô hình tốt hơn khả năng vận hành thật của nó trong mưa đêm: nhóm ban ngày chiếm 360/612 khung validation, còn đêm mưa có 120 khung.

Chia ngẫu nhiên theo khung làm Recall đêm mưa tăng lên 95,45%, tức cao hơn 47,12 điểm phần trăm. Cả 432 khung validation của cách chia này đều có cảnh xuất hiện trong train; tổng cộng có 216 cảnh bị trùng. Với bản chia đúng và hàm chia theo nhóm cảnh đã cài, số cảnh trùng đều bằng 0. Mức tăng này không thể được xem là tiến bộ của mô hình, bởi dữ liệu đánh giá đã để lộ bối cảnh mà mô hình từng học.

![Recall theo lát cắt](../results/fig_cp1_slices.png)

## 3. Phễu làm sạch dữ liệu sinh và ESS

| Bước | Số mẫu giữ lại | Số bị loại ở bước này |
|---|---:|---:|
| Dữ liệu sinh ban đầu | 640 | — |
| Label Trust | 442 | 66 thiếu vật, 66 lệch hộp, 66 vật ma |
| Khử rò rỉ validation | 418 | 24 |
| Khử gần trùng | 330 | 88 |
| Chọn tập con giàu thông tin ở CP3 | 140 | 190 không được chọn theo ngân sách |

Trong 60 mẫu kiểm tay, bộ lọc giữ 35 mẫu; cả 35 đều sạch và toàn bộ mẫu bẩn đều bị loại. Precision mẫu giữ và recall loại mẫu bẩn cùng đạt 100%, residual noise bằng 0 trên tập kiểm tay. Tôi chỉ xem đây là bằng chứng trên tập nhỏ đã kiểm, chưa đủ để kết luận mọi dữ liệu sinh mới đều sạch.

Khử rò rỉ phải làm trước khử trùng. Nếu giữ một mẫu gần validation rồi dùng nó làm đại diện cho một cụm trùng, tập huấn luyện vẫn có thể hưởng lợi từ thông tin của tập đánh giá. Sau đó, khử trùng chỉ so ứng viên mới với những mẫu thực sự đã giữ.

Tập train thực tế có 684 khung, trong đó 12 khung đêm mưa thuộc hai cảnh. Khi tăng trọng số nhóm này lên 15 lần, số lượt danh nghĩa thành 852 nhưng ESS chỉ còn 215,27; nếu có 852 mẫu độc lập trọng số bằng nhau thì ESS là 852. Kết quả này củng cố dự đoán rằng lặp mẫu không tạo thêm thông tin. Ví dụ 24 khung trong câu hỏi dự đoán chỉ mang tính minh hoạ; số khung đêm mưa thật trong gói của tôi là 12, không phải 24.

Tập con 140 mẫu ở CP3 phục vụ phép chọn theo ngân sách và thống kê. Pipeline CP5 dùng toàn bộ 330 mẫu gen đã làm sạch cùng 407 mẫu sim đã thích nghi, tổng cộng 737 mẫu tổng hợp.

![Phễu lọc](../results/fig_cp3_funnel.png)

## 4. Thu hẹp khoảng cách Sim-to-Real

Trong 420 khung sim, tôi loại 9 khung chứa NaN/Inf và 4 khung có giá trị vượt biên, còn 407 khung. Từ log thật chưa gán nhãn, tỷ lệ mất tín hiệu ước lượng là 22,61%; khoảng cách L2 giữa trung bình sim và trung bình tín hiệu thật còn hoạt động là 9,4221.

| Cấu hình | Recall đêm mưa | Recall ban ngày | F1 ban ngày |
|---|---:|---:|---:|
| Chỉ dữ liệu thật | 48,33% | 96,11% | 96,65% |
| Thêm sim gốc đã loại lỗi render | 48,33% | 48,33% | 57,43% |
| DR quá rộng | 53,33% | 92,78% | 93,30% |
| Targeted DR | 96,67% | 92,78% | 92,52% |

Sim gốc có nhãn đúng nhưng thang đo và tâm phân phối lệch nhiều so với dữ liệu thật. Vì vậy, thêm sim không giúp phát hiện đêm mưa mà còn làm hỏng nhóm ban ngày. Targeted DR chuẩn hoá riêng từng kênh, đưa về thống kê thật và mô phỏng dropout, tăng Recall đêm mưa 48,34 điểm phần trăm so với sim gốc. DR quá rộng chỉ tăng 5 điểm: dropout 78% và jitter lớn đã xoá quá nhiều tín hiệu hữu ích.

Tôi tính mean/std của dữ liệu thật trên các phần tử chưa mất tín hiệu. Nếu đưa số 0 vào thống kê rồi lại áp dropout, phương sai sẽ bị thu hẹp thêm một lần. Dù Targeted DR cứu được nhóm hiếm, F1 ban ngày ở cấu hình CP4 vẫn giảm 4,13 điểm, nên chưa thể chọn cấu hình chỉ dựa vào Recall đêm mưa.

![So sánh DR](../results/fig_cp4_sim_dr.png)

## 5. Tỷ lệ trộn và ứng viên det-v2

Mọi phép trộn đều giữ tổng trọng số huấn luyện bằng 684. Với α = 0,30, dữ liệu thật nhận tổng trọng số 478,8 và dữ liệu tổng hợp nhận 205,2. Nhờ vậy, chênh lệch kết quả không đến từ việc tăng ngân sách học.

| α | Recall đêm mưa tại ngưỡng 0,5 | Recall ban ngày | F1 ban ngày | Hợp lệ |
|---:|---:|---:|---:|---|
| 0 | 48,33% | 96,11% | 96,65% | Có |
| 0,10 | 83,33% | 93,89% | 93,89% | Có |
| 0,20 | 95,00% | 93,89% | 93,63% | Có |
| 0,30 | 96,67% | 93,33% | 92,82% | Có |
| 0,45 | 98,33% | 91,11% | 91,36% | Không |
| 0,65 | 98,33% | 88,33% | 89,33% | Không |
| 0,85 | 100,00% | 80,56% | 83,09% | Không |

α* được chọn là 0,30. Sàn F1 ban ngày là 92,65%, tương ứng mức giảm tối đa 4 điểm phần trăm so với baseline. Các tỷ lệ 0,45; 0,65 và 0,85 bị loại. Tại α*, F1 ban ngày giảm 3,83 điểm và Recall giảm 2,78 điểm, vẫn trong giới hạn.

Trộn dữ liệu chưa lọc ở cùng α = 0,30 chỉ đạt Recall đêm mưa 48,33% và F1 ban ngày 69,49%. Oversample đêm mưa ×15 đạt lần lượt 61,67% và 94,74%. Quy trình lọc kết hợp Targeted DR đạt Recall đêm mưa 96,67% cùng F1 ban ngày 92,82%, cho thấy chất lượng dữ liệu bổ sung quan trọng hơn số lượt lặp.

**Hiệu chuẩn làm xuất hiện một đánh đổi cần kiểm tra lại.** Ngưỡng được chọn là 0,65, đưa FPR ban ngày xuống 4,44%, ECE của xác suất là 0,030171. Sau đổi ngưỡng, Recall đêm mưa còn 93,33%, precision đạt 100% và F1 đạt 96,55%. Tuy nhiên, Recall ban ngày còn 89,44%, precision 95,27% và F1 92,26%. So với baseline, Recall ban ngày giảm 6,67 điểm, F1 giảm 4,38 điểm: cả hai vượt giới hạn 4 điểm đã dùng khi chọn α.

Nguyên nhân là bước chọn α kiểm tra bảo vệ ở ngưỡng 0,5, còn bước chọn ngưỡng tối ưu F1 đêm mưa dưới ràng buộc FPR. Nó không kiểm tra lại đồng thời hai chỉ số bảo vệ ban ngày. Vì thế, tôi coi `candidate_v2.json` là ứng viên bàn giao để tiếp tục kiểm định, chưa phải quyết định phát hành. Cần chọn chung cặp (α, ngưỡng) dưới đầy đủ các ràng buộc trước khi đưa vào vận hành. Đổi ngưỡng cũng không tự làm ECE tốt lên, vì ECE đo trên xác suất dự đoán.

Đường chấm trên tập trộn ảnh sinh tăng từ 67,32% lên 97,39% khi α tăng tới 0,85. Chọn theo đường này sẽ bỏ qua việc F1 ban ngày trên dữ liệu thật giảm mạnh. Hơn nữa, một phần mẫu tổng hợp dùng đánh giá trong minh hoạ đã nằm trong nguồn huấn luyện, nên đây không phải tập kiểm tra độc lập để quyết định phát hành.

![Đường cong trộn](../results/fig_cp5_mixing.png)

| Lỗi | Vị trí | Hậu quả và cách sửa |
|---|---|---|
| B1 | `audit.optimism_gap` | Dấu bị ngược, che khuất mức tăng điểm do rò rỉ; sửa thành leaky trừ honest. |
| B2 | `label_trust.box_area` | Hai cạnh âm nhân thành diện tích dương; chặn từng chiều về 0 trước khi nhân. |
| B3 | `sim_adapt.channel_mean_std` | Gộp mọi kênh làm sai bước căn chỉnh miền; tính mean/std theo axis=0 và chặn std tối thiểu. |
| B4 | `mixing.expected_calibration_error` | Bin thưa có ảnh hưởng ngang bin đông; cộng sai số từng bin với trọng số số mẫu trên tổng mẫu. |

## 6. Đối chiếu dự đoán và bước tiếp theo

1. Dự đoán về rò rỉ đúng: Recall đêm mưa tăng từ 48,33% lên 95,45% khi chia theo khung, trong khi toàn bộ khung validation đều có cảnh trùng train.
2. Dự đoán về trộn bừa đúng một phần: F1 ban ngày giảm rõ từ 96,65% xuống 69,49%, nhưng Recall đêm mưa giữ nguyên 48,33%, thay vì giảm trong phép đo này.
3. Dự đoán về oversample đúng: 852 lượt danh nghĩa chỉ có ESS 215,27. Kết quả không tương đương bổ sung từng ấy mẫu mới độc lập.
4. Dự đoán về DR đúng: Targeted DR đạt Recall đêm mưa 96,67%, cao hơn nhiều mức 53,33% của DR quá rộng.
5. Dự đoán về nguy cơ quên nhóm cũ đúng, nhưng dữ liệu cho thấy cả Recall cũng báo động mạnh: tại α = 0,85, Recall ban ngày còn 80,56%, F1 còn 83,09%. Trường hợp này không cần đợi precision mới phát hiện được sự cố.

Ở Day 28, tôi sẽ kiểm định chung tỷ lệ trộn và ngưỡng dưới ràng buộc Recall, F1 và FPR ban ngày; sau đó đánh giá trên các cảnh thật mới chưa tham gia chọn tham số. Việc phát lại log cần bao gồm mưa nặng, che khuất, người đi sát xe đạp và mất tín hiệu liên tiếp. Đơn vị chia tập và tính khoảng tin cậy nên là cảnh, tránh coi các khung gần nhau là các quan sát độc lập. Trước phát hành còn cần kiểm thử vòng kín về bỏ sót vật cản, phanh nhầm và phương án quay lại v1 nếu vượt ngưỡng vận hành.

## 7. Kiểm chứng và thử thách mở

Toàn bộ 25 test công khai đã qua. Bộ chấm public đạt 70/70, không có vi phạm hash tệp đóng băng. Riêng `build_v2_recipe` dùng dữ liệu đã lọc, cân bằng trọng số lớp tổng hợp, quét α và ngưỡng trên validation thật, đồng thời thử nhiệt độ xác suất để giảm sai số hiệu chuẩn. Mọi lựa chọn đều được tính từ đầu vào, không gắn kết quả theo MSHV.

Preview P1 đạt F1 đêm mưa khoảng 94%, F1 ban ngày khoảng 96%, ECE 0,044; P2 đạt tương ứng khoảng 94%, 96% và 0,036. Đây là đánh giá trên validation công khai, chưa chứng minh khả năng tổng quát trên test ẩn. Chưa có Release Pack E1–E5 trong repo để xác nhận 15 điểm thử thách mở chính thức. Kết quả của hàm thử thách mở cũng tách biệt với ứng viên do pipeline `run.py all` xuất ra.

Phần mở rộng, cách chạy và kết quả được trình bày trong [STRETCH.md](STRETCH.md).
