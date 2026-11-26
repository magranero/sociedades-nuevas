"""Escribe el README con los resultados a partir de data/agregados/ (ejecutar después de analizar.py).

Uso: uv run src/informe.py
"""
import csv
import json
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
A = RAIZ / "data" / "agregados"


def leer(nombre: str) -> list[dict]:
    return list(csv.DictReader(open(A / nombre)))


def miles(n) -> str:
    return f"{int(n):,}".replace(",", ".")


def coma(x) -> str:
    return str(x).replace(".", ",")


res = json.load(open(A / "resumen.json"))
sec = leer("por_sector.csv")
amp = leer("por_amplitud.csv")
apr = leer("amplios_por_sector_principal.csv")
ca = leer("por_ccaa.csv")

AMPLITUD = {"especifico": "Un solo sector", "varias": "2 o 3 sectores", "amplio": "4 o más sectores («amplio»)", "sin_pista": "Sin pista suficiente"}
TOP = ["comercio", "construccion", "inmobiliaria", "profesionales", "hosteleria", "holding"]
cinco = sum(float(r["porcentaje"]) for r in sec[:5] if r["sector"] != "sin_clasificar")

tabla_sec = "\n".join(f"| {r['nombre']} | {miles(r['sociedades'])} | {coma(r['porcentaje'])} % | {coma(r['pct_capital_mas_de_3000'])} % |" for r in sec)
tabla_amp = "\n".join(f"| {AMPLITUD[r['amplitud']]} | {miles(r['sociedades'])} | {coma(r['porcentaje'])} % |" for r in amp)
tabla_apr = "\n".join(f"| {r['nombre']} | {coma(r['porcentaje_de_amplios'])} % |" for r in apr[:6])
tabla_ca = "\n".join(f"| {r['ccaa']} | {miles(r['total'])} | " + " | ".join(coma(r["pct_" + s]) + " %" for s in TOP) + " |" for r in ca[:10])

README = f"""# Sociedades nuevas en España

Qué tipo de empresas se crean en España, leídas del **BORME** (Boletín Oficial del Registro Mercantil) y clasificadas por su actividad.

**{miles(res['sociedades'])} sociedades** constituidas en las {res['provincias']} provincias entre el **26 de agosto y el 25 de noviembre de 2026** (fecha de publicación en el BORME).

Lo publica [Mario Granero](https://automatizar.net/) como base de la [guía de casos de uso de IA para pymes](https://automatizar.net/guia-ia-pymes) y de un marco de adopción de IA en la empresa.

## Resultados

### Por actividad principal

| Sector | Sociedades | % | Arrancan con más de 3.000 € de capital |
|---|---:|---:|---:|
{tabla_sec}

Los cinco primeros sectores suman el {coma(round(cinco, 1))} % de las sociedades nuevas. Las holding y patrimoniales, el transporte y la industria son las que más a menudo arrancan con un capital superior al mínimo; la mediana del capital es de 3.000 € en todos los sectores.

### El «objeto social amplio»

Muchos objetos sociales enumeran actividades de varios sectores. Eso no significa que la empresa no tenga una actividad clara: casi siempre la primera actividad, o la que se declara como principal, es la que define el negocio, y el resto se añade para no tener que modificar los estatutos más adelante. Por eso este estudio separa dos cosas: **la actividad principal** y **la amplitud** (cuántos sectores distintos aparecen en el objeto social).

| Amplitud del objeto social | Sociedades | % |
|---|---:|---:|
{tabla_amp}

Solo un **{coma(res['amplitud']['sin_pista'])} %** no deja pista de su actividad (objetos vacíos de contenido, como «Artículo 2», o redacciones muy genéricas). Los objetos «amplios», con cuatro o más sectores, son el **{coma(res['amplitud']['amplio'])} %**, y su actividad principal es sobre todo:

| Actividad principal de los objetos amplios | % de los amplios |
|---|---:|
{tabla_apr}

La combinación más frecuente en los objetos con varios sectores es **construcción + inmobiliaria**: promotoras que construyen, reforman, compran, venden y alquilan.

### Por comunidad autónoma (diez con más constituciones)

| Comunidad | Sociedades | Comercio | Construcción | Inmobiliaria | Profesionales | Hostelería | Holding |
|---|---:|---:|---:|---:|---:|---:|---:|
{tabla_ca}

Todas las tablas, también por mes y para todas las comunidades, están en [`data/agregados/`](data/agregados/).

## Método

1. **Descarga** ([`src/descargar.py`](src/descargar.py)). El sumario diario de la [API de datos abiertos del BOE](https://www.boe.es/datosabiertos/) da los documentos de la sección A del BORME (uno por provincia y día). De cada documento se extraen los anuncios de **constitución** con su objeto social, provincia, municipio, fecha de inscripción y capital.
2. **Clasificación** ([`src/clasificar.py`](src/clasificar.py)), por capas, de más a menos fiable:
   - el **código CNAE** escrito en el objeto social (en el {coma(res['metodo']['cnae'])} % de los casos: la Ley 14/2013 prevé indicar el código de la actividad principal);
   - el **título oficial de una actividad CNAE** que aparece literal en el texto ({coma(res['metodo']['titulo'])} %);
   - la detección de **sociedades holding y patrimoniales** ({coma(res['metodo']['holding'])} %);
   - **palabras clave** por sector, mandando la actividad que se menciona primero ({coma(res['metodo']['palabras'])} %).

   Se usan las dos versiones de la clasificación de actividades del INE: [CNAE-2009](data/cnae2009.csv) y [CNAE-2025](data/cnae2025.csv), en vigor desde 2025. Las divisiones de 2 cifras se agrupan en sectores legibles, con tres ajustes respecto a las secciones oficiales: las **holding** (64.2) van aparte de las finanzas; la **promoción inmobiliaria** (41.10 en CNAE-2009) va con inmobiliaria y no con construcción; y los **talleres y reparaciones** (45.2 en CNAE-2009, división 95 en CNAE-2025) van aparte del comercio, con el que la CNAE-2009 los agrupa.
3. **Agregación** ([`src/analizar.py`](src/analizar.py)) e **informe** ([`src/informe.py`](src/informe.py)).

## Validación

La clasificación se revisó a mano sobre muestras aleatorias de 100 sociedades ([`src/validar.py`](src/validar.py)):

- Una primera muestra sirvió para ajustar las reglas.
- Una segunda, no vista, dio **87 correctas, 4 dudosas y 9 errores**. Los errores tenían causas sistemáticas (por ejemplo, la reparación de vehículos, que la CNAE-2025 mueve a otra división) y se corrigieron.
- Una tercera muestra, no vista, con las reglas finales: **97 correctas, 2 dudosas y 1 error**. Está en [`data/validacion.csv`](data/validacion.csv) con la etiqueta de cada fila.

Limitaciones: la actividad declarada en el objeto social no siempre es la que la empresa acaba ejerciendo; las fechas son de publicación en el BORME, no de firma de la escritura; y agosto y noviembre están incompletos (del 26 de agosto al 25 de noviembre).

## Privacidad

Solo se guardan datos de la sociedad. El bloque de nombramientos, con nombres de personas, se descarta antes de procesar nada, y del capital solo se conserva el importe (el BORME puede añadir el nombre del socio único). El repositorio publica **solo agregados**: ni nombres de sociedades ni de personas. Los datos descargados se quedan en local (`data/cache/` y `data/constituciones.jsonl` están en `.gitignore`).

## Reproducirlo

```bash
uv sync
uv run src/descargar.py 2026-08-26 2026-11-25   # unos 75 minutos, con pausa entre peticiones al BOE
uv run src/analizar.py
uv run src/informe.py
uv run src/validar.py 100 31337                 # muestra para revisar a mano
```

## Fuentes y licencia

- Datos: Agencia Estatal Boletín Oficial del Estado, [BORME](https://www.boe.es/diario_borme/), reutilizados según sus [condiciones de reutilización](https://www.boe.es/informacion/aviso_legal/index.php#reutilizacion).
- Clasificaciones CNAE-2009 y CNAE-2025: [Instituto Nacional de Estadística](https://www.ine.es/).
- Código: licencia MIT.
"""

(RAIZ / "README.md").write_text(README)
print("README.md actualizado")
