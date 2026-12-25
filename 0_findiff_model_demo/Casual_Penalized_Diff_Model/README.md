# Causal-Penalized TabDDPM với B_cutoff_v1

Bản triển khai độc lập dựa trên *Beyond Distributional Fidelity: Causal-Penalized Diffusion for Synthetic Tabular Data* (2610.11407v1), Algorithm 1 trang 5–6, mục 5.1 và phụ lục A.3 trang 15–17. Thí nghiệm dùng dữ liệu bán tổng hợp. Mục tiêu là so sánh hai cách huấn luyện trên cùng dữ liệu và cùng seed. Không có kết quả đo sẵn.

## 1. Chuẩn bị một lần trên Windows

Mở PowerShell trong VS Code. Dùng Python 3.13 64-bit và GPU NVIDIA. Tất cả lệnh dưới đây chạy từ cùng thư mục.

```powershell
cd C:\Users\UEL\Documents\study-source-code\0_findiff_model_demo\Casual_Penalized_Diff_Model
py -3.13 -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m pip check
.\.venv\Scripts\python.exe -m unittest -v test_model
```

Chỉ tiếp tục khi cài đặt thành công và kiểm thử báo OK. Lần chạy đầu cần Internet để thư viện CausalPFN lấy trọng số mặc định vdblm/causalpfn từ Hugging Face vào `.pfn`. Dữ liệu Parquet được xử lý tại máy. Không cần chạy các file Python riêng lẻ.

## 2. Chạy thử trước

```powershell
.\.venv\Scripts\python.exe train.py --profile quick --scenario linear_m2 --device cuda
```

Quick vẫn chạy CausalPFN và cả hai mô hình. Mỗi mô hình dùng 100 cập nhật, batch 256, 32 bước khuếch tán. Mô hình causal có hai lần phạt, mỗi lần hai bảng. Đánh giá trên hai bảng, 128 mẫu hậu nghiệm. Kiểm tra thư mục `outputs/quick_cuda_cap1/linear_m2` và các bảng CSV ở thư mục cha. Không dùng quick để báo cáo kết quả của cấu hình paper.

## 3. Chạy cấu hình nghiên cứu

Chọn **một** trong ba lệnh. Chạy lần lượt cũng được vì cùng cấu hình sẽ dùng lại checkpoint.

```powershell
# Một kịch bản tương ứng Hình 2
.\.venv\Scripts\python.exe train.py --profile paper --scenario linear_m2

# Ba kịch bản tương ứng Bảng 1
.\.venv\Scripts\python.exe train.py --profile paper --scenario main

# Bảy kịch bản của Bảng 5, bao gồm ba kịch bản chính
.\.venv\Scripts\python.exe train.py --profile paper --scenario all
```

Mặc định dùng CUDA. Thêm `--device cpu` nếu muốn dùng CPU. Có thể xem tiến độ trong Terminal. Cấu hình all cần 14 lần huấn luyện, mỗi lần 20.000 bước. Riêng 7 mô hình causal cần sinh tổng cộng 7.000 bảng để tính phạt, mỗi bảng đi qua 1.000 bước ngược. Thời gian chạy có thể rất dài. Không suy ra thời gian toàn bộ từ giai đoạn warm-up.

**Tiếp tục sau gián đoạn.** Chạy lại chính lệnh trước. Chương trình lưu model, optimizer, baseline và bước gần nhất sau mỗi 500 bước và sau mỗi lần phạt. Nếu gián đoạn lúc đánh giá, phần đánh giá của mô hình đó chạy lại. Mô hình đã có summary.json sẽ bỏ qua đánh giá. Nếu thay đổi mã hoặc muốn chạy mới hoàn toàn, đổi tên thư mục kết quả cũ trước. Chỉ dùng checkpoint do bạn tạo. Khi đổi --cap, kết quả được tách thư mục.

## 4. Dữ liệu và giả định

`experiment.py` đọc đúng mẫu đường dẫn sau, tính từ thư mục chứa mã.

```text
B_cutoff_v1-20261225T083728Z-1-002/B_cutoff_v1/*/candidate/*/*/B_train.parquet
```

Chỉ dùng 172 tệp B_train. Bỏ dòng thiếu hoặc không hữu hạn, giữ một dòng hợp lệ đầu tiên cho mỗi loan_id theo thứ tự tệp. Chọn ngẫu nhiên 2.000 khoản vay không hoàn lại với seed 42. Không dùng A_train hay các tập test. Bảng tham chiếu chính là bảng huấn luyện. Việc đánh giá so sánh dữ liệu sinh với bảng này, không kiểm tra dự báo ngoài mẫu.

- X1–X3 là fico, dti, ltv. Khi tính Y, ba cột này được chuẩn hóa z. Dữ liệu xuất giữ đơn vị gốc.
- X4–X25 là các biến chuẩn độc lập mô phỏng. C1–C5 ban đầu có ba mức đồng xác suất. Hệ số từng mức được lấy một lần từ N(0, 0.5²). W là Bernoulli(0.5), nhiễu Y là N(0, 1). Đây là lựa chọn bổ sung để dùng dữ liệu vay với cấu trúc của bài báo.
- Trong mô hình dị biệt, G thay C1 quan sát. C1 cũ chỉ góp vào Y. Tác động bằng 3 khi G=1 và 0,1 khi G=0, nên ATE quần thể là 1,55.
- Các cột Y_sim và W_sim hoàn toàn mô phỏng. Kết quả không ước lượng tác động thực tế lên vỡ nợ. Dữ liệu sinh chưa được kiểm tra riêng tư hay ràng buộc nghiệp vụ.

| Kịch bản | Hàm nền | ATE thật |
|---|---|---:|
| linear_m2, linear_1 | βᵀX theo A.3.1 | −2 và 1 |
| sin_1, sin_5 | sin(X1) + 0,5 X2 + 0,3 X3 | 1 và 5 |
| quad_1, quad_5 | βᵀX + 0,5 X1² | 1 và 5 |
| heterogeneous | Hàm sin và tác động tùy G | 1,55 |

Ba kịch bản chính là linear_m2, quad_1 và heterogeneous. Chọn quad_1 cho hàng nonlinear vì các số đo của hàng này ở Bảng 1 khớp với quadratic ở Bảng 5.

## 5. Đối chiếu cách huấn luyện

| Thành phần | Cấu hình paper |
|---|---|
| Huấn luyện | Seed gốc 0, 20.000 cập nhật, batch 2.000 lấy có hoàn lại |
| Mạng | Embedding thời gian 128, hai lớp 256, ReLU, không dropout |
| Khuếch tán | Gaussian cho 26 cột số kể cả Y, multinomial cho 5 cột phân loại và W, 1.000 bước |
| Tối ưu | AdamW, LR ban đầu 0,0003 giảm tuyến tính, weight decay 0 |
| Phạt sau warm-up | Bước 10.100 đến 20.000, cách 100 bước, 10 bảng × 2.000 dòng |
| Hệ số | λ = 1, ρ = 0,2, baseline ban đầu bằng 0 |
| Đánh giá | 20 bảng × 3.000 dòng mỗi phương pháp, cùng seed 10000–10019 |

Đọc theo thứ tự `train.main` → `experiment.reference` → `diffusion.TabDDPM.loss` → `train.penalize` → `report.evaluate`. Mỗi bước đặt seed theo chỉ số bước để hai mô hình nhận cùng minibatch và nhiễu. Khi phạt, hàm sample lưu quỹ đạo không có gradient. Hàm score_backward tính lại log xác suất theo cụm 8 bước với tham số chưa cập nhật. Cách này giảm bộ nhớ đồ thị gradient. Khoảng cách W1 trừ baseline được coi là hằng số. Gradient bổ sung bị chặn theo chuẩn gradient sinh trước khi AdamW cập nhật.

**Chi tiết triển khai do người viết chọn.** Algorithm 1 nêu κ nhưng A.3.2 không cho giá trị cụ thể, nên mặc định dùng `--cap 1`. Áp dụng biến đổi phân vị và lịch cosine như A.1.1, dự đoán nhiễu Gaussian, giới hạn giá trị sạch trong ±5,2 và dùng phương sai β ở cả bước cuối để có log mật độ. Dùng 8.000 mẫu hậu nghiệm theo A.1.1 và dãy seed đánh giá từ A.4.1. A.3.2 không quy định đầy đủ những lựa chọn này.

`experiment.Posterior` dùng [CausalPFN](https://github.com/layer6ai-labs/CausalPFN), ghim [phiên bản 0.1.5](https://pypi.org/project/causalpfn/0.1.5/). Để giữ từng mẫu ATE, mã gọi hàm nội bộ _predict_cepo và lấy trung bình Y(1) trừ trung bình Y(0) theo từng lượt lấy mẫu như cách CATEEstimator tính khoảng cho ATE. Mỗi bảng có một lần fit riêng, dùng chung trọng số. Đây là cách triển khai lại vì bài không cung cấp mã gọi cụ thể. Không tự đổi sang bootstrap nếu CausalPFN lỗi.

## 6. Đọc kết quả

Trong `outputs/paper_cuda_cap1/`, mở các file sau. Chỉ những kịch bản đã hoàn thành mới có trong bảng tổng hợp.

- **table1.csv** gồm W1 trung bình của 25 biến số, Jensen–Shannon trung bình của 5 biến phân loại, TVD của W, W1 của Y, chuẩn Frobenius chênh lệch ma trận tương quan Pearson trên 32 cột mã số, W1 hậu nghiệm, khoảng cách trung bình hậu nghiệm và RMSE của ATE. Dùng log tự nhiên cho JS. Các cột _sd là độ lệch chuẩn mẫu giữa các bảng.
- **table5.csv** gồm ATE thật, trung bình và độ lệch chuẩn các ước lượng ATE, MAE, RMSE so với ATE thật và W1 hậu nghiệm trung bình. Điểm ước lượng mỗi bảng là trung bình hậu nghiệm.
- **linear_m2/figure2.png** đặt hai mô hình cạnh nhau. Màu xanh là hậu nghiệm tham chiếu, màu cam gộp các hậu nghiệm tổng hợp với trọng số bằng nhau, nét đứt là ATE thật. Mỗi kịch bản có biểu đồ riêng.
- Trong từng kịch bản, xem config.json và reference_posterior.npy. Hai thư mục TabDDPM và Causal-TabDDPM chứa train.csv, checkpoint.pt, metrics.csv, posterior.npy, summary.json và các bảng synthetic_*.csv.

Đây là bản thích nghi phần thí nghiệm mô phỏng với B_train. Không tái lập các thí nghiệm riêng trên IHDP, IST hay phần khảo sát CTGAN/TVAE. Không kỳ vọng khớp số trong PDF hoặc mô hình có phạt luôn thắng.
