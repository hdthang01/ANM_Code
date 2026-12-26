# Hướng dẫn demo trước và sau tinh chỉnh

## 1. Mở notebook

1. Truy cập https://colab.research.google.com/.
2. Chọn **File → Upload notebook** (Tệp → Tải sổ tay lên).
3. Chọn `Demo_SoSanh_EMBER2018.ipynb` trong thư mục này.
4. Nếu cần chọn phần cứng: **Runtime → Change runtime type → CPU**. Không cần GPU.

Chỉ cần tải lên **một file notebook**. Các mẫu nhỏ đã được nhúng bên trong; không cần tải lên `ember2018_demo_samples.npz` hay bộ vector nhiều GB.

## 2. Kiểm tra Drive

Notebook dự kiến đọc:

```text
MyDrive/
├── ANM_EMBER_GPU/
│   ├── results.json
│   └── models/
│       └── ember2018_v2__default__seed0.txt
└── ember2018_v2-tuned-0-a4507654a467e5be.zip
```

Giữ nguyên ZIP tinh chỉnh, không cần giải nén trên Drive. Notebook tự đọc `model.txt` và `progress.json` bên trong. Nếu đường dẫn khác, sửa hai trường `DRIVE_DIR` và `TUNED_ZIP` trong ô 2.

Trong bản tải xuống có một thư mục `ANM_EMBER_GPU` cũ nằm lồng bên trong. Notebook kiểm tra điểm dự đoán trước khi chọn mô hình, tránh lấy nhầm bản cũ. Nếu bị báo không khớp, không bỏ kiểm tra: cần đúng mô hình và `results.json` của lượt mới ngày 25/12.

## 3. Chạy lần lượt

### Ô 1 — Cài thư viện, kết nối Drive

Nhấn nút ▶ bên trái ô 1. Đăng nhập đúng tài khoản chứa hai file/thư mục nói trên và cấp quyền kết nối Drive. Đợi ô chạy xong.

### Ô 2 — Nạp và kiểm tra hai mô hình

Giữ nguyên đường dẫn nếu Drive đúng như ảnh đã cung cấp. Nhấn ▶. Ô này:

- Đọc mô hình trước tinh chỉnh: 100 cây, 2.381 đặc trưng.
- Đọc checkpoint sau tinh chỉnh: phải đủ 1.000 cây, 2.381 đặc trưng.
- Tính lại điểm trên 94 mẫu nhúng và đối chiếu điểm của lượt chạy đã lưu.
- Đối chiếu ngưỡng trong `results.json` với ngưỡng của bộ kết quả mới.

Chỉ khi hiện **ĐÃ KIỂM TRA** mới tiếp tục. Notebook không huấn luyện lại và không ghi đè file trên Drive. Các file mô hình được giải nén vào vùng tạm của phiên Colab.

### Ô 3 — Demo mẫu trước bỏ sót, sau phát hiện đúng

Giữ `CHI_SO_GOC = -1`, nhấn ▶. Notebook tìm trường hợp phù hợp bằng điểm vừa tính trực tiếp. Với mô hình đúng phiên bản, mẫu đầu tiên dự kiến có chỉ số gốc **8**, nhãn thật **mã độc**.

Màn hình hiển thị hai cột điểm/ngưỡng và kết quả:

- Trước tinh chỉnh: điểm dưới ngưỡng → không cảnh báo → bỏ sót.
- Sau tinh chỉnh: điểm đạt ngưỡng → cảnh báo → phát hiện đúng.

Để thử mẫu khác, nhập một chỉ số trong danh sách mà ô in ra rồi chạy lại. Bộ nhỏ có cả mẫu bình thường và trường hợp sau tinh chỉnh dự đoán kém hơn để tránh ngụ ý mọi mẫu đều được cải thiện. Bộ này được chọn để minh họa, không dùng tính lại độ chính xác toàn tập.

### Ô 4 — Chuẩn bị đọc EXE

Chạy một lần. Bộ đọc tạo vector EMBER2018 v2 gồm 2.381 số. Không dùng bộ 2.351 chiều của demo EMBER2017 cũ.

### Ô 5 — Chọn EXE và nhãn tham chiếu

Trước khi chạy, chọn `NHAN_THAM_CHIEU`:

- **Chưa biết**: chỉ hiển thị cảnh báo/không cảnh báo, chưa đối chiếu đúng/sai.
- **Lành tính (0)**: dùng khi bạn có nhãn lành tính cho file; không cảnh báo là nhận đúng theo nhãn, cảnh báo là báo nhầm.
- **Mã độc (1)**: dùng khi bạn có nhãn mã độc cho file; cảnh báo là phát hiện đúng theo nhãn, không cảnh báo là bỏ sót.

Nhãn do bạn cung cấp chỉ dùng đối chiếu, không làm thay đổi điểm hay ngưỡng. Không lấy kết quả dự đoán để tự gán nhãn tham chiếu.

Nếu Colab đang mở bản cũ, thay toàn bộ mã ô 5 bằng nội dung `O_5_Quet_EXE_Nhap_nhan.py`. Không cần tải lại mô hình nếu các ô 1–4 đã chạy trong phiên hiện tại.

Nhấn ▶, chọn **một file `.exe` tối đa 32 MiB** được phép tải lên Colab. Hệ thống đọc file, tạo một vector và chấm bằng cả hai mô hình. File không bị khởi chạy. Bản tải lên trong thư mục tạm được dọn sau khi xử lý.

Muốn quét file khác, chạy lại ô 5. Không cần chạy lại các ô trước nếu phiên Colab còn kết nối.

## 4. Cách giải thích kết quả

Mẫu EMBER có nhãn thật, nên có thể nói mô hình bỏ sót hay nhận đúng. EXE tự chọn có thể nhập nhãn tham chiếu. Khi đó đúng/sai được tính theo nhãn bạn cung cấp; chương trình không tự xác minh nhãn này. Nếu chọn **Chưa biết**, chỉ nói **cảnh báo/không cảnh báo**.

Hai mô hình dùng ngưỡng riêng tại mức FPR 0,1% trên tập kiểm thử gốc. Ngưỡng sau cao hơn không có nghĩa mô hình kém hơn. Không diễn giải điểm thành xác suất chính xác; không cảnh báo không chứng minh file an toàn.

LIEF 0.17.6 có thể đọc một số trường khác LIEF cũ dùng tạo EMBER2018. Bố cục vector được kiểm tra với mã EMBER gốc, nhưng việc quét EXE mới không phải tái lập tuyệt đối bộ trích đặc trưng lịch sử.

## 5. Phạm vi đã kiểm tra trước khi bàn giao

- Notebook hợp lệ về cấu trúc và cú pháp Python.
- Mô hình mặc định thật trên máy dự đoán khớp chính xác điểm float32 đã lưu cho 94 mẫu.
- Bộ đọc chạy trên một EXE hợp lệ, tạo vector hữu hạn 2.381 chiều và mô hình mặc định chấm được.
- Vector hóa khớp mã EMBER tại commit `d97a0b523de02f3fe5ea6089d080abacab6ee931` trên cùng bản ghi đặc trưng thử nghiệm.
- File lỗi/không đúng định dạng bị từ chối.
- Chưa chạy toàn bộ trên tài khoản Colab/Drive của người dùng; checkpoint tinh chỉnh chưa có bản cục bộ. Ô 2 thực hiện kiểm tra mô hình này khi kết nối Drive, không dùng kết quả lưu sẵn thay cho dự đoán.
