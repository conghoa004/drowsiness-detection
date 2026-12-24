# Drowsiness Detection

Hệ thống phát hiện buồn ngủ và ngủ gật qua webcam theo thời gian thực sử dụng **MediaPipe Face Landmarker**, **OpenCV** và **Pygame**.

## Tính năng chính

- **Phát hiện nhắm mắt (EAR — Eye Aspect Ratio)**: theo dõi thời gian nhắm mắt liên tục; khi `EAR < EAR_THRESHOLD` đủ lâu (`DROWSINESS_SECONDS`), phát lặp âm thanh cảnh báo ngủ gật (`voices/sleeping_warning.mp3`).
- **Phát hiện ngáp (MAR — Mouth Aspect Ratio)**: theo dõi thời gian mở miệng liên tục; khi `MAR >= MAR_THRESHOLD` đủ lâu (`YAWN_SECONDS`), phát âm thanh cảnh báo dấu hiệu buồn ngủ (`voices/drowsiness_warning.mp3`).
- **Ưu tiên cảnh báo**: cảnh báo ngủ gật (`sleeping`) được ưu tiên cao hơn cảnh báo ngáp (`drowsiness`) và tự dừng ngay khi bạn mở mắt trở lại.
- **Hiển thị trực quan trên khung hình**: vẽ các điểm landmark quanh mắt và miệng, kèm thông số `Status`, `EAR`, `Left EAR`, `Right EAR`, `Closed`, `MAR`, `Yawn` và `FPS`.

## Cấu trúc thư mục

```text
drowsiness-detection/
├── app.py                     # Chương trình chính (webcam, hiển thị HUD, điều phối cảnh báo)
├── config.py                  # Cấu hình camera, ngưỡng EAR/MAR, thời gian và đường dẫn
├── download_model.py          # Script tải model MediaPipe face_landmarker.task
├── requirements.txt           # Danh sách thư viện Python cần cài đặt
├── models/
│   └── face_landmarker.task   # Model nhận diện khuôn mặt (tải qua download_model.py)
├── voices/
│   ├── drowsiness_warning.mp3 # Âm thanh cảnh báo khi phát hiện ngáp / dấu hiệu buồn ngủ
│   └── sleeping_warning.mp3   # Âm thanh cảnh báo khi phát hiện nhắm mắt / ngủ gật
└── src/
    ├── face_detector.py       # Bao bọc MediaPipe FaceLandmarker
    ├── eye_detector.py        # Tính chỉ số EAR và vẽ điểm mắt
    ├── mouth_detector.py      # Tính chỉ số MAR và vẽ điểm miệng
    ├── drowsiness_detector.py # Theo dõi thời gian nhắm mắt và ngáp
    └── alarm.py               # Phát file âm thanh từ thư mục voices/ (có tone dự phòng)
```

## Yêu cầu hệ thống

- Python 3.10 trở lên (khuyến nghị 3.12)
- Webcam hoạt động bình thường
- Loa hoặc tai nghe để nghe cảnh báo âm thanh

## Cài đặt

1. **Tạo và kích hoạt môi trường ảo (khuyến nghị)**

   Trên Windows (PowerShell):
   ```powershell
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```

   Trên Linux / macOS:
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   ```

2. **Cài đặt các thư viện phụ thuộc**
   ```bash
   pip install -r requirements.txt
   ```

3. **Tải model MediaPipe Face Landmarker**
   ```bash
   python download_model.py
   ```
   Lệnh này sẽ tải file `models/face_landmarker.task`. (Nếu file đã tồn tại thì script sẽ bỏ qua.)

## Sử dụng

1. Đảm bảo webcam đã kết nối và trong thư mục `voices/` có sẵn `drowsiness_warning.mp3` và `sleeping_warning.mp3`.
2. Chạy ứng dụng:
   ```bash
   python app.py
   ```
3. Ngồi trước webcam sao cho khuôn mặt hiển thị rõ:
   - **AWAKE** (màu xanh lá): tỉnh táo bình thường.
   - **DROWSY - YAWNING!** (màu cam): phát hiện ngáp liên tục đạt ngưỡng → phát `voices/drowsiness_warning.mp3`.
   - **SLEEPING - WAKE UP!** (màu đỏ): phát hiện nhắm mắt liên tục đạt ngưỡng → phát lặp `voices/sleeping_warning.mp3` đến khi mở mắt.
   - **NO FACE DETECTED**: không tìm thấy khuôn mặt trong khung hình.
4. Nhấn phím **`q`** hoặc bấm nút **`X`** trên cửa sổ hiển thị để thoát chương trình.

## Tùy chỉnh cấu hình

Bạn có thể chỉnh các tham số trong `config.py` cho phù hợp với khuôn mặt, khoảng cách ngồi và camera của mình:

| Tham số | Mặc định | Ý nghĩa |
| --- | --- | --- |
| `CAMERA_INDEX` | `0` | Chỉ số webcam (`0` là camera mặc định) |
| `FRAME_WIDTH` / `FRAME_HEIGHT` | `1280` / `720` | Độ phân giải khung hình webcam |
| `EAR_THRESHOLD` | `0.15` | Ngưỡng EAR dưới mức này được tính là nhắm mắt |
| `DROWSINESS_SECONDS` | `0.5` | Số giây nhắm mắt liên tục để kích hoạt cảnh báo ngủ gật |
| `MAR_THRESHOLD` | `0.5` | Ngưỡng MAR từ mức này trở lên được tính là đang mở miệng ngáp |
| `YAWN_SECONDS` | `1.0` | Số giây mở miệng liên tục để xác nhận ngáp và phát cảnh báo |

> **Mẹo:**
> - Nếu hay báo nhầm ngủ gật khi nheo mắt hoặc nhìn xuống, hãy giảm nhẹ `EAR_THRESHOLD` hoặc tăng `DROWSINESS_SECONDS`. Nếu nhắm mắt mà không báo, hãy tăng `EAR_THRESHOLD` lên khoảng `0.18–0.21`.
> - Bạn có thể thay thế các file `.mp3` / `.wav` / `.ogg` trong thư mục `voices/` bằng giọng đọc riêng; nếu thư mục trống hoặc không đọc được file, hệ thống sẽ tự phát âm bíp dự phòng.
