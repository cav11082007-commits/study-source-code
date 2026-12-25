# TabMosaic trên B_cutoff_v1

Bản triển khai độc lập phục vụ học tập theo [TabMosaic: Unified In-Context Diffusion for Tabular Generative Tasks](./2610.15699v1.pdf), Kim, Hong và Park, bản v1. Mở **run.py** để bắt đầu. Không cần chạy từng module.

Khác với mô hình ước lượng ATE, TabMosaic học cách sinh một tập ô bất kỳ. Lúc học, mã tự tạo bảng bằng prior đồ thị của TabICL. Lúc suy luận, mô hình đọc dữ liệu vay làm ngữ cảnh, không tối ưu tham số trên dữ liệu vay. Bản này không kèm trọng số đã huấn luyện hay số đo thực nghiệm.

## 1. Cài đặt trên Windows

Dùng PowerShell, Python 3.13 x64 và GPU NVIDIA. Môi trường mới nằm trong TabMosanic. Gói CUDA có thể tải nhiều GB.

```powershell
cd C:\Users\UEL\Documents\study-source-code\0_findiff_model_demo\TabMosanic
py -3.13 -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m pip check
.\.venv\Scripts\python.exe -m unittest -v test_model
```

Các kiểm thử dùng bảng giả để kiểm tra prior, gradient, bộ nhớ attention, biến đổi phân vị và việc giữ nguyên ô quan sát. Kiểm thử chưa chạy trên máy này trong lần tạo mã. Nếu báo lỗi, xem traceback trước khi chạy dài.

## 2. Chọn cấu hình và chạy

**Chạy thử toàn bộ bằng RTX 4060**

```powershell
.\.venv\Scripts\python.exe run.py --profile quick --task all --device cuda
```

Quick chạy cả 2 giai đoạn và 3 nhiệm vụ bằng 1 seed. Chỉ dùng để kiểm tra luồng. Mạng mới học 12 lần cập nhật nên bảng sinh có thể rất kém hoặc chỉ có một lớp. Khi đó utility có thể là NA.

**Học trên cấu hình nhỏ hơn bài báo**

```powershell
.\.venv\Scripts\python.exe run.py --profile local --task all
```

Có thể chia nhỏ thành từng lệnh bên dưới. Lệnh train chỉ dùng bảng mô phỏng. Các lệnh sau cần checkpoint Stage 2 hoàn chỉnh của cùng profile.

```powershell
.\.venv\Scripts\python.exe run.py --profile local --task train
.\.venv\Scripts\python.exe run.py --profile local --task generate
.\.venv\Scripts\python.exe run.py --profile local --task conditional
.\.venv\Scripts\python.exe run.py --profile local --task impute
.\.venv\Scripts\python.exe run.py --profile local --task scenarios
```

`all` gồm huấn luyện, sinh mới, sinh theo nhãn và điền thiếu. `scenarios` là thí nghiệm bổ sung trên tập test, chạy riêng. Đổi local thành quick để thử các lệnh trên checkpoint nhỏ. Thêm `--device cpu` nếu không có CUDA. Giảm `--batch 16` nếu thiếu VRAM lúc suy luận. Tham số batch này điều khiển số dòng truy vấn, không thay đổi batch huấn luyện. Muốn dùng tối đa 4.096 dòng mỗi tập và nhãn trả hết nợ, thêm `--limit 4096 --label payoff_event`. Giá trị 0 dùng toàn bộ dòng và có thể rất chậm.

**Chạy tiếp** bằng chính lệnh train hoặc all cũ. Mã lưu mô hình và trạng thái hai optimizer sau mỗi 50 bước ở local, 5 bước ở paper và cuối từng stage. Quick chỉ lưu cuối từng stage. Chạy lại với checkpoint hoàn chỉnh sẽ bỏ qua bước học đã xong. Hãy lưu riêng thư mục kết quả trước khi đổi code hoặc muốn huấn luyện lại từ đầu. Lệnh đánh giá cùng tham số ghi đè các CSV tương ứng.

## 3. Đối chiếu với Phụ lục E, Bảng 2

| Cấu hình | quick | local | paper |
|---|---:|---:|---:|
| Khối / chiều rộng / heads | 2 / 48 / 4 | 4 / 96 / 4 | 12 / 384 / 8 |
| Cập nhật Stage 1 | 8 | 2.000 | 125.000 |
| Cập nhật Stage 2 | 4 | 400 | 10.000 |
| Bảng mỗi cập nhật | 1 | 4 | 256 |
| Số dòng Stage 1 | 96 | 96 | 1.024 |
| Số dòng Stage 2 | 96–192 | 96–192 | 400–10.240 |
| Số đặc trưng | 4–12 | 4–12 | 1–100 rồi 4–200 |
| Số dòng vay tối đa mỗi split mặc định | 256 | 2.048 | toàn bộ |
| Seed đánh giá | 1 | 3 | 3 |

Cấu hình paper giữ lịch 32 triệu bảng ở Stage 1 và 2,56 triệu bảng ở Stage 2. Tác giả dùng 8 GPU. Bản này tích lũy gradient tuần tự trên **một thiết bị**. Không khuyến nghị chạy paper trên RTX 4060 8 GB vì có thể hết bộ nhớ khi bảng lớn và tổng thời gian rất dài. Lệnh tương ứng trên phần cứng phù hợp là `python run.py --profile paper --task train` trong môi trường đã cài.

- **prior.py** dùng [TabICL 2.2.1](https://pypi.org/project/tabicl/2.2.1/) qua API nội bộ cho đồ thị 2–32 nút và lọc bảng. Một nửa nhãn là số. Nhãn phân loại lấy cùng cách lấy số mức như đặc trưng, tối đa 200. Chuẩn hóa phân vị riêng từng cột số bằng các ô ngữ cảnh quan sát được.
- **model.py** triển khai attention theo hàng và cột, không có vị trí cột. Ô truy vấn chỉ đọc các hàng ngữ cảnh trong attention theo cột. Ba trạng thái là đích, quan sát và thiếu trong ngữ cảnh. Mã dùng EDM với σ từ 0,002 tới 80, ρ=7 và [GIDD](https://github.com/dvruette/gidd) với xác suất trộn đều 0,1, γ=1. Bước cuối trả về mức nhiễu 0. Ngữ cảnh được lưu dưới dạng key/value để dùng lại khi suy luận.
- **train.py** dùng Muon cho ma trận trong các khối, AdamW cho embedding, đầu vào, đầu ra và tham số còn lại ở 0,2 lần LR. LR đỉnh 0,0008 rồi 0,0001, warm-up 1% và 2%, cosine đến 1e-7, gradient clipping 10, bf16 trên CUDA. Stage 2 tiếp nhận trọng số Stage 1, tăng tỷ lệ thiếu tối đa lên 20% trong 1/4 số bước đầu, dùng MCAR/MAR/MNAR. Tại mỗi bảng, bốn bản nhiễu độc lập dùng cùng thời điểm và cùng mặt nạ. Hàm loss lấy trung bình trên ô đích.
- **loans.py** đọc 172 tệp B_train và 172 B_test_main từ B_cutoff_v1-20261225T083728Z-1-002. Đơn vị là khoản vay theo quý. Mỗi cặp loan_id, quarter được giữ một lần. Cặp đã có trong train bị loại khỏi test. Cùng một khoản vay vẫn có thể xuất hiện ở các quý khác nhau. Không dùng loan_id làm đặc trưng.
- **run.py** triển khai Algorithm 1. Bảy biến số là fico, dti, ltv, unemp_l1, hpi_g4_l1, mort_rate_l1 và elapsed_quarters. Biến phân loại là state và nhãn default_event hoặc payoff_event. Chọn nhãn là quyết định áp dụng cho dữ liệu này, không phải nhiệm vụ nhân quả. Các dòng mô phỏng độc lập có điều kiện trên ngữ cảnh, không tạo lịch sử nhiều quý nhất quán cho từng khoản vay.

## 4. Đánh giá và đọc kết quả

Trong `outputs/quick/all_default_event_n256_local/` sau lần chạy thử, mở **summary.csv** trước. Thư mục cuối mang tên nhiệm vụ, nhãn, giới hạn dòng và cách chấm. Các checkpoint stage1.pt, stage2.pt và log loss_stage1.csv, loss_stage2.csv nằm ngay trong thư mục profile.

| File | Nội dung |
|---|---|
| metrics.csv, summary.csv | Theo seed và trung bình những giá trị tính được |
| generate_seed0.csv | Sinh toàn bộ ô với số hàng bằng tập train đã chọn |
| conditional_seed0.csv | Giữ nhãn train, sinh các đặc trưng còn lại |
| impute_seed0.csv | Điền thiếu trên train, gồm cả thiếu tự nhiên |
| injected_seed0.npy | Các ô bị che có chủ đích để chấm điểm |
| training.png, errors.png | Loss hai stage và sai số theo tác vụ |
| config.json | Cấu hình chạy và kích thước tập thực tế |

**Sinh mới và sinh theo nhãn.** Local và paper chạy 128 bước số tất định, một quỹ đạo, phân loại lấy mẫu ở nhiệt độ 1. Quick chạy 8 bước. Dùng tối đa 8.192 dòng ngữ cảnh. Utility là tỷ số ROC-AUC của bộ dự đoán học trên dữ liệu sinh so với học trên dữ liệu thật, cả hai cùng chấm trên test thật. Label agreement kiểm tra có giữ nguyên nhãn yêu cầu. Label consistency so sánh độ chính xác trên bảng sinh với trên test của mô hình học từ train thật. NA biểu thị không đủ lớp hoặc mẫu để tính, không phải 0.

**Điền thiếu.** Che ngẫu nhiên 30% ô đặc trưng quan sát được của train, giữ nguyên nhãn, đưa bảng đã che vào ngữ cảnh. Chỉ chấm ô bị che bằng RMSE đã chia khoảng biến thiên và tỷ lệ phân loại sai. Giá trị thấp hơn tốt hơn. Local và paper bắt đầu tại t=0,5, dùng 16 bước ancestral, 8 quỹ đạo rồi lấy trung bình hoặc bỏ phiếu. Quick dùng 4 bước và 2 quỹ đạo.

**Bảng 1 và 8.** Chạy `--task scenarios` để có target_sets.csv và table1.csv trong thư mục scenarios tương ứng. Ngữ cảnh là train, chỉ che trên test. Gồm MCAR 10%, 30%, 50%, 70%, MAR và MNAR dùng hàm logistic, che 1, 2 hoặc 4 cột. relative_error dưới 1 nghĩa là tốt hơn mean/mode. Không chia khi sai số chuẩn bằng 0.

## 5. Phạm vi tái lập

Mặc định dùng ExtraTrees để chấm nhanh. Nếu cần ba bộ dự đoán như Phụ lục G, cài thêm và chạy với `--scoring paper`. TabPFN có thể yêu cầu mạng, quyền tải trọng số hoặc chấp nhận điều khoản, tùy phiên bản. Cấu hình chấm độc lập với cấu hình huấn luyện.

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-scoring.txt
.\.venv\Scripts\python.exe run.py --profile local --task generate --scoring paper
```

Ba bộ dự đoán là LightGBM, CatBoost, TabPFN. Mã chọn ROC-AUC cho dữ liệu vay. Các chỉ số hình học α-precision, β-recall, authenticity được tính gần đúng trong không gian đầu vào chuẩn hóa, tối đa 8.192 dòng, mã hóa state bằng chỉ số. W1 dùng thang min–max, TV dùng tần suất lớp. Chênh lệch tương quan là trung bình tuyệt đối trên các cặp cột. Kiểm tra cả tỷ lệ nhãn hiếm trước khi diễn giải. Các chỉ số này không chứng minh an toàn riêng tư. Bảng điền thiếu giữ nguyên nhiều giá trị thực.

Thí nghiệm này dùng một bộ dữ liệu vay thay cho 48 bảng TabArena. Không suy ra thứ hạng Elo, không chạy 20 đối thủ, không tái tạo chính xác trọng số hoặc số liệu của tác giả. Các lựa chọn bổ sung gồm cách mã hóa thời gian, giới hạn batch truy vấn, cách triển khai mặt nạ phụ thuộc giá trị, tiền xử lý khi chấm và cách tích lũy gradient. Xem PDF đính kèm ở trang 4–6 và 15–19 để đối chiếu.
