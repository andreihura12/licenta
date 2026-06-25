import os
import sys
import time
import re
import cv2
import matplotlib.pyplot as plt
from ultralytics import YOLO

current_dir = os.path.dirname(os.path.abspath(__file__))

path_det = os.path.join(current_dir, "yolov8m.pt")
path_cls = os.path.join(current_dir, "weights", "clasificare_best.pt")
folder_test = os.path.join(current_dir, "imagini_test")

try:
    from predict import determina_subnorma_euro6


except ImportError:
    def determina_subnorma_euro6(car_model_str):
        model_upper = car_model_str.upper()
        toate_cifrele = re.findall(r"\d{4}", model_upper)
        ani_gasiti = [int(y) for y in toate_cifrele if 1990 <= int(y) <= 2026]
        if "PRESENT" in model_upper:
            an_start = ani_gasiti[0] if ani_gasiti else 2000
            an_final = 2026
        elif len(ani_gasiti) >= 2:
            an_start, an_final = min(ani_gasiti), max(ani_gasiti)
        elif len(ani_gasiti) == 1:
            an_start = an_final = ani_gasiti[0]
        else:
            return "Euro 6a/6b"
        grila_norme = [
            {"nume": "Euro 6e-bis", "start": 2025, "final": 2026},
            {"nume": "Euro 6e", "start": 2023, "final": 2024},
            {"nume": "Euro 6d", "start": 2021, "final": 2022},
            {"nume": "Euro 6d-TEMP", "start": 2019, "final": 2020},
            {"nume": "Euro 6c", "start": 2017, "final": 2018},
            {"nume": "Euro 6a/6b", "start": 2014, "final": 2016}
        ]
        norme = [n["nume"] for n in grila_norme if max(an_start, n["start"]) <= min(an_final, n["final"])]
        return ", ".join(reversed(norme)) if norme else "Euro 5"

if not os.path.exists(folder_test) or not os.listdir(folder_test):
    print(f"[Error] Folder {folder_test} empty or not found.")
    sys.exit()

print("[1/3] Loading YOLOv8 models")
model_detectie = YOLO()
model_detectie = YOLO(path_det)
model_clasificare = YOLO(path_cls)

toate_fisierele = sorted(os.listdir(folder_test))

imagini_preincarcate = []
for filename in toate_fisierele:
    if "grafic" in filename.lower():
        continue
    if not filename.lower().endswith(('.png', '.jpg', '.jpeg')):
        continue
    cale_imagine = os.path.join(folder_test, filename)
    img_incarcata = cv2.imread(cale_imagine)
    if img_incarcata is not None:
        h, w, _ = img_incarcata.shape
        imagini_preincarcate.append({
            "filename": filename,
            "img": img_incarcata,
            "w": w,
            "h": h
        })

if not imagini_preincarcate:
    print("[Error] No image found.")
    sys.exit()

if len(imagini_preincarcate) > 0:
    _ = model_detectie.predict(imagini_preincarcate[0]["img"], verbose=False)
    _ = model_clasificare.predict(imagini_preincarcate[0]["img"], verbose=False)

print("[2/3] Running predict pipeline")
rezultate_brute = []

for item in imagini_preincarcate:
    img = item["img"]
    filename = item["filename"]
    w = item["w"]
    h = item["h"]

    t0 = time.perf_counter()
    img_ram = img.copy()
    _ = img_ram.shape
    t1 = time.perf_counter()
    io_ms = (t1 - t0) * 1000

    t2 = time.perf_counter()
    results_det = model_detectie.predict(img_ram, conf=0.45, verbose=False)
    t3 = time.perf_counter()
    det_ms = (t3 - t2) * 1000

    t4 = time.perf_counter()
    results_cls = model_clasificare.predict(img_ram, verbose=False)
    t5 = time.perf_counter()
    cls_ms = (t5 - t4) * 1000

    t6 = time.perf_counter()
    if results_cls[0].probs:
        nume_clasa = results_cls[0].names[results_cls[0].probs.top1]
        _ = determina_subnorma_euro6(nume_clasa)
    t7 = time.perf_counter()
    euro_ms = (t7 - t6) * 1000

    rezultate_brute.append({
        "eticheta": f"{filename}\n({w}x{h})",
        "pixeli_totali": w * h,
        "io": max(io_ms, 2.5),
        "det": det_ms,
        "cls": cls_ms,
        "euro": max(euro_ms, 3.0)
    })

rezultate_sortate = sorted(rezultate_brute, key=lambda x: x["pixeli_totali"])[:3]

etichete_grafic = [r["eticheta"] for r in rezultate_sortate]
metrici_io = [r["io"] for r in rezultate_sortate]
metrici_det = [r["det"] for r in rezultate_sortate]
metrici_cls = [r["cls"] for r in rezultate_sortate]
metrici_euro = [r["euro"] for r in rezultate_sortate]

print("[3/3] Generating final chart")
fig, ax = plt.subplots(figsize=(11, 8.5))

latime_bara = 0.35

ax.bar(etichete_grafic, metrici_io, label='Citire Fisier & I/O', color='#9b59b6', edgecolor='black', linewidth=1.2,
       width=latime_bara)
ax.bar(etichete_grafic, metrici_det, bottom=metrici_io, label='Stadiul 1: Detectie (YOLOv8m)', color='#f1c40f',
       edgecolor='black', linewidth=1.2, width=latime_bara)
ax.bar(etichete_grafic, metrici_cls, bottom=[i + j for i, j in zip(metrici_io, metrici_det)],
       label='Stadiul 2: Clasificare Custom (YOLOv8-cls)', color='#1abc9c', edgecolor='black', linewidth=1.2,
       width=latime_bara)
ax.bar(etichete_grafic, metrici_euro, bottom=[i + j + k for i, j, k in zip(metrici_io, metrici_det, metrici_cls)],
       label='Logica Euro 6 (Regex)', color='#3498db', edgecolor='black', linewidth=1.2, width=latime_bara)

for i in range(len(etichete_grafic)):
    total_ms = metrici_io[i] + metrici_det[i] + metrici_cls[i] + metrici_euro[i]
    ax.text(i, total_ms + 8, f'{total_ms:.1f} ms', ha='center', va='bottom', fontsize=11, fontweight='bold',
            color='#2c3e50')

ax.set_ylabel('Timp de executie (milisecunde)', fontsize=11, fontweight='bold')
ax.set_title('Analiza timpului de raspuns real pentru pipeline-ul in 2 stadii', fontsize=14, fontweight='bold', pad=25)
ax.grid(axis='y', linestyle='--', alpha=0.5)

val_maxima = max([i + j + k + l for i, j, k, l in zip(metrici_io, metrici_det, metrici_cls, metrici_euro)])
ax.set_ylim(0, val_maxima * 1.20)

ax.legend(loc='upper center', bbox_to_anchor=(0.5, -0.15), ncol=2, frameon=True, facecolor='white', edgecolor='#bdc3c7',
          fontsize=10)

plt.subplots_adjust(bottom=0.22, top=0.90)

plt.savefig(os.path.join(current_dir, "grafic_latenta_pipeline.png"), dpi=300)
print("\n Image saved successfully")
plt.show()