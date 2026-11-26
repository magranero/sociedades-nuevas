"""Saca una muestra aleatoria para revisar a mano la clasificación (data/validacion.csv).

La columna «correcto» se rellena revisando cada fila: si / no / dudoso. Con eso se calcula la precisión.
Uso: uv run src/validar.py [tamaño] [semilla]
La semilla 2026 se usó para ajustar las reglas; la precisión publicada se mide con otra (muestra no vista).
"""
import csv
import json
import random
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from clasificar import NOMBRES, clasificar  # noqa: E402

RAIZ = Path(__file__).resolve().parent.parent
n = int(sys.argv[1]) if len(sys.argv) > 1 else 100
filas = [json.loads(l) for l in (RAIZ / "data" / "constituciones.jsonl").open()]
random.seed(int(sys.argv[2]) if len(sys.argv) > 2 else 2026)
with open(RAIZ / "data" / "validacion.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["objeto_social", "sector_asignado", "metodo", "amplitud", "correcto"])
    for r in random.sample(filas, n):
        c = clasificar(r["objeto_social"])
        w.writerow([re.split(r"\.?-? ?Domicilio:", r["objeto_social"])[0][:400], NOMBRES[c.principal], c.metodo, c.amplitud, ""])
print(f"{n} filas en data/validacion.csv")
