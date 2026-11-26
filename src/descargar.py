"""Descarga las constituciones de sociedades del BORME (sección A) entre dos fechas, para toda España.

Fuente: API de datos abiertos del BOE (sumario diario) y el texto HTML de cada documento provincial.
Solo se guardan datos de la sociedad (nombre, fecha, provincia, objeto social, municipio). El bloque de
nombramientos, que contiene nombres de personas, se descarta antes de procesar nada.

Uso: uv run src/descargar.py 2026-08-26 2026-11-25
"""
import html
import json
import re
import sys
import time
from datetime import date, timedelta
from pathlib import Path

import httpx

SUMARIO = "https://boe.es/datosabiertos/api/borme/sumario/{:%Y%m%d}"
TEXTO = "https://www.boe.es/diario_borme/txt.php?id={}"
RAIZ = Path(__file__).resolve().parent.parent
CACHE = RAIZ / "data" / "cache"
SALIDA = RAIZ / "data" / "constituciones.jsonl"
PAUSA = 0.4  # segundos entre peticiones: el BOE es un servicio público, sin prisas

ANUNCIO = re.compile(r"^(\d{5,7}) - (.+?)\.?$")
SIGUIENTE = "Domicilio|Capital|Objeto social|Comienzo de operaciones"
INSCRIPCION = re.compile(r"Datos registrales\..*?\((\d{1,2})\.(\d{1,2})\.(\d{2})\)")


def obtener(cliente: httpx.Client, url: str, fichero: Path, json_: bool = False) -> str | None:
    if fichero.exists():
        return fichero.read_text()
    for intento in range(4):
        try:
            r = cliente.get(url, headers={"Accept": "application/json"} if json_ else None)
            time.sleep(PAUSA)
            if r.status_code == 404:
                fichero.write_text("")
                return ""
            r.raise_for_status()
            fichero.write_text(r.text)
            return r.text
        except httpx.HTTPError as e:
            espera = 5 * (intento + 1)
            print(f"  reintento en {espera}s ({e})", file=sys.stderr)
            time.sleep(espera)
    return None


def documentos_del_dia(cliente: httpx.Client, dia: date) -> list[tuple[str, str]]:
    texto = obtener(cliente, SUMARIO.format(dia), CACHE / f"sumario-{dia:%Y%m%d}.json", json_=True)
    if not texto:
        return []
    sumario = json.loads(texto).get("data", {}).get("sumario", {})
    docs = []
    for diario in sumario.get("diario", []):
        for sec in diario.get("seccion", []):
            if sec.get("codigo") == "A":
                items = sec.get("item", [])
                docs += [(i["identificador"], i["titulo"].strip()) for i in (items if isinstance(items, list) else [items])]
    return docs


def parrafos(pagina: str) -> list[str]:
    cuerpo = pagina.split('id="textoxslt"', 1)[-1].split("<!-- #textoxslt -->", 1)[0]
    out = []
    for p in re.findall(r"<(?:h5|p)[^>]*>(.*?)</(?:h5|p)>", cuerpo, re.S):
        t = html.unescape(re.sub(r"<[^>]+>", "", p)).strip()
        if t:
            out.append(re.sub(r"\s+", " ", t))
    return out


def campo(texto: str, nombre: str) -> str:
    m = re.search(rf"{nombre}: (.+?)(?:\. (?:{SIGUIENTE})|$)", texto)
    return m.group(1).strip(" .") if m else ""


def constituciones(doc: str, provincia: str, dia: date, ps: list[str]):
    for i, p in enumerate(ps[:-1]):
        m = ANUNCIO.match(p)
        if not m or not ps[i + 1].startswith("Constitución"):
            continue
        # Todo lo que va desde «Nombramientos» o «Datos registrales» se descarta: ahí están las personas.
        actos = re.split(r"\bNombramientos\.|\bDatos registrales\.", ps[i + 1])[0]
        insc = INSCRIPCION.search(ps[i + 1])
        domicilio = campo(actos, "Domicilio")
        muni = re.search(r"\(([^()]+(?:\([^()]*\))?)\)\s*$", domicilio)
        # Del capital solo el importe: detrás puede venir «Socio único: NOMBRE», que es un dato personal.
        cap = re.search(r"([\d.]+,\d{2}) Euros", campo(actos, "Capital"))
        capital = float(cap.group(1).replace(".", "").replace(",", ".")) if cap else None
        yield {
            "id": f"{doc}#{m.group(1)}",
            "fecha_borme": dia.isoformat(),
            "inscripcion": f"20{insc.group(3)}-{int(insc.group(2)):02d}-{int(insc.group(1)):02d}" if insc else None,
            "provincia": provincia,
            "municipio": muni.group(1).title() if muni else "",
            "razon_social": m.group(2).strip(),
            "capital": capital,
            "objeto_social": campo(actos, "Objeto social"),
        }


def main(desde: date, hasta: date) -> None:
    CACHE.mkdir(parents=True, exist_ok=True)
    n = 0
    with httpx.Client(timeout=30, follow_redirects=True, headers={"User-Agent": "sociedades-nuevas (estudio de datos abiertos)"}) as cliente, SALIDA.open("w") as out:
        dia = desde
        while dia <= hasta:
            if dia.weekday() < 5:
                docs = documentos_del_dia(cliente, dia)
                hoy = 0
                for doc, provincia in docs:
                    pagina = obtener(cliente, TEXTO.format(doc), CACHE / f"{doc}.html")
                    if not pagina:
                        continue
                    for c in constituciones(doc, provincia, dia, parrafos(pagina)):
                        out.write(json.dumps(c, ensure_ascii=False) + "\n")
                        hoy += 1
                n += hoy
                print(f"{dia} · {len(docs)} documentos · {hoy} constituciones · total {n}", flush=True)
            dia += timedelta(days=1)


if __name__ == "__main__":
    main(date.fromisoformat(sys.argv[1]), date.fromisoformat(sys.argv[2]))
