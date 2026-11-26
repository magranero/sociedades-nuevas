"""Agrega las constituciones clasificadas y escribe las tablas de resultados en data/agregados/.

Uso: uv run src/analizar.py
Solo se publican agregados: ningún nombre de sociedad ni de persona sale de aquí.
"""
import csv
import json
import sys
import unicodedata
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from clasificar import NOMBRES, clasificar  # noqa: E402

RAIZ = Path(__file__).resolve().parent.parent
ENTRADA = RAIZ / "data" / "constituciones.jsonl"
SALIDA = RAIZ / "data" / "agregados"

CCAA = {
    "Andalucía": "ALMERIA CADIZ CORDOBA GRANADA HUELVA JAEN MALAGA SEVILLA",
    "Aragón": "HUESCA TERUEL ZARAGOZA",
    "Asturias": "ASTURIAS",
    "Illes Balears": "ILLES BALEARS BALEARES",
    "Canarias": "LAS PALMAS PALMAS SANTA CRUZ DE TENERIFE",
    "Cantabria": "CANTABRIA",
    "Castilla y León": "AVILA BURGOS LEON PALENCIA SALAMANCA SEGOVIA SORIA VALLADOLID ZAMORA",
    "Castilla-La Mancha": "ALBACETE CIUDAD REAL CUENCA GUADALAJARA TOLEDO",
    "Cataluña": "BARCELONA GIRONA LLEIDA TARRAGONA",
    "Comunitat Valenciana": "ALICANTE ALACANT CASTELLON CASTELLO VALENCIA",
    "Extremadura": "BADAJOZ CACERES",
    "Galicia": "A CORUNA CORUNA LUGO OURENSE PONTEVEDRA",
    "Comunidad de Madrid": "MADRID",
    "Región de Murcia": "MURCIA",
    "Navarra": "NAVARRA",
    "País Vasco": "ARABA ALAVA BIZKAIA GIPUZKOA",
    "La Rioja": "RIOJA",
    "Ceuta": "CEUTA",
    "Melilla": "MELILLA",
}


def sin_tildes(t: str) -> str:
    return "".join(c for c in unicodedata.normalize("NFD", t.upper()) if unicodedata.category(c) != "Mn")


def comunidad(provincia: str) -> str:
    p = sin_tildes(provincia).replace("/", " ").replace("(", " ").replace(")", " ")
    palabras = set(p.split())
    for ca, nombres in CCAA.items():
        # Coincidencia por provincia completa (algunas tienen dos palabras: «Ciudad Real», «Santa Cruz de Tenerife»).
        for prov in _provincias(nombres):
            if set(prov.split()) <= palabras:
                return ca
    return "Sin identificar"


def _provincias(nombres: str) -> list[str]:
    compuestas = ["CIUDAD REAL", "SANTA CRUZ DE TENERIFE", "LAS PALMAS", "A CORUNA", "ILLES BALEARS"]
    out, resto = [], nombres
    for c in compuestas:
        if c in resto:
            out.append(c)
            resto = resto.replace(c, " ")
    return out + resto.split()


def escribir(nombre: str, cabecera: list[str], filas: list) -> None:
    with open(SALIDA / nombre, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(cabecera)
        w.writerows(filas)


def pct(n: int, total: int) -> float:
    return round(100 * n / total, 1) if total else 0.0


def main() -> None:
    SALIDA.mkdir(parents=True, exist_ok=True)
    vistos, filas = set(), []
    for linea in ENTRADA.open():
        r = json.loads(linea)
        if r["id"] in vistos:
            continue
        vistos.add(r["id"])
        c = clasificar(r["objeto_social"])
        filas.append({**r, "sector": c.principal, "metodo": c.metodo, "amplitud": c.amplitud, "n_sectores": len(c.sectores), "sectores": c.sectores, "ccaa": comunidad(r["provincia"])})
    total = len(filas)

    por_sector = Counter(f["sector"] for f in filas)
    capital = defaultdict(list)
    amplios = defaultdict(int)
    for f in filas:
        if f["capital"]:
            capital[f["sector"]].append(f["capital"])
        amplios[f["sector"]] += f["amplitud"] == "amplio"
    escribir(
        "por_sector.csv",
        ["sector", "nombre", "sociedades", "porcentaje", "pct_capital_mas_de_3000", "pct_objeto_amplio"],
        [
            # La mediana del capital es 3.000 € en todos los sectores; dice más qué parte arranca con más.
            [s, NOMBRES[s], n, pct(n, total), pct(sum(c > 3000 for c in capital[s]), len(capital[s])), pct(amplios[s], n)]
            for s, n in por_sector.most_common()
        ],
    )

    por_amplitud = Counter(f["amplitud"] for f in filas)
    escribir("por_amplitud.csv", ["amplitud", "sociedades", "porcentaje"], [[a, n, pct(n, total)] for a, n in por_amplitud.most_common()])

    # Los objetos «amplios»: qué hay detrás. Actividad principal y combinaciones de sectores más frecuentes.
    lista_amplios = [f for f in filas if f["amplitud"] == "amplio"]
    escribir(
        "amplios_por_sector_principal.csv",
        ["sector", "nombre", "sociedades", "porcentaje_de_amplios"],
        [[s, NOMBRES[s], n, pct(n, len(lista_amplios))] for s, n in Counter(f["sector"] for f in lista_amplios).most_common()],
    )
    presencia = Counter(s for f in lista_amplios for s in set(f["sectores"]))
    escribir(
        "amplios_sectores_presentes.csv",
        ["sector", "nombre", "aparece_en_amplios", "porcentaje"],
        [[s, NOMBRES[s], n, pct(n, len(lista_amplios))] for s, n in presencia.most_common()],
    )

    por_metodo = Counter(f["metodo"] for f in filas)
    escribir("por_metodo.csv", ["metodo", "sociedades", "porcentaje"], [[m, n, pct(n, total)] for m, n in por_metodo.most_common()])

    por_mes = defaultdict(Counter)
    for f in filas:
        por_mes[f["fecha_borme"][:7]][f["sector"]] += 1
    sectores = [s for s, _ in por_sector.most_common()]
    escribir("por_mes.csv", ["mes", "total"] + sectores, [[m, sum(c.values())] + [c[s] for s in sectores] for m, c in sorted(por_mes.items())])

    por_ccaa = defaultdict(Counter)
    for f in filas:
        por_ccaa[f["ccaa"]][f["sector"]] += 1
    escribir(
        "por_ccaa.csv",
        ["ccaa", "total"] + [f"pct_{s}" for s in sectores],
        [[ca, sum(c.values())] + [pct(c[s], sum(c.values())) for s in sectores] for ca, c in sorted(por_ccaa.items(), key=lambda x: -sum(x[1].values()))],
    )

    fechas = sorted(f["fecha_borme"] for f in filas)
    resumen = {
        "sociedades": total,
        "desde": fechas[0],
        "hasta": fechas[-1],
        "provincias": len({f["provincia"] for f in filas}),
        "sin_ccaa": sum(f["ccaa"] == "Sin identificar" for f in filas),
        "amplitud": {a: pct(n, total) for a, n in por_amplitud.items()},
        "metodo": {m: pct(n, total) for m, n in por_metodo.items()},
        "sectores": {s: pct(n, total) for s, n in por_sector.most_common()},
    }
    (SALIDA / "resumen.json").write_text(json.dumps(resumen, ensure_ascii=False, indent=2))
    print(json.dumps(resumen, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
