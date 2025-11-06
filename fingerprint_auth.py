# file: fingerprint_auth.py
import cv2
import shutil
import os
import config # Import file cấu hình

def enroll_fingerprint(user_id, source_image_path):
    """Copies the selected fingerprint image to the database."""
    if not source_image_path:
        return False
    # Tạo đường dẫn đích
    dest_path = os.path.join(config.DB_FINGERPRINTS_PATH, f"{user_id}.png")
    # Copy file
    shutil.copy(source_image_path, dest_path)
    return True

def verify_fingerprints(enrolled_image_path, live_image_path):
    try:
        enrolled_img = cv2.imread(enrolled_image_path)
        live_img = cv2.imread(live_image_path)
        if enrolled_img is None or live_img is None:
            print("Lỗi: Không thể đọc file ảnh vân tay.\n")
            return False
        orb = cv2.ORB_create()
        kp1, des1 = orb.detectAndCompute(enrolled_img, None)
        kp2, des2 = orb.detectAndCompute(live_img, None)
        if des1 is None or des2 is None:
            print("Không tìm thấy đủ đặc trưng trong ảnh vân tay.\n")
            return False
        bf = cv2.BFMatcher(cv2.NORM_HAMMING, crossCheck=True)
        matches = bf.match(des1, des2)
        matches = sorted(matches, key=lambda x: x.distance)
        good_matches = [m for m in matches if m.distance < 75]
        if len(kp1) == 0 or len(kp2) == 0: return False
        similarity = (len(good_matches) / min(len(kp1), len(kp2))) * 100
        print(f"Điểm tương đồng vân tay: {similarity:.2f}%\n")
        return similarity >= config.FINGERPRINT_SIMILARITY_THRESHOLD
    except Exception as e:
        print(f"Lỗi xử lý vân tay: {e}\n")
        return False