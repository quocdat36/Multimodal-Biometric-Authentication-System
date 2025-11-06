import sounddevice as sd
from scipy.io.wavfile import write
import librosa
import numpy as np
import joblib
import os
from tkinter import messagebox, Toplevel
import config
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import queue
import tkinter as tk

# Hàng đợi để giao tiếp giữa luồng audio và luồng GUI
audio_queue = queue.Queue()

def audio_callback(indata, frames, time, status):
    """Đây là hàm được gọi cho mỗi khối âm thanh mới."""
    if status:
        print(status)
    audio_queue.put(indata.copy())

def record_and_visualize_audio(file_path, parent_window):
    # Tạo một cửa sổ pop-up mới
    popup = Toplevel(parent_window)
    popup.title("Recording Voice...")
    popup.geometry("600x400")
    popup.configure(bg="#2c3e50")

    # Thiết lập biểu đồ Matplotlib
    fig, ax = plt.subplots()
    fig.patch.set_facecolor('#2c3e50')
    ax.set_facecolor('#34495e')
    ax.spines['bottom'].set_color('white')
    ax.spines['top'].set_color('white') 
    ax.spines['right'].set_color('white')
    ax.spines['left'].set_color('white')
    ax.tick_params(axis='x', colors='white')
    ax.tick_params(axis='y', colors='white')
    ax.set_ylim(-0.3, 0.3)
    ax.yaxis.grid(True, linestyle='--', color='gray', alpha=0.6)

    # Dữ liệu ban đầu cho biểu đồ
    plotdata = np.zeros(int(0.5 * config.SAMPLE_RATE))
    lines = ax.plot(plotdata, color='#1abc9c')
    
    # Nhúng biểu đồ vào cửa sổ Tkinter
    canvas = FigureCanvasTkAgg(fig, master=popup)
    canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)

    # Mở luồng ghi âm không chặn
    stream = sd.InputStream(
        samplerate=config.SAMPLE_RATE,
        channels=1,
        callback=audio_callback
    )
    
    full_recording = []
    
    # Hàm cập nhật biểu đồ
    def update_plot():
        try:
            while True:
                data = audio_queue.get_nowait()
                full_recording.append(data)
                
                # Cập nhật dữ liệu cho biểu đồ
                shift = len(data)
                plotdata[:-shift] = plotdata[shift:]
                plotdata[-shift:] = np.reshape(data, (shift,))
                lines[0].set_ydata(plotdata)
                
        except queue.Empty:
            pass # Bỏ qua nếu không có dữ liệu mới
        
        canvas.draw()
        popup.after(30, update_plot) # Lên lịch chạy lại sau 30ms

    print(f"* Bắt đầu ghi âm và hiển thị sóng âm trong {config.RECORD_SECONDS} giây...")
    with stream:
        update_plot()
        # Chờ ghi âm trong cửa sổ chính để không bị đóng băng
        parent_window.after(config.RECORD_SECONDS * 1000, popup.destroy)
        parent_window.wait_window(popup)

    print("* Ghi âm hoàn tất.\n")
    
    # Lưu file âm thanh
    full_recording_np = np.concatenate(full_recording, axis=0)
    write(file_path, config.SAMPLE_RATE, full_recording_np)


# --- Các hàm khác giữ nguyên logic nhưng gọi hàm visualize mới ---

def extract_features(file_path):
    try:
        y, sr = librosa.load(file_path, sr=config.SAMPLE_RATE)
        if np.max(np.abs(y)) < 0.001:
            print("LỖI CHẨN ĐOÁN: Tệp âm thanh gần như im lặng.\n")
            messagebox.showwarning("Lỗi Micro", "Tệp âm thanh ghi được gần như im lặng.")
            return None
        mfcc = librosa.feature.mfcc(y=y, sr=sr, n_mfcc=20)
        return np.mean(mfcc.T, axis=0)
    except Exception as e:
        print(f"Lỗi trích xuất đặc trưng giọng nói: {e}\n")
        messagebox.showerror("Lỗi Phân tích", f"Lỗi khi phân tích file âm thanh:\n{e}")
        return None

def enroll_voice(user_id, parent_window):
    raw_audio_path = os.path.join(config.DB_VOICES_PATH, f"{user_id}_temp.wav")
    record_and_visualize_audio(raw_audio_path, parent_window)
    features = extract_features(raw_audio_path)
    if os.path.exists(raw_audio_path): os.remove(raw_audio_path)
    if features is not None:
        model_path = os.path.join(config.DB_VOICES_PATH, f"{user_id}.gmm")
        joblib.dump(features, model_path)
        print(f"Đã đăng ký giọng nói cho user ID: {user_id}\n")
        return True
    return False

def recognize_voice(expected_user_id, parent_window):
    enrolled_model_path = os.path.join(config.DB_VOICES_PATH, f"{expected_user_id}.gmm")
    if not os.path.exists(enrolled_model_path):
        print(f"Không tìm thấy model giọng nói cho user ID: {expected_user_id}\n")
        return False
    enrolled_features = joblib.load(enrolled_model_path)
    live_audio_path = os.path.join(config.DB_VOICES_PATH, "live_recording.wav")
    record_and_visualize_audio(live_audio_path, parent_window)
    live_features = extract_features(live_audio_path)
    if os.path.exists(live_audio_path): os.remove(live_audio_path)
    if live_features is None: return False
    dist = np.linalg.norm(enrolled_features - live_features)
    print(f"Khoảng cách giọng nói với user '{expected_user_id}': {dist:.2f}\n")
    return dist < config.VOICE_DISTANCE_THRESHOLD