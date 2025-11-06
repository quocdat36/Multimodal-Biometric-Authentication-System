# file: main_app.py (Đã nâng cấp với Hộp thoại xác nhận)
import os
import tkinter as tk
from tkinter import ttk, messagebox, filedialog, scrolledtext
import sys

# Import các module đã được tái cấu trúc
import config
import face_auth
import voice_auth
import fingerprint_auth

# Lớp để chuyển hướng print ra Text widget
class RedirectText:
    def __init__(self, text_widget):
        self.output = text_widget
    def write(self, string):
        self.output.insert(tk.END, string)
        self.output.see(tk.END)
    def flush(self):
        pass

# LỚP ỨNG DỤNG CHÍNH
class BiometricApp:
    def __init__(self, window):
        self.window = window
        self.live_fingerprint_path = None
        self.setup_ui()

    def setup_ui(self):
        # ... (Toàn bộ phần setup_ui giữ nguyên như cũ, không cần thay đổi) ...
        self.window.title("Hệ thống Xác thực Sinh trắc học Hợp nhất")
        self.window.geometry("1000x700")
        self.window.configure(bg="#2c3e50")
        header = tk.Label(self.window, text="Biometric Authentication System", font=("Helvetica", 28, "bold"), bg="#2c3e50", fg="#ecf0f1")
        header.pack(pady=20)
        main_frame = tk.Frame(self.window, bg="#34495e", padx=20, pady=20)
        main_frame.pack(pady=10, padx=20, fill="x")
        reg_frame = tk.LabelFrame(main_frame, text="Registration", font=("Helvetica", 14), bg="#34495e", fg="#ecf0f1", padx=10, pady=10)
        reg_frame.grid(row=0, column=0, padx=20, pady=10)
        l_id = tk.Label(reg_frame, text="User ID (Số):", font=("Helvetica", 14), bg="#34495e", fg="#ecf0f1")
        l_id.grid(row=0, column=0, padx=5, pady=5, sticky="w")
        self.t_id = tk.Entry(reg_frame, font=("Helvetica", 14), width=15)
        self.t_id.grid(row=0, column=1, padx=5, pady=5)
        b1 = tk.Button(reg_frame, text="Register New User", font=("Helvetica", 14), bg="#3498db", fg="#ecf0f1", command=self.register_new_user, relief='flat')
        b1.grid(row=1, column=0, columnspan=2, pady=10, sticky="ew")
        train_frame = tk.LabelFrame(main_frame, text="Training", font=("Helvetica", 14), bg="#34495e", fg="#ecf0f1", padx=10, pady=10)
        train_frame.grid(row=0, column=1, padx=20, pady=10)
        b2 = tk.Button(train_frame, text="Train Model", font=("Helvetica", 14), bg="#1abc9c", fg="#ecf0f1", command=face_auth.train_model, relief='flat')
        b2.pack(pady=20, ipady=10, fill="x")
        auth_frame = tk.LabelFrame(main_frame, text="Authentication", font=("Helvetica", 14), bg="#34495e", fg="#ecf0f1", padx=10, pady=10)
        auth_frame.grid(row=0, column=2, padx=20, pady=10, sticky="ns")
        b_load_fp = tk.Button(auth_frame, text="Load Live Fingerprint", font=("Helvetica", 12), command=self.load_live_fingerprint)
        b_load_fp.pack(pady=5, fill="x")
        self.l_fp_status = tk.Label(auth_frame, text="No fingerprint loaded.", font=("Helvetica", 10), bg="#34495e", fg="#bdc3c7")
        self.l_fp_status.pack()
        b3 = tk.Button(auth_frame, text="Start Authentication", font=("Helvetica", 14, "bold"), bg="#e74c3c", fg="#ecf0f1", command=self.start_authentication, relief='flat')
        b3.pack(pady=10, ipady=10, fill="x")
        log_frame = tk.Frame(self.window, bg="#2c3e50")
        log_frame.pack(pady=10, padx=20, fill="both", expand=True)
        log_label = tk.Label(log_frame, text="Status Log", font=("Helvetica", 16), bg="#2c3e50", fg="#ecf0f1")
        log_label.pack()
        self.log_text = scrolledtext.ScrolledText(log_frame, wrap=tk.WORD, font=("Consolas", 11), bg="#1c2833", fg="#ecf0f1")
        self.log_text.pack(fill="both", expand=True)
        sys.stdout = RedirectText(self.log_text)
        print("Hệ thống sẵn sàng.\n")

    def register_new_user(self):
        user_id_str = self.t_id.get()
        if not user_id_str.isdigit():
            messagebox.showerror('Lỗi', 'User ID phải là một con số (ví dụ: 1, 2, 3...)')
            return
        user_id = int(user_id_str)
        print(f"\n=== BẮT ĐẦU ĐĂNG KÝ CHO USER ID: {user_id} ===\n")
        
        # --- CẢI TIẾN: Thêm hộp thoại xác nhận ---
        if not messagebox.askokcancel("Bước 1: Khuôn mặt", "Chuẩn bị thu thập dữ liệu khuôn mặt. Vui lòng nhìn thẳng vào camera."):
            print("Đăng ký đã bị hủy bởi người dùng.\n")
            return
        print("--- 1. Đăng ký khuôn mặt ---")
        if not face_auth.collect_face_data(user_id): return
        
        # --- CẢI TIẾN: Thêm hộp thoại xác nhận ---
        if not messagebox.askokcancel("Bước 2: Vân tay", "Thu thập khuôn mặt thành công.\nBây giờ, hãy chọn một file ảnh vân tay để đăng ký."):
            print("Đăng ký đã bị hủy bởi người dùng.\n")
            return
        print("--- 2. Đăng ký vân tay ---")
        fp_path = filedialog.askopenfilename(title="Chọn ảnh VÂN TAY để đăng ký")
        if not fingerprint_auth.enroll_fingerprint(user_id, fp_path):
            messagebox.showerror("Lỗi", "Bạn chưa chọn ảnh vân tay. Đăng ký không hoàn tất.")
            return
        print("Đăng ký vân tay hoàn tất.\n")

        # --- CẢI TIẾN: Thêm hộp thoại xác nhận ---
        if not messagebox.askokcancel("Bước 3: Giọng nói", "Đăng ký vân tay thành công.\nChuẩn bị ghi âm giọng nói."):
            print("Đăng ký đã bị hủy bởi người dùng.\n")
            return
        print("--- 3. Đăng ký giọng nói ---")
        if not voice_auth.enroll_voice(user_id, self.window):
            messagebox.showerror("Lỗi", "Đăng ký giọng nói thất bại.")
            return
        
        messagebox.showinfo("Hoàn tất", f"Đã đăng ký đầy đủ sinh trắc học cho User ID: {user_id}\n\nHãy nhấn 'Train Model' để cập nhật hệ thống.")

    def start_authentication(self):
        print("\n=== BẮT ĐẦU LUỒNG XÁC THỰC MỚI ===\n")
        success_count = 0
        
        # --- CẢI TIẾN: Thêm hộp thoại xác nhận ---
        if not messagebox.askokcancel("Bước 1: Khuôn mặt", "Chuẩn bị xác thực khuôn mặt. Vui lòng nhìn thẳng vào camera."):
            print("Xác thực đã bị hủy bởi người dùng.\n")
            return
        print("--- 1. Xác thực khuôn mặt ---")
        recognized_id = face_auth.recognize_face()
        if recognized_id != -1:
            success_count += 1
            print(f"Khuôn mặt: THÀNH CÔNG (Nhận dạng ID: {recognized_id})\n")
        else:
            print("Khuôn mặt: THẤT BẠI\n")

        # --- CẢI TIẾN: Thêm hộp thoại xác nhận ---
        if not messagebox.askokcancel("Bước 2: Vân tay", "Xác thực khuôn mặt hoàn tất.\nChuẩn bị xác thực vân tay."):
            print("Xác thực đã bị hủy bởi người dùng.\n")
            return
        print("--- 2. Xác thực vân tay ---")
        if self.live_fingerprint_path is None:
            print("Vân tay: BỎ QUA (Chưa tải ảnh vân tay trực tiếp)\n")
        elif recognized_id == -1:
            print("Vân tay: BỎ QUA (Vì không nhận dạng được khuôn mặt)\n")
        else:
            enrolled_fp_path = os.path.join(config.DB_FINGERPRINTS_PATH, f"{recognized_id}.png")
            if not os.path.exists(enrolled_fp_path):
                print(f"Vân tay: THẤT BẠI (Không tìm thấy dữ liệu cho ID: {recognized_id})\n")
            else:
                if fingerprint_auth.verify_fingerprints(enrolled_fp_path, self.live_fingerprint_path):
                    success_count += 1
                    print("Vân tay: THÀNH CÔNG\n")
                else:
                    print("Vân tay: THẤT BẠI\n")
        
        # --- CẢI TIẾN: Thêm hộp thoại xác nhận ---
        if not messagebox.askokcancel("Bước 3: Giọng nói", "Xác thực vân tay hoàn tất.\nChuẩn bị xác thực giọng nói."):
            print("Xác thực đã bị hủy bởi người dùng.\n")
            return
        print("--- 3. Đăng ký giọng nói ---")
        if recognized_id == -1:
            print("Giọng nói: BỎ QUA (Vì không nhận dạng được khuôn mặt)\n")
        else:
            if voice_auth.recognize_voice(recognized_id, self.window):
                success_count += 1
                print("Giọng nói: THÀNH CÔNG\n")
            else:
                print("Giọng nói: THẤT BẠI\n")

        result_text = f"Kết quả: {success_count}/3 phương thức thành công."
        print(f"--- KẾT QUẢ CUỐI CÙNG ---\n{result_text}\n")
        if success_count >= 2:
            messagebox.showinfo("Thành Công", result_text + "\nTRUY CẬP ĐƯỢC CHẤP NHẬN")
        else:
            messagebox.showerror("Thất Bại", result_text + "\nTRUY CẬP BỊ TỪ CHỐI")

    def load_live_fingerprint(self):
        path = filedialog.askopenfilename(title="Chọn ảnh vân tay để giả lập 'quét trực tiếp'")
        if path:
            self.live_fingerprint_path = path
            filename = os.path.basename(path)
            self.l_fp_status.config(text=f"Loaded: {filename}", fg="lightgreen")
            print(f"Đã tải ảnh vân tay '{filename}' để xác thực.\n")
        else:
            self.live_fingerprint_path = None
            self.l_fp_status.config(text="No fingerprint loaded.", fg="#bdc3c7")

if __name__ == "__main__":
    # Ensure directories exist
    os.makedirs(config.FACE_DATA_PATH, exist_ok=True)
    os.makedirs(config.DB_FINGERPRINTS_PATH, exist_ok=True)
    os.makedirs(config.DB_VOICES_PATH, exist_ok=True)
    
    window = tk.Tk()
    app = BiometricApp(window)
    window.mainloop()