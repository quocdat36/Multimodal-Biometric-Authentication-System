# Tên Project: Multimodal Biometric Authentication System

## Giới thiệu
Đây là một hệ thống xác thực sinh trắc học đa phương thức được phát triển bằng Python và Tkinter. Nó tích hợp xác thực khuôn mặt, vân tay (giả lập) và giọng nói, sử dụng quy tắc hợp nhất "2 trên 3" để cấp quyền truy cập.

## Các Tính năng
- Đăng ký người dùng mới với 3 mẫu sinh trắc học.
- Huấn luyện mô hình nhận dạng khuôn mặt.
- Xác thực đa phương thức với giao diện thân thiện và Status Log.
- Hiển thị sóng âm thanh trực quan khi ghi âm.

## Yêu cầu Hệ thống
- Python 3.7+
- CMake (bắt buộc cho dlib)
- Cần micro và webcam

## Cài đặt (trong thư mục project)

1.  **Clone repository:**
    `git clone [URL repository của bạn]`
    `cd [tên thư mục project]`

2.  **Tạo và kích hoạt môi trường ảo:**
    `python -m venv venv`
    `.\venv\Scripts\activate` (Windows)
    `source venv/bin/activate` (macOS/Linux)

3.  **Cài đặt thư viện:**
    `pip install -r requirements.txt`

## Hướng dẫn Sử dụng

1.  **Khởi chạy ứng dụng:**
    `python main_app.py`

2.  **Đăng ký Người dùng Mới:**
    - Nhập `User ID` (số).
    - Nhấn "Register New User" và làm theo hướng dẫn trên giao diện (thu thập khuôn mặt, chọn ảnh vân tay, ghi âm giọng nói).

3.  **Huấn luyện Mô hình:**
    - Sau khi đăng ký người dùng mới, nhấn "Train Model" để cập nhật mô hình nhận dạng khuôn mặt.

4.  **Xác thực Đăng nhập:**
    - Nhấn "Load Live Fingerprint" để tải ảnh vân tay (của người dùng đã đăng ký) cho lần xác thực này.
    - Nhấn "Start Authentication" và làm theo hướng dẫn. Hệ thống sẽ áp dụng quy tắc "2 trên 3".

## Cấu trúc Project