# file: face_auth.py
import cv2
import os
from PIL import Image
import numpy as np
from tkinter import messagebox
import config # Import file cấu hình

def collect_face_data(user_id):
    print("Vui lòng nhìn vào camera. Hệ thống sẽ chụp 200 ảnh.\n")
    face_classifier = cv2.CascadeClassifier(config.HAARCASCADE_PATH)
    cap = cv2.VideoCapture(0)
    img_id = 0
    while True:
        ret, frame = cap.read()
        if not ret: continue
        frame = cv2.flip(frame, 1)
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        faces = face_classifier.detectMultiScale(gray, 1.3, 5)
        if len(faces) > 0:
            x, y, w, h = faces[0]
            img_id += 1
            face = cv2.resize(frame[y:y + h, x:x + w], (200, 200))
            face = cv2.cvtColor(face, cv2.COLOR_BGR2GRAY)
            file_name_path = os.path.join(config.FACE_DATA_PATH, f"user.{user_id}.{img_id}.jpg")
            cv2.imwrite(file_name_path, face)
            cv2.putText(face, str(img_id), (50, 50), cv2.FONT_HERSHEY_COMPLEX, 1, (0, 255, 0), 2)
            cv2.imshow("Cropped Face", face)
        if cv2.waitKey(1) == 13 or int(img_id) == 200: break
    cap.release()
    cv2.destroyAllWindows()
    print("Thu thập ảnh khuôn mặt hoàn tất.\n")
    return True

def train_model():
    print("--- Bắt đầu huấn luyện mô hình khuôn mặt ---")
    path = [os.path.join(config.FACE_DATA_PATH, f) for f in os.listdir(config.FACE_DATA_PATH)]
    if not path:
        print("Lỗi: Thư mục 'data' trống.\n")
        messagebox.showerror("Lỗi", "Thư mục 'data' trống.")
        return
    faces, ids = [], []
    for image in path:
        img = Image.open(image).convert('L')
        imageNp = np.array(img, 'uint8')
        id = int(os.path.split(image)[1].split(".")[1])
        faces.append(imageNp)
        ids.append(id)
    ids = np.array(ids)
    clf = cv2.face.LBPHFaceRecognizer_create()
    clf.train(faces, ids)
    clf.write(config.CLASSIFIER_PATH)
    print("Lưu file classifier.xml thành công.\n")
    messagebox.showinfo('Kết quả', 'Huấn luyện dữ liệu hoàn tất!')

def recognize_face():
    print("Vui lòng nhìn thẳng vào camera trong 7 giây...\n")
    faceCascade = cv2.CascadeClassifier(config.HAARCASCADE_PATH)
    clf = cv2.face.LBPHFaceRecognizer_create()
    clf.read(config.CLASSIFIER_PATH)
    video_capture = cv2.VideoCapture(0)
    recognized_id = -1
    for _ in range(150):
        ret, img = video_capture.read()
        if not ret: continue
        img = cv2.flip(img, 1)
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        faces = faceCascade.detectMultiScale(gray, 1.1, 10)
        for (x, y, w, h) in faces:
            cv2.rectangle(img, (x, y), (x + w, y + h), (255, 255, 255), 2)
            id, pred = clf.predict(gray[y:y + h, x:x + w])
            confidence = int(100 * (1 - pred / 300))
            if confidence > config.FACE_CONFIDENCE_THRESHOLD:
                recognized_id = id
                cv2.putText(img, f"ID: {id}", (x, y - 5), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 0), 1, cv2.LINE_AA)
            else:
                cv2.putText(img, "Unknown", (x, y - 5), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 0, 255), 1, cv2.LINE_AA)
        cv2.imshow("Face Detection", img)
        if cv2.waitKey(1) == 13 or recognized_id != -1: break
    video_capture.release()
    cv2.destroyAllWindows()
    return recognized_id