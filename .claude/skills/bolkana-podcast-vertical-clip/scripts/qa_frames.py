#!/usr/bin/env python3
"""qa_frames.py <clip.mp4> — comprobación automática de TODOS los fotogramas (sin mirar imágenes).
Detecta: fotograma 0 vacío/liso, filas/columnas planas del color de fondo (Graphite ≈ luma 34) en arriba/izquierda/derecha
(= vídeo que no cubre el cuadro) y fotogramas negros. Sale con código 1 si hay algún fallo.
Uso (en el Mac; usa el ffmpeg de _sistema/tools):  _sistema/tools/whisper-venv/bin/python3 -I qa_frames.py "clip.mp4"
"""
import os, shutil, subprocess, sys
import numpy as np

W, H = 540, 960          # análisis a mitad de resolución (franja de 4 px a 1080 ≈ 2 px aquí)
BG, TOL = 34, 8          # luma del fondo Graphite y tolerancia
BAND = 6                 # filas/columnas del borde que se miran
FLAT = 2.5               # desviación máxima para considerar una fila/columna "plana"

def find_ffmpeg():
    root = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", ".."))
    for c in (shutil.which("ffmpeg"), os.path.join(root, "_sistema/tools/bin/ffmpeg"),
              os.path.join(root, "_sistema/tools/node_modules/@ffmpeg-installer/darwin-x64/ffmpeg")):
        if c and os.path.exists(c): return c
    sys.exit("no encuentro ffmpeg")

def main():
    if len(sys.argv) != 2: sys.exit(__doc__)
    cmd = [find_ffmpeg(), "-v", "error", "-i", sys.argv[1], "-vf", f"scale={W}:{H}", "-pix_fmt", "gray", "-f", "rawvideo", "-"]
    p = subprocess.Popen(cmd, stdout=subprocess.PIPE)
    n, issues = 0, {}
    def flag(kind, i, detail=""): issues.setdefault(kind, []).append((i, detail))
    while True:
        buf = p.stdout.read(W * H)
        if len(buf) < W * H: break
        f = np.frombuffer(buf, np.uint8).reshape(H, W).astype(np.float32)
        if n == 0 and f.std() < 6: flag("fotograma 0 vacío/liso", n, f"std={f.std():.1f}")
        if f.mean() < 4: flag("fotograma negro", n)
        # abajo no se mira: el degradado/jersey oscuro de la parte baja da falsos positivos
        for name, band in (("arriba", f[:BAND, :]),):
            for r in range(band.shape[0]):
                row = band[r]
                if row.std() < FLAT and abs(row.mean() - BG) <= TOL: flag(f"franja {name}", n, f"fila {r}"); break
        for name, band in (("izquierda", f[:, :BAND]), ("derecha", f[:, -BAND:])):
            for c in range(band.shape[1]):
                col = band[:, c]
                if col.std() < FLAT and abs(col.mean() - BG) <= TOL: flag(f"franja {name}", n, f"col {c}"); break
        n += 1
    print(f"{n} fotogramas analizados")
    if not issues: print("OK: sin fallos"); return 0
    for kind, lst in issues.items():
        fr = [i for i, _ in lst]
        print(f"FALLO · {kind}: {len(fr)} fotogramas (primero {fr[0]}, último {fr[-1]}) ej. {lst[0][1]}")
    return 1

if __name__ == "__main__": sys.exit(main())
