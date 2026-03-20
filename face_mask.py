#!/usr/bin/env python3
"""
Face Mask — реалистичные маски поверх лица.
Анонимус, Смайл, Череп, Робот, Демон.
Полностью скрывает голову.

Клик мышкой по окну = следующая маска.
В терминале: 1-5 = выбор, q = выход.
"""

import sys
import os
import threading
import cv2
import numpy as np
import mediapipe as mp

WINDOW = "Face Mask"
MASKS_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "masks")


def load_mask_image(filename):
    """Загрузить PNG маску. Если есть альфа — использовать, иначе чёрный = прозрачный."""
    path = os.path.join(MASKS_DIR, filename)
    img = cv2.imread(path, cv2.IMREAD_UNCHANGED)
    if img is None:
        print(f"[!] Не найдена маска: {path}")
        return None, None

    if img.shape[2] == 4:
        bgr = img[:, :, :3]
        alpha = img[:, :, 3]
    else:
        bgr = img
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        alpha = np.where(gray > 15, 255, 0).astype(np.uint8)

    return bgr, alpha


def get_head_region(landmarks, w, h):
    xs = [lm.x for lm in landmarks]
    ys = [lm.y for lm in landmarks]
    x1, x2 = min(xs) * w, max(xs) * w
    y1, y2 = min(ys) * h, max(ys) * h
    fw, fh = x2 - x1, y2 - y1
    cx = int(x1 + fw / 2)
    cy = int(y1 + fh / 2) - int(fh * 0.12)
    rw = int(fw * 0.85)
    rh = int(fh * 0.95)
    return cx, cy, rw, rh


def overlay_mask(frame, mask_bgr, mask_alpha, landmarks, fw, fh):
    """Наложить маску-картинку поверх головы."""
    cx, cy, rw, rh = get_head_region(landmarks, fw, fh)

    mw = int(rw * 2)
    mh = int(rh * 2)
    if mw < 10 or mh < 10:
        return frame

    resized_bgr = cv2.resize(mask_bgr, (mw, mh), interpolation=cv2.INTER_AREA)
    resized_alpha = cv2.resize(mask_alpha, (mw, mh), interpolation=cv2.INTER_AREA)

    x1 = cx - mw // 2
    y1 = cy - mh // 2
    x2 = x1 + mw
    y2 = y1 + mh

    # Обрезка по краям кадра
    src_x1 = max(0, -x1)
    src_y1 = max(0, -y1)
    src_x2 = mw - max(0, x2 - fw)
    src_y2 = mh - max(0, y2 - fh)
    dst_x1 = max(0, x1)
    dst_y1 = max(0, y1)
    dst_x2 = min(fw, x2)
    dst_y2 = min(fh, y2)

    if dst_x2 <= dst_x1 or dst_y2 <= dst_y1:
        return frame

    roi = frame[dst_y1:dst_y2, dst_x1:dst_x2]
    mask_roi = resized_bgr[src_y1:src_y2, src_x1:src_x2]
    alpha_roi = resized_alpha[src_y1:src_y2, src_x1:src_x2]

    if roi.shape[:2] != mask_roi.shape[:2]:
        return frame

    alpha_f = alpha_roi[:, :, None].astype(np.float32) / 255.0
    blended = (roi * (1 - alpha_f) + mask_roi * alpha_f).astype(np.uint8)
    frame[dst_y1:dst_y2, dst_x1:dst_x2] = blended

    return frame


def main():
    print(__doc__)

    # Загрузка масок
    mask_files = [
        ("ANONYMOUS", "anonymous.png"),
        ("SMILEY", "smiley.png"),
        ("SKULL", "skull.png"),
        ("ROBOT", "robot.png"),
        ("DEMON", "demon.png"),
    ]

    masks = []
    for name, fname in mask_files:
        bgr, alpha = load_mask_image(fname)
        if bgr is not None:
            masks.append((name, bgr, alpha))

    if not masks:
        print("[!] Маски не найдены!")
        sys.exit(1)

    print(f"[+] Загружено масок: {len(masks)}")

    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        print("[!] Камера не найдена!")
        sys.exit(1)

    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)
    cap.set(cv2.CAP_PROP_FPS, 30)
    w = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    h = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    print(f"[+] Камера: {w}x{h}")

    vcam = None
    try:
        import pyvirtualcam
        vcam = pyvirtualcam.Camera(width=w, height=h, fps=30, fmt=pyvirtualcam.PixelFormat.BGR)
        print(f"[+] Виртуальная камера: {vcam.device}")
    except Exception:
        print("[!] Виртуальная камера недоступна — перезагрузи мак")

    face_mesh = mp.solutions.face_mesh.FaceMesh(
        static_image_mode=False, max_num_faces=2,
        refine_landmarks=True, min_detection_confidence=0.5,
        min_tracking_confidence=0.5,
    )

    idx = 0
    clicked = [False]

    def on_mouse(event, x, y, flags, param):
        if event == cv2.EVENT_LBUTTONDOWN:
            clicked[0] = True

    cv2.namedWindow(WINDOW, cv2.WINDOW_AUTOSIZE)
    cv2.setMouseCallback(WINDOW, on_mouse)

    # Чтение из терминала
    terminal_cmd = [None]

    def terminal_reader():
        while True:
            try:
                line = input().strip().lower()
                terminal_cmd[0] = line
            except (EOFError, KeyboardInterrupt):
                terminal_cmd[0] = "q"
                break

    t = threading.Thread(target=terminal_reader, daemon=True)
    t.start()

    print(f"\n[+] Маска: {masks[idx][0]}")
    print("[+] Клик мышкой = следующая маска")
    print("[+] В терминале: 1-5 = выбор, n = следующая, q = выход\n")

    while True:
        ret, frame = cap.read()
        if not ret:
            break
        frame = cv2.flip(frame, 1)
        fh, fw = frame.shape[:2]

        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = face_mesh.process(rgb)
        if results.multi_face_landmarks:
            name, mbgr, malpha = masks[idx]
            for fl in results.multi_face_landmarks:
                frame = overlay_mask(frame, mbgr, malpha, fl.landmark, fw, fh)

        # HUD
        label = masks[idx][0]
        cv2.rectangle(frame, (8, 8), (250, 40), (0, 0, 0), -1)
        cv2.putText(frame, f"{idx + 1}/{len(masks)} {label}", (15, 30),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.65, (0, 255, 0), 2)

        # Кнопка NEXT
        bx1, by1, bx2, by2 = fw - 140, 10, fw - 10, 45
        cv2.rectangle(frame, (bx1, by1), (bx2, by2), (0, 160, 0), -1)
        cv2.putText(frame, "NEXT >>", (bx1 + 8, by2 - 10),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.55, (255, 255, 255), 2)

        if vcam:
            try:
                vcam.send(frame)
                vcam.sleep_until_next_frame()
            except Exception:
                pass

        cv2.imshow(WINDOW, frame)

        # Клик мышкой
        if clicked[0]:
            clicked[0] = False
            idx = (idx + 1) % len(masks)
            print(f"  → {masks[idx][0]}")

        # Терминал
        if terminal_cmd[0]:
            cmd = terminal_cmd[0]
            terminal_cmd[0] = None
            if cmd in ("q", "quit", "exit"):
                break
            elif cmd in [str(i) for i in range(1, len(masks) + 1)]:
                idx = int(cmd) - 1
                print(f"  → {masks[idx][0]}")
            elif cmd in ("n", "next", ""):
                idx = (idx + 1) % len(masks)
                print(f"  → {masks[idx][0]}")

        key = cv2.waitKey(1) & 0xFF
        if key in (ord('q'), ord('Q'), 27):
            break
        elif key == ord(' ') or key == ord('n'):
            idx = (idx + 1) % len(masks)
            print(f"  → {masks[idx][0]}")
        elif ord('1') <= key <= ord('5'):
            i = key - ord('1')
            if i < len(masks):
                idx = i
                print(f"  → {masks[idx][0]}")

    cap.release()
    if vcam:
        vcam.close()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
