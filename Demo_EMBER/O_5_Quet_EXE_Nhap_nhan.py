#@title 5. Chọn một EXE và chấm điểm bằng cả hai mô hình

NHAN_THAM_CHIEU = "Chưa biết" #@param ["Chưa biết", "Lành tính (0)", "Mã độc (1)"]
# Nhãn chỉ dùng đối chiếu; không tham gia trích đặc trưng hay dự đoán.
label_options = {"Chưa biết": None, "Lành tính (0)": 0, "Mã độc (1)": 1}
if NHAN_THAM_CHIEU not in label_options:
    raise ValueError('Chọn nhãn: Chưa biết, Lành tính (0) hoặc Mã độc (1).')
reference_label = label_options[NHAN_THAM_CHIEU]

if not globals().get('READY',False):
    raise RuntimeError('Chạy ô 1–2 trước.')
if 'vector_v2' not in globals():
    raise RuntimeError('Chạy ô 4 trước.')
from google.colab import files
def scan_one_exe():
    with tempfile.TemporaryDirectory(prefix='ember-exe-') as temp:
        uploaded = files.upload(target_dir=temp)
        try:
            if not uploaded:
                print('Đã hủy chọn file.'); return
            if len(uploaded) != 1:
                print('Chỉ chọn một EXE mỗi lần. Chạy lại ô 5.'); return
            filename = next(iter(uploaded))
            data = uploaded[filename]
            started = time.monotonic()
            record = read_exe(Path(filename).name,data)
            x = vector_v2(record)
            scores = predict_pair(x)[0]
            if reference_label is None:
                label_note = 'Chưa có nhãn tham chiếu: không kết luận mô hình nào đúng/sai.'
            else:
                label_note = ('Nhãn tham chiếu do bạn cung cấp: ' + NHAN_THAM_CHIEU
                              + '. Đúng/sai trong bảng là đối chiếu theo nhãn này, không phải xác minh độc lập.')
            comparison(Path(filename).name, scores, label=reference_label,
                       note=label_note + ' Nhãn không đưa vào mô hình. File không được chạy.')
            print('SHA-256:', hashlib.sha256(data).hexdigest())
            print(f'2.381 đặc trưng · {len(data):,} byte · {time.monotonic()-started:.2f} giây')
            print('Bộ đọc LIEF mới có thể khác bản gốc EMBER. Không cảnh báo không bảo đảm an toàn.')
        except (ValueError,RuntimeError,OSError,KeyError,OverflowError) as exc:
            print('Không thể quét file:', str(exc))
        finally:
            uploaded.clear()
scan_one_exe()