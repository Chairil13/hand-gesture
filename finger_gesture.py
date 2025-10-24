import cv2
import mediapipe as mp
from gtts import gTTS
import pygame
import time
import os
import threading
import numpy as np
import random
from PIL import ImageFont, ImageDraw, Image

# Inisialisasi MediaPipe
mp_hands = mp.solutions.hands
mp_drawing = mp.solutions.drawing_utils

hands = mp_hands.Hands(
    max_num_hands=1,
    min_detection_confidence=0.7,
    min_tracking_confidence=0.7
)

cap = cv2.VideoCapture(0)
pygame.mixer.init()

gesture_messages = {
    "ONE": "Halo!",
    "TWO": "Perkenalkan, saya Chairil Ali",
    "THREE": "Bagaimana kabar Anda?",
    "FOUR": "Senang bertemu dengan Anda",
    "FIVE": "Terimakasih",
    "FIST": "Salam kenal",
    "THUMBS_UP": "Mantap sekali!"
}

# Warna untuk setiap gesture
gesture_colors = {
    "ONE": (0, 0, 255),      # Merah
    "TWO": (255, 0, 0),      # Biru
    "THREE": (0, 255, 0),    # Hijau
    "FOUR": (255, 255, 0),   # Cyan
    "FIVE": (255, 0, 255),   # Magenta
    "FIST": (0, 255, 255),   # Kuning
    "THUMBS_UP": (128, 0, 128) # Ungu
}

last_gesture = None
last_gesture_time = 0
COOLDOWN_TIME = 2.0  # detik cooldown antar gesture
TEMP_FILE = os.path.join(os.getcwd(), "output.mp3")

# Ganti kamus pesan menjadi multi-bahasa
gesture_messages_multi = {
    "ONE": {
        "id": "Halo!",
        "en": "Hello!",
        "ja": "こんにちは！",
        "ko": "안녕하세요!",
        "zh-CN": "你好！",
        "fr": "Bonjour !",
        "de": "Hallo!",
        "es": "¡Hola!"
    },
    "TWO": {
        "id": "Perkenalkan, saya Chairil Ali",
        "en": "Let me introduce myself, I am Chairil Ali",
        "ja": "はじめまして、私はチェアリル・アリです",
        "ko": "처음 뵙겠습니다, 저는 체어릴 알리입니다",
        "zh-CN": "初次见面，我是Chairil Ali",
        "fr": "Enchanté, je suis Chairil Ali",
        "de": "Freut mich, ich bin Chairil Ali",
        "es": "Mucho gusto, soy Chairil Ali"
    },
    "THREE": {
        "id": "Bagaimana kabar Anda?",
        "en": "How are you?",
        "ja": "お元気ですか？",
        "ko": "잘 지내세요?",
        "zh-CN": "你好吗？",
        "fr": "Comment ça va ?",
        "de": "Wie geht es Ihnen?",
        "es": "¿Cómo estás?"
    },
    "FOUR": {
        "id": "Senang bertemu dengan Anda",
        "en": "Nice to meet you",
        "ja": "お会いできて嬉しいです",
        "ko": "만나서 반가워요",
        "zh-CN": "很高兴见到你",
        "fr": "Ravi de vous rencontrer",
        "de": "Schön, Sie kennenzulernen",
        "es": "Encantado de conocerte"
    },
    "FIVE": {
        "id": "Terimakasih",
        "en": "Thank you",
        "ja": "ありがとうございます",
        "ko": "감사합니다",
        "zh-CN": "谢谢",
        "fr": "Merci",
        "de": "Danke",
        "es": "Gracias"
    },
    "FIST": {
        "id": "Salam kenal",
        "en": "Nice to meet you",
        "ja": "よろしくお願いします",
        "ko": "잘 부탁드립니다",
        "zh-CN": "请多关照",
        "fr": "Ravi de faire votre connaissance",
        "de": "Freut mich, Sie kennenzulernen",
        "es": "Encantado de conocerte"
    },
    "THUMBS_UP": {
        "id": "Mantap sekali!",
        "en": "Awesome!",
        "ja": "最高！",
        "ko": "최고야!",
        "zh-CN": "太棒了！",
        "fr": "Génial !",
        "de": "Großartig!",
        "es": "¡Genial!"
    }
}

# Warna untuk setiap gesture
gesture_colors = {
    "ONE": (0, 0, 255),      # Merah
    "TWO": (255, 0, 0),      # Biru
    "THREE": (0, 255, 0),    # Hijau
    "FOUR": (255, 255, 0),   # Cyan
    "FIVE": (255, 0, 255),   # Magenta
    "FIST": (0, 255, 255),   # Kuning
    "THUMBS_UP": (128, 0, 128) # Ungu
}

last_gesture = None
last_gesture_time = 0
COOLDOWN_TIME = 2.0  # detik cooldown antar gesture
TEMP_FILE = os.path.join(os.getcwd(), "output.mp3")

# Variabel untuk efek visual
particles = []
gesture_count = {gesture: 0 for gesture in gesture_messages_multi.keys()}
session_start_time = time.time()
show_stats = False

# Pengaturan suara
# Gunakan kode bahasa yang valid untuk gTTS
voice_languages = {
    "id": "Bahasa Indonesia",
    "en": "English",
    "ja": "Japanese",
    "ko": "Korean",
    "zh-CN": "Chinese (Mandarin)",
    "fr": "French",
    "de": "German",
    "es": "Spanish"
}

# gTTS hanya mendukung slow True/False. Kita sediakan 2 mode.
voice_speeds = {
    "slow": {"speed": True, "name": "Lambat"},
    "normal": {"speed": False, "name": "Normal"}
}

current_language = "id"
current_speed = "normal"

def play_audio_async(text):
    """Fungsi untuk memutar audio secara asynchronous"""
    def audio_worker():
        try:
            # Buat file audio dengan bahasa dan kecepatan yang dipilih
            tts = gTTS(text=text, lang=current_language, slow=voice_speeds[current_speed]["speed"])
            temp_file = f"temp_audio_{int(time.time())}.mp3"
            tts.save(temp_file)
            
            # Putar audio
            pygame.mixer.music.load(temp_file)
            pygame.mixer.music.play()
            
            # Tunggu sampai selesai
            while pygame.mixer.music.get_busy():
                time.sleep(0.1)
            
            # Bersihkan
            pygame.mixer.music.unload()
            if os.path.exists(temp_file):
                os.remove(temp_file)
                
        except Exception as e:
            print(f"Error playing audio: {e}")
    
    # Jalankan di thread terpisah
    audio_thread = threading.Thread(target=audio_worker, daemon=True)
    audio_thread.start()

def cycle_language():
    """Ganti ke bahasa berikutnya"""
    global current_language
    languages = list(voice_languages.keys())
    current_index = languages.index(current_language)
    current_language = languages[(current_index + 1) % len(languages)]
    print(f"Bahasa suara: {voice_languages[current_language]}")

def cycle_speed():
    """Toggle antara Normal dan Lambat"""
    global current_speed
    current_speed = "slow" if current_speed == "normal" else "normal"
    print(f"Kecepatan suara: {voice_speeds[current_speed]['name']}")

def detect_gesture(hand_landmarks, handedness_label=None):
    finger_tips = [8, 12, 16, 20]
    landmarks = hand_landmarks.landmark

    # Deteksi jari telunjuk, tengah, manis, kelingking (naik/turun)
    fingers = []
    for tip in finger_tips:
        fingers.append(landmarks[tip].y < landmarks[tip - 2].y)

    # Deteksi ibu jari dengan mempertimbangkan handedness (Left/Right)
    # Menggunakan perbandingan posisi x antara tip (4) dan mcp (2)
    thumb_tip = 4
    thumb_mcp = 2
    if handedness_label == 'Right':
        thumb_ext = landmarks[thumb_tip].x < landmarks[thumb_mcp].x
    elif handedness_label == 'Left':
        thumb_ext = landmarks[thumb_tip].x > landmarks[thumb_mcp].x
    else:
        # Fallback jika tidak diketahui: asumsi "Right"
        thumb_ext = landmarks[thumb_tip].x < landmarks[thumb_mcp].x

    # Urutan penting: evaluasi FIVE sebelum FOUR agar FOUR tidak menimpa FIVE
    if fingers == [True, False, False, False]:
        return "ONE"
    elif fingers == [True, True, False, False]:
        return "TWO"
    elif fingers == [True, True, True, False]:
        return "THREE"
    elif all(fingers) and thumb_ext:
        return "FIVE"
    elif all(fingers) and not thumb_ext:
        return "FOUR"
    elif not any(fingers) and not thumb_ext:
        return "FIST"
    elif thumb_ext and not any(fingers):
        return "THUMBS_UP"
    else:
        return None

def create_particles(x, y, color):
    """Membuat efek partikel saat gesture terdeteksi"""
    for _ in range(15):
        particle = {
            'x': x + random.randint(-30, 30),
            'y': y + random.randint(-30, 30),
            'vx': random.randint(-5, 5),
            'vy': random.randint(-5, 5),
            'life': 30,
            'color': color
        }
        particles.append(particle)

def update_particles():
    """Update posisi dan life partikel"""
    global particles
    for particle in particles[:]:
        particle['x'] += particle['vx']
        particle['y'] += particle['vy']
        particle['life'] -= 1
        if particle['life'] <= 0:
            particles.remove(particle)

def draw_particles(frame):
    """Gambar semua partikel"""
    for particle in particles:
        alpha = particle['life'] / 30.0
        color = tuple(int(c * alpha) for c in particle['color'])
        cv2.circle(frame, (int(particle['x']), int(particle['y'])), 3, color, -1)

def draw_stats(frame):
    """Menampilkan statistik gesture"""
    if not show_stats:
        return
    
    y_offset = 200
    cv2.putText(frame, "=== STATISTIK GESTURE ===", (10, y_offset),
                cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
    
    y_offset += 30
    session_time = int(time.time() - session_start_time)
    cv2.putText(frame, f"Waktu Sesi: {session_time}s", (10, y_offset),
                cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
    
    y_offset += 25
    total_gestures = sum(gesture_count.values())
    cv2.putText(frame, f"Total Gesture: {total_gestures}", (10, y_offset),
                cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
    
    y_offset += 25
    # Tampilkan pengaturan suara
    cv2.putText(frame, f"Bahasa: {voice_languages[current_language]}", (10, y_offset),
                cv2.FONT_HERSHEY_SIMPLEX, 0.4, (0, 255, 255), 1)
    y_offset += 20
    cv2.putText(frame, f"Kecepatan: {voice_speeds[current_speed]['name']}", (10, y_offset),
                cv2.FONT_HERSHEY_SIMPLEX, 0.4, (0, 255, 255), 1)
    
    y_offset += 25
    for gesture, count in gesture_count.items():
        if count > 0:
            color = gesture_colors.get(gesture, (255, 255, 255))
            cv2.putText(frame, f"{gesture}: {count}", (10, y_offset),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.4, color, 1)
            y_offset += 20

# Helper untuk memilih font berdasarkan bahasa (Windows)
def find_font_for_language(lang: str):
    if lang == "ja":
        candidates = [
            "C:/Windows/Fonts/meiryo.ttc",
            "C:/Windows/Fonts/YuGothM.ttc",
            "C:/Windows/Fonts/msgothic.ttc",
        ]
    elif lang == "zh-CN":
        candidates = [
            "C:/Windows/Fonts/simsun.ttc",
            "C:/Windows/Fonts/simhei.ttf",
            "C:/Windows/Fonts/msyh.ttc",
            "C:/Windows/Fonts/msyh.ttf",
        ]
    elif lang == "ko":
        candidates = [
            "C:/Windows/Fonts/malgun.ttf",
            "C:/Windows/Fonts/gulim.ttc",
        ]
    else:
        candidates = [
            "C:/Windows/Fonts/segoeui.ttf",
            "C:/Windows/Fonts/arial.ttf",
        ]
    for p in candidates:
        if os.path.exists(p):
            return p
    return None

# Gambar teks yang mendukung Unicode menggunakan Pillow (fallback ke OpenCV bila font tidak tersedia)
def draw_text_unicode(frame, text, position, color, font_size=32, lang="id"):
    try:
        font_path = find_font_for_language(lang)
        if font_path is None:
            # Fallback: hilangkan karakter non-ASCII
            safe_text = text.encode("ascii", "ignore").decode("ascii")
            cv2.putText(frame, safe_text, position,
                        cv2.FONT_HERSHEY_SIMPLEX, font_size/32.0, color, 2, cv2.LINE_AA)
            return frame
        img_pil = Image.fromarray(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))
        draw = ImageDraw.Draw(img_pil)
        font = ImageFont.truetype(font_path, font_size)
        # PIL pakai RGB, konversi warna BGR -> RGB
        draw.text(position, text, font=font, fill=(color[2], color[1], color[0]))
        frame[:] = cv2.cvtColor(np.array(img_pil), cv2.COLOR_RGB2BGR)
    except Exception:
        safe_text = text.encode("ascii", "ignore").decode("ascii")
        cv2.putText(frame, safe_text, position,
                    cv2.FONT_HERSHEY_SIMPLEX, font_size/32.0, color, 2, cv2.LINE_AA)
    return frame

# Helper untuk ambil pesan sesuai bahasa (fallback ke Indonesia)
def get_message(gesture, lang):
    msg_map = gesture_messages_multi.get(gesture, {})
    return msg_map.get(lang) or msg_map.get("id", "")

print("🎉 Gesture Recognition dengan Fitur Canggih! 🎉")
print("Gesture yang tersedia:")
print("👆 ONE - Halo!")
print("✌️ TWO - Perkenalkan, saya Chairil Ali")
print("🤟 THREE - Bagaimana kabar?")
print("🖖 FOUR - Senang bertemu")
print("✋ FIVE - Terimakasih")
print("✊ FIST - Salam kenal")
print("👍 THUMBS_UP - Mantap!")
print("\n🎵 Pengaturan Suara:")
print(f"Bahasa saat ini: {voice_languages[current_language]}")
print(f"Kecepatan saat ini: {voice_speeds[current_speed]['name']} (gTTS mendukung Normal/Lambat)")
print("\nKontrol:")
print("ESC - Keluar")
print("S - Toggle Statistik")
print("R - Reset Statistik")
print("L - Ganti Bahasa Suara")
print("V - Toggle Kecepatan (Normal/Lambat)")

while True:
    ret, frame = cap.read()
    if not ret:
        continue

    frame = cv2.flip(frame, 1)
    rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    result = hands.process(rgb_frame)

    gesture = None
    if result.multi_hand_landmarks:
        # Ambil handedness (Left/Right) untuk akurasi ibu jari
        handedness_label = None
        if hasattr(result, 'multi_handedness') and result.multi_handedness:
            try:
                handedness_label = result.multi_handedness[0].classification[0].label
            except Exception:
                handedness_label = None
        for hand_landmarks in result.multi_hand_landmarks:
            mp_drawing.draw_landmarks(frame, hand_landmarks, mp_hands.HAND_CONNECTIONS)
            gesture = detect_gesture(hand_landmarks, handedness_label)

    current_time = time.time()
    
    if gesture and gesture in gesture_messages_multi:
        color = gesture_colors.get(gesture, (255, 255, 255))
        main_text = get_message(gesture, current_language)
        translation_text = gesture_messages_multi[gesture].get("id") if current_language != "id" else None

        # Tampilkan teks utama (Unicode) dan terjemahan kecil
        main_color = (0, 0, 255)  # Merah (BGR)
        draw_text_unicode(frame, main_text, (50, 100), main_color, font_size=32, lang=current_language)
        if translation_text:
            draw_text_unicode(frame, translation_text, (50, 140), (200, 200, 200), font_size=22, lang="id")
        
        # Tampilkan nama gesture
        cv2.putText(frame, f"Gesture: {gesture}", (50, 50),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.8, color, 2, cv2.LINE_AA)

        # Putar audio hanya jika gesture berbeda dan sudah melewati cooldown
        if (gesture != last_gesture and 
            current_time - last_gesture_time > COOLDOWN_TIME):
            
            # Tambahkan efek partikel
            create_particles(300, 200, color)
            
            # Update statistik
            gesture_count[gesture] += 1
            
            play_audio_async(main_text)
            last_gesture = gesture
            last_gesture_time = current_time

    # Tampilkan status cooldown di kanan bawah
    if current_time - last_gesture_time < COOLDOWN_TIME:
        remaining = COOLDOWN_TIME - (current_time - last_gesture_time)
        cooldown_text = f"Cooldown: {remaining:.1f}s"
        font = cv2.FONT_HERSHEY_SIMPLEX
        font_scale = 0.7
        thickness = 2
        (text_width, text_height), baseline = cv2.getTextSize(cooldown_text, font, font_scale, thickness)
        margin = 10
        x = frame.shape[1] - margin - text_width
        y = frame.shape[0] - margin - baseline - 25  # sedikit di atas bar instruksi
        cv2.putText(frame, cooldown_text, (x, y), font, font_scale, (0, 0, 255), thickness, cv2.LINE_AA)

    # Update dan gambar partikel
    update_particles()
    draw_particles(frame)
    
    # Tampilkan statistik jika diaktifkan
    draw_stats(frame)
    
    # Tampilkan instruksi kontrol
    cv2.putText(frame, "S: Stats | R: Reset | L: Lang | V: Speed | ESC: Exit", (10, frame.shape[0] - 20),
                cv2.FONT_HERSHEY_SIMPLEX, 0.4, (255, 255, 255), 1)

    cv2.imshow("🎉 Gesture Recognition Pro", frame)

    key = cv2.waitKey(1) & 0xFF
    if key == 27:  # ESC untuk keluar
        break
    elif key == ord('s') or key == ord('S'):  # Toggle statistik
        show_stats = not show_stats
        print(f"Statistik: {'ON' if show_stats else 'OFF'}")
    elif key == ord('r') or key == ord('R'):  # Reset statistik
        gesture_count = {gesture: 0 for gesture in gesture_messages_multi.keys()}
        session_start_time = time.time()
        particles.clear()
        print("Statistik direset!")
    elif key == ord('l') or key == ord('L'):  # Ganti bahasa
        cycle_language()
    elif key == ord('v') or key == ord('V'):  # Ganti kecepatan suara
        cycle_speed()

cap.release()
cv2.destroyAllWindows()


# Helper untuk memilih font berdasarkan bahasa (Windows)
def find_font_for_language(lang: str):
    if lang == "ja":
        candidates = [
            "C:/Windows/Fonts/meiryo.ttc",
            "C:/Windows/Fonts/YuGothM.ttc",
            "C:/Windows/Fonts/msgothic.ttc",
        ]
    elif lang == "zh-CN":
        candidates = [
            "C:/Windows/Fonts/simsun.ttc",
            "C:/Windows/Fonts/simhei.ttf",
            "C:/Windows/Fonts/msyh.ttc",
            "C:/Windows/Fonts/msyh.ttf",
        ]
    elif lang == "ko":
        candidates = [
            "C:/Windows/Fonts/malgun.ttf",
            "C:/Windows/Fonts/gulim.ttc",
        ]
    else:
        candidates = [
            "C:/Windows/Fonts/segoeui.ttf",
            "C:/Windows/Fonts/arial.ttf",
        ]
    for p in candidates:
        if os.path.exists(p):
            return p
    return None

# Gambar teks yang mendukung Unicode menggunakan Pillow (fallback ke OpenCV bila font tidak tersedia)
def draw_text_unicode(frame, text, position, color, font_size=32, lang="id"):
    try:
        font_path = find_font_for_language(lang)
        if font_path is None:
            # Fallback: hilangkan karakter non-ASCII
            safe_text = text.encode("ascii", "ignore").decode("ascii")
            cv2.putText(frame, safe_text, position,
                        cv2.FONT_HERSHEY_SIMPLEX, font_size/32.0, color, 2, cv2.LINE_AA)
            return frame
        img_pil = Image.fromarray(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))
        draw = ImageDraw.Draw(img_pil)
        font = ImageFont.truetype(font_path, font_size)
        # PIL pakai RGB, konversi warna BGR -> RGB
        draw.text(position, text, font=font, fill=(color[2], color[1], color[0]))
        frame[:] = cv2.cvtColor(np.array(img_pil), cv2.COLOR_RGB2BGR)
    except Exception:
        safe_text = text.encode("ascii", "ignore").decode("ascii")
        cv2.putText(frame, safe_text, position,
                    cv2.FONT_HERSHEY_SIMPLEX, font_size/32.0, color, 2, cv2.LINE_AA)
    return frame

# Helper untuk ambil pesan sesuai bahasa (fallback ke Indonesia)
def get_message(gesture, lang):
    msg_map = gesture_messages_multi.get(gesture, {})
    return msg_map.get(lang) or msg_map.get("id", "")
