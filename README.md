# Sociedades nuevas en España

Qué tipo de empresas se crean en España, leídas del **BORME** (Boletín Oficial del Registro Mercantil) y clasificadas por su actividad.

**29.852 sociedades** constituidas en las 52 provincias entre el **26 de agosto y el 25 de noviembre de 2026** (fecha de publicación en el BORME).

Lo publica [Mario Granero](https://automatizar.net/) como base de la [guía de casos de uso de IA para pymes](https://automatizar.net/guia-ia-pymes) y de un marco de adopción de IA en la empresa.

## Resultados

### Por actividad principal

| Sector | Sociedades | % | Arrancan con más de 3.000 € de capital |
|---|---:|---:|---:|
| Comercio | 4.213 | 14,1 % | 22,7 % |
| Construcción e instalaciones | 4.207 | 14,1 % | 23,6 % |
| Inmobiliaria | 3.374 | 11,3 % | 26,0 % |
| Servicios profesionales y técnicos | 2.835 | 9,5 % | 19,4 % |
| Hostelería y alojamiento | 2.807 | 9,4 % | 23,4 % |
| Holding y gestión de patrimonio | 2.121 | 7,1 % | 36,9 % |
| Tecnología, información y medios | 2.079 | 7,0 % | 16,9 % |
| Servicios a empresas | 1.275 | 4,3 % | 21,0 % |
| Industria y fabricación | 1.253 | 4,2 % | 31,7 % |
| Transporte y logística | 1.046 | 3,5 % | 42,2 % |
| Ocio, cultura y deporte | 909 | 3,0 % | 21,3 % |
| Salud y servicios sociales | 697 | 2,3 % | 31,8 % |
| Agricultura, ganadería y pesca | 661 | 2,2 % | 33,2 % |
| Sin pista suficiente | 576 | 1,9 % | 27,1 % |
| Educación y formación | 487 | 1,6 % | 22,4 % |
| Servicios personales (estética, peluquería…) | 451 | 1,5 % | 21,1 % |
| Finanzas y seguros | 392 | 1,3 % | 26,8 % |
| Talleres y reparación | 294 | 1,0 % | 28,2 % |
| Energía, agua y residuos | 175 | 0,6 % | 17,4 % |

Los cinco primeros sectores suman el 58,4 % de las sociedades nuevas. Las holding y patrimoniales, el transporte y la industria son las que más a menudo arrancan con un capital superior al mínimo; la mediana del capital es de 3.000 € en todos los sectores.

### El «objeto social amplio»

Muchos objetos sociales enumeran actividades de varios sectores. Eso no significa que la empresa no tenga una actividad clara: casi siempre la primera actividad, o la que se declara como principal, es la que define el negocio, y el resto se añade para no tener que modificar los estatutos más adelante. Por eso este estudio separa dos cosas: **la actividad principal** y **la amplitud** (cuántos sectores distintos aparecen en el objeto social).

| Amplitud del objeto social | Sociedades | % |
|---|---:|---:|
| Un solo sector | 13.917 | 46,6 % |
| 2 o 3 sectores | 13.695 | 45,9 % |
| 4 o más sectores («amplio») | 1.664 | 5,6 % |
| Sin pista suficiente | 576 | 1,9 % |

Solo un **1,9 %** no deja pista de su actividad (objetos vacíos de contenido, como «Artículo 2», o redacciones muy genéricas). Los objetos «amplios», con cuatro o más sectores, son el **5,6 %**, y su actividad principal es sobre todo:

| Actividad principal de los objetos amplios | % de los amplios |
|---|---:|
| Construcción e instalaciones | 22,1 % |
| Comercio | 13,3 % |
| Hostelería y alojamiento | 8,8 % |
| Servicios a empresas | 8,4 % |
| Servicios profesionales y técnicos | 7,4 % |
| Inmobiliaria | 6,4 % |

La combinación más frecuente en los objetos con varios sectores es **construcción + inmobiliaria**: promotoras que construyen, reforman, compran, venden y alquilan.

### Por comunidad autónoma (diez con más constituciones)

| Comunidad | Sociedades | Comercio | Construcción | Inmobiliaria | Profesionales | Hostelería | Holding |
|---|---:|---:|---:|---:|---:|---:|---:|
| Comunidad de Madrid | 6.539 | 13,5 % | 11,8 % | 11,2 % | 11,4 % | 7,0 % | 9,6 % |
| Cataluña | 5.714 | 16,2 % | 15,4 % | 10,1 % | 10,9 % | 7,7 % | 6,7 % |
| Andalucía | 5.010 | 14,7 % | 13,3 % | 13,1 % | 7,8 % | 11,0 % | 5,5 % |
| Comunitat Valenciana | 3.998 | 16,0 % | 14,9 % | 12,1 % | 9,0 % | 9,1 % | 7,1 % |
| Canarias | 1.193 | 11,1 % | 10,7 % | 11,0 % | 7,5 % | 13,8 % | 3,7 % |
| Galicia | 1.126 | 13,1 % | 14,8 % | 8,3 % | 7,9 % | 12,4 % | 7,3 % |
| Illes Balears | 1.016 | 8,4 % | 26,0 % | 13,9 % | 9,5 % | 10,4 % | 5,0 % |
| País Vasco | 875 | 12,5 % | 11,5 % | 12,7 % | 10,6 % | 11,0 % | 7,0 % |
| Región de Murcia | 825 | 13,9 % | 12,6 % | 12,2 % | 8,0 % | 8,7 % | 7,8 % |
| Castilla-La Mancha | 822 | 14,4 % | 16,3 % | 8,6 % | 6,4 % | 9,7 % | 4,7 % |

Todas las tablas, también por mes y para todas las comunidades, están en [`data/agregados/`](data/agregados/).

## Método

1. **Descarga** ([`src/descargar.py`](src/descargar.py)). El sumario diario de la [API de datos abiertos del BOE](https://www.boe.es/datosabiertos/) da los documentos de la sección A del BORME (uno por provincia y día). De cada documento se extraen los anuncios de **constitución** con su objeto social, provincia, municipio, fecha de inscripción y capital.
2. **Clasificación** ([`src/clasificar.py`](src/clasificar.py)), por capas, de más a menos fiable:
   - el **código CNAE** escrito en el objeto social (en el 31,4 % de los casos: la Ley 14/2013 prevé indicar el código de la actividad principal);
   - el **título oficial de una actividad CNAE** que aparece literal en el texto (27,0 %);
   - la detección de **sociedades holding y patrimoniales** (5,7 %);
   - **palabras clave** por sector, mandando la actividad que se menciona primero (34,0 %).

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
