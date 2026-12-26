# Tái lập và mở rộng thực nghiệm EMBER

Notebook huấn luyện LightGBM, kết quả thực nghiệm trên CPU/GPU và demo so sánh trước/sau tinh chỉnh.

## Chạy notebook trên Colab

| Nội dung | Notebook |
| --- | --- |
| Huấn luyện và đánh giá trên CPU | [Mở Colab](https://colab.research.google.com/github/hdthang01/ANM_Code/blob/main/ANM_Code.ipynb) |
| Huấn luyện trên GPU T4 | [Mở Colab](https://colab.research.google.com/github/hdthang01/ANM_Code/blob/main/ANM_Code_Colab_GPU.ipynb) |
| Demo EMBER2018 trước/sau tinh chỉnh và quét EXE | [Mở Colab](https://colab.research.google.com/github/hdthang01/ANM_Code/blob/main/Demo_EMBER/Demo_SoSanh_EMBER2018.ipynb) |
| Demo EMBER2017 đã có trước đây | [Mở Colab](https://colab.research.google.com/github/hdthang01/ANM_Code/blob/main/Quet_EXE_Colab.ipynb) |

Demo EMBER2018 chạy bằng CPU, nạp hai mô hình đã huấn luyện từ Google Drive. Xem [hướng dẫn từng bước](Demo_EMBER/Huong_dan_SoSanh_EMBER2018.md). Notebook đã nhúng tập vector nhỏ để minh họa, không cần tải toàn bộ bộ dữ liệu.

## Các thư mục kết quả

- `ANM_EMBER/`: kết quả thực nghiệm CPU.
- `ANM_EMBER_GPU/`: kết quả thực nghiệm GPU T4, dùng bản ở cấp ngoài của thư mục tải xuống.
- Trong mỗi thư mục: `results.json` lưu chỉ số, `times.json` lưu thời gian, `env.json` và `requirements_colab.txt` ghi môi trường thực nghiệm.
- `models/` chứa các mô hình đã được lưu thành file trong bản dữ liệu cung cấp. `preds/` chứa điểm dự đoán, `figs/` chứa biểu đồ.
- `Demo_EMBER/` chứa notebook so sánh, vector mẫu EMBER2018, bộ trích đặc trưng và ô quét EXE cho phép nhập nhãn tham chiếu.
- `demo/` chứa 228 vector EMBER2017 phục vụ demo cũ.

Các kết quả lưu giữ cả thí nghiệm lịch sử, bao gồm thử nghiệm cấu trúc và mô phỏng trên CPU. Trong slide báo cáo mới, **Mở rộng 2 là tinh chỉnh trên EMBER2018**. Tên mục ở notebook lịch sử có thể khác cách tổ chức slide.

## Mô hình tinh chỉnh và dữ liệu lớn

Repo không có checkpoint mô hình tinh chỉnh EMBER2018. Demo cần file `ember2018_v2-tuned-0-a4507654a467e5be.zip` trên Drive và mô hình mặc định tương ứng. File điểm dự đoán trong `preds/` không thay thế được mô hình. Sửa `DRIVE_DIR` và `TUNED_ZIP` theo vị trí file trên Drive của bạn.

Không đưa bộ vector `.dat` nhiều GB, EXE, ZIP tải xuống, thư mục GPU cũ lồng bên trong, cache, log debug hay script chỉnh slide tạm vào Git. Notebook mới thêm đã được xóa đầu ra của các lần chạy, mã nguồn vẫn giữ nguyên.

## Diễn giải kết quả demo

Điểm đạt hoặc vượt ngưỡng thì phát cảnh báo. Nhãn tham chiếu chỉ dùng đối chiếu sau dự đoán. Mẫu trước sai/sau đúng được chọn để minh họa, không đại diện cho hiệu quả toàn tập kiểm thử. Quét EXE chỉ đọc đặc trưng, không chạy file.
