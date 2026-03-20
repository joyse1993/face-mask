#!/usr/bin/env python3
"""Генерация масок в формате PNG с прозрачным фоном."""
import cv2
import numpy as np
import math
import os

SIZE = 512
MASKS_DIR = os.path.join(os.path.dirname(__file__), "masks")
os.makedirs(MASKS_DIR, exist_ok=True)


def make_smiley():
    img = np.zeros((SIZE, SIZE, 4), np.uint8)
    cx, cy, r = SIZE // 2, SIZE // 2, SIZE // 2 - 20

    # Жёлтый круг
    cv2.circle(img, (cx, cy), r, (0, 220, 255, 255), -1)
    cv2.circle(img, (cx, cy), r, (0, 170, 200, 255), 4)

    # Глаза
    ew, eh = r // 5, r // 3
    cv2.ellipse(img, (cx - r // 3, cy - r // 6), (ew, eh), 0, 0, 360, (20, 20, 20, 255), -1)
    cv2.ellipse(img, (cx + r // 3, cy - r // 6), (ew, eh), 0, 0, 360, (20, 20, 20, 255), -1)
    # Блики
    cv2.circle(img, (cx - r // 3 + ew // 3, cy - r // 6 - eh // 3), ew // 3, (255, 255, 255, 255), -1)
    cv2.circle(img, (cx + r // 3 + ew // 3, cy - r // 6 - eh // 3), ew // 3, (255, 255, 255, 255), -1)

    # Улыбка
    cv2.ellipse(img, (cx, cy + r // 8), (int(r * 0.55), int(r * 0.35)), 0, 15, 165, (20, 20, 20, 255), 6)
    cv2.ellipse(img, (cx, cy + r // 8), (int(r * 0.55), int(r * 0.35)), 0, 15, 165, (20, 20, 20, 255), -1)
    # Зубы
    cv2.ellipse(img, (cx, cy + r // 10), (int(r * 0.5), int(r * 0.22)), 0, 15, 165, (255, 255, 255, 255), -1)

    cv2.imwrite(os.path.join(MASKS_DIR, "smiley.png"), img)
    print("[+] smiley.png")


def make_skull():
    img = np.zeros((SIZE, SIZE, 4), np.uint8)
    cx, cy = SIZE // 2, SIZE // 2

    # Форма черепа
    pts = []
    for a in range(360):
        rad = math.radians(a)
        rx = SIZE // 2 - 25
        ry = SIZE // 2 - 15
        if 160 < a < 200:
            ry = int(ry * 0.85)
        if a > 220 or a < 320:
            pass
        x = cx + int(rx * math.cos(rad))
        y = cy + int(ry * math.sin(rad))
        pts.append([x, y])
    cv2.fillPoly(img, [np.array(pts, np.int32)], (235, 235, 240, 255))
    cv2.polylines(img, [np.array(pts, np.int32)], True, (80, 80, 80, 255), 2)

    # Глазницы
    ew, eh = SIZE // 7, SIZE // 6
    for ex in [cx - SIZE // 5, cx + SIZE // 5]:
        ey = cy - SIZE // 10
        cv2.ellipse(img, (ex, ey), (ew, eh), 0, 0, 360, (15, 15, 20, 255), -1)
        cv2.circle(img, (ex, ey + eh // 4), ew // 3, (0, 0, 80, 255), -1)

    # Нос
    nw = SIZE // 14
    cv2.ellipse(img, (cx - nw, cy + SIZE // 10), (nw, int(nw * 1.3)), 0, 0, 360, (25, 25, 30, 255), -1)
    cv2.ellipse(img, (cx + nw, cy + SIZE // 10), (nw, int(nw * 1.3)), 0, 0, 360, (25, 25, 30, 255), -1)

    # Зубы
    teeth = 9
    tw = SIZE // (teeth + 2)
    my = cy + SIZE // 4
    left = cx - (teeth * tw) // 2
    for i in range(teeth):
        tx = left + i * tw
        cv2.rectangle(img, (tx + 1, my - SIZE // 14), (tx + tw - 1, my + SIZE // 14),
                       (220, 220, 220, 255), -1)
        cv2.rectangle(img, (tx + 1, my - SIZE // 14), (tx + tw - 1, my + SIZE // 14),
                       (50, 50, 50, 255), 2)

    # Трещины
    cv2.line(img, (cx - SIZE // 6, cy - SIZE // 4), (cx - SIZE // 10, cy - SIZE // 12), (120, 120, 120, 255), 2)
    cv2.line(img, (cx - SIZE // 10, cy - SIZE // 12), (cx - SIZE // 7, cy + SIZE // 20), (120, 120, 120, 255), 2)

    cv2.imwrite(os.path.join(MASKS_DIR, "skull.png"), img)
    print("[+] skull.png")


def make_robot():
    img = np.zeros((SIZE, SIZE, 4), np.uint8)
    cx, cy = SIZE // 2, SIZE // 2
    r = SIZE // 2 - 20

    # Серый круг
    cv2.circle(img, (cx, cy), r, (55, 55, 60, 255), -1)
    cv2.circle(img, (cx, cy), r, (100, 100, 110, 255), 3)

    # Линии текстуры
    for yy in range(cy - r, cy + r, 14):
        x1 = cx - int(math.sqrt(max(0, r * r - (yy - cy) ** 2)))
        x2 = cx + int(math.sqrt(max(0, r * r - (yy - cy) ** 2)))
        cv2.line(img, (x1, yy), (x2, yy), (65, 65, 70, 255), 1)

    # Глаза — неоновые прямоугольники
    ew, eh = r // 3, r // 6
    for ex in [cx - r // 3, cx + r // 3]:
        ey = cy - r // 6
        cv2.rectangle(img, (ex - ew // 2, ey - eh // 2), (ex + ew // 2, ey + eh // 2), (255, 255, 0, 255), -1)
        cv2.rectangle(img, (ex - ew // 2 - 3, ey - eh // 2 - 3), (ex + ew // 2 + 3, ey + eh // 2 + 3), (200, 200, 0, 255), 2)
        cv2.circle(img, (ex, ey), ew // 5, (0, 0, 0, 255), -1)

    # Рот — решётка
    mw, mh = r // 2, r // 6
    my = cy + r // 3
    cv2.rectangle(img, (cx - mw, my - mh), (cx + mw, my + mh), (200, 200, 0, 255), 2)
    for i in range(7):
        lx = cx - mw + i * (2 * mw // 6)
        cv2.line(img, (lx, my - mh), (lx, my + mh), (200, 200, 0, 255), 1)

    # Болты
    for bx, by in [(cx - r + r // 4, cy), (cx + r - r // 4, cy)]:
        cv2.circle(img, (bx, by), r // 12, (140, 140, 140, 255), -1)
        cv2.circle(img, (bx, by), r // 12, (90, 90, 90, 255), 2)

    # Антенна
    cv2.line(img, (cx, cy - r), (cx, cy - r - r // 3), (200, 200, 0, 255), 3)
    cv2.circle(img, (cx, cy - r - r // 3), 6, (255, 255, 0, 255), -1)

    cv2.imwrite(os.path.join(MASKS_DIR, "robot.png"), img)
    print("[+] robot.png")


def make_demon():
    img = np.zeros((SIZE, SIZE, 4), np.uint8)
    cx, cy = SIZE // 2, SIZE // 2 + 20
    r = SIZE // 2 - 40

    # Красное лицо
    cv2.circle(img, (cx, cy), r, (20, 20, 140, 255), -1)
    cv2.circle(img, (cx, cy), r, (30, 30, 180, 255), 3)

    # Рога
    horn_h = r
    for sign in [-1, 1]:
        pts = np.array([
            [cx + sign * r // 2, cy - r + r // 5],
            [cx + sign * (r // 2 + r // 3), cy - r - horn_h // 2],
            [cx + sign * r // 3, cy - r + r // 3]
        ], np.int32)
        cv2.fillPoly(img, [pts], (10, 10, 90, 255))
        cv2.polylines(img, [pts], True, (20, 20, 160, 255), 2)

    # Глаза — жёлтые ромбы
    ew, eh = r // 4, r // 5
    for ex in [cx - r // 3, cx + r // 3]:
        ey = cy - r // 6
        pts = np.array([[ex - ew, ey], [ex, ey - eh], [ex + ew, ey], [ex, ey + eh]], np.int32)
        cv2.fillPoly(img, [pts], (0, 220, 255, 255))
        cv2.ellipse(img, (ex, ey), (ew // 5, eh), 0, 0, 360, (0, 0, 0, 255), -1)
        cv2.polylines(img, [pts], True, (0, 255, 255, 255), 2)

    # Злые брови
    cv2.line(img, (cx - r // 3 - ew, cy - r // 6 - eh - 10),
             (cx - r // 3 + ew, cy - r // 6 - eh + 10), (0, 0, 200, 255), 5)
    cv2.line(img, (cx + r // 3 - ew, cy - r // 6 - eh + 10),
             (cx + r // 3 + ew, cy - r // 6 - eh - 10), (0, 0, 200, 255), 5)

    # Рот с клыками
    mw = int(r * 0.6)
    my = cy + r // 3
    cv2.ellipse(img, (cx, my), (mw, r // 5), 0, 10, 170, (0, 0, 0, 255), -1)
    fang = r // 4
    cv2.fillPoly(img, [np.array([
        [cx - mw + 10, my], [cx - mw + 25, my], [cx - mw + 17, my + fang]
    ], np.int32)], (230, 230, 230, 255))
    cv2.fillPoly(img, [np.array([
        [cx + mw - 25, my], [cx + mw - 10, my], [cx + mw - 17, my + fang]
    ], np.int32)], (230, 230, 230, 255))

    cv2.imwrite(os.path.join(MASKS_DIR, "demon.png"), img)
    print("[+] demon.png")


if __name__ == "__main__":
    make_smiley()
    make_skull()
    make_robot()
    make_demon()
    print("[+] Все маски сгенерированы в", MASKS_DIR)
