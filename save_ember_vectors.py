# Dán cả file vào một ô mới trong phiên Colab còn giữ /content/ember_work.
# Chỉ sao lưu file đã vector hóa. Không tải dữ liệu hay huấn luyện lại.
def save_ember_vectors():
    from pathlib import Path
    import os, shutil, tempfile, zipfile
    from google.colab import drive

    work = Path("/content/ember_work")
    dest = Path("/content/drive/MyDrive/ANM_EMBER_GPU")
    if not work.is_dir():
        print("Không còn thư mục dữ liệu tạm trên máy này. Kiểm tra cache trên Drive.")
        return
    if not dest.parent.is_dir():
        drive.mount("/content/drive")
    if not dest.parent.is_dir():
        raise RuntimeError("Chưa kết nối được Drive.")
    dest.mkdir(exist_ok=True)
    # Ưu tiên bộ 2018 cho mục 9.
    for folder, name, rows, dim in [
        ("ember2018", "ember2018_v2-b6052eb8d350-d97a0b52-vectors-v1.zip", 800000, 2381),
        ("ember", "ember2017_v1-a5603de2f34f-d97a0b52-vectors-v1.zip", 900000, 2351),
    ]:
        root, target = work / folder, dest / name
        if target.exists():
            print("Đã có trên Drive, giữ nguyên", name)
            continue
        files = {}
        for part, n in [("train", rows), ("test", 200000)]:
            files[f"X_{part}.dat"] = n * dim * 4
            files[f"y_{part}.dat"] = n * 4
            files[f"{part}_metadata.csv"] = None
        ready = all((root/f"{part}_metadata.csv.done").is_file() for part in ("train","test"))
        if not ready or not all((root/f).is_file() and
                ((root/f).stat().st_size == size if size else 0 < (root/f).stat().st_size <= 512*2**20)
                for f, size in files.items()):
            print("Bỏ qua", folder, "vì thiếu file hoặc chưa vector hóa xong.")
            continue
        if shutil.disk_usage(work).free < sum((root/f).stat().st_size for f in files) + 2**30:
            print("Không đủ ổ đĩa tạm để nén", folder)
            continue
        with tempfile.TemporaryDirectory(dir=work) as tmp:
            archive = Path(tmp)/name
            with zipfile.ZipFile(archive, "w", zipfile.ZIP_DEFLATED, compresslevel=1) as z:
                for f in files:
                    print("Đang nén", folder, f, flush=True)
                    z.write(root/f, f)
            size = archive.stat().st_size
            if shutil.disk_usage(dest).free < size + 2*2**30:
                print(f"Thiếu chỗ trên Drive cho {folder}. Cần {size/2**30:.2f} GiB và 2 GiB dự phòng.")
                continue
            print(f"Đang chép {size/2**30:.2f} GiB vào Drive...", flush=True)
            partfile = dest/(name + ".backup-part")
            try:
                shutil.copyfile(archive, partfile)
                if partfile.stat().st_size != size:
                    raise IOError("Bản chép chưa đủ dữ liệu.")
                os.replace(partfile, target)
            finally:
                partfile.unlink(missing_ok=True)
            print("Đã lưu", target, flush=True)

save_ember_vectors()
