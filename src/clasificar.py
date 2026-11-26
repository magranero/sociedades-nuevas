"""Clasifica cada sociedad por su actividad principal y mide la amplitud de su objeto social.

Capas, de más a menos fiable:
  1. Código CNAE escrito en el objeto social (p. ej. «CNAE 4121», «Actividad principal: 6220»).
  2. Título oficial de una actividad CNAE que aparece literal en el texto («Restaurantes», «Comercio al por menor de…»).
  3. Sociedades holding y patrimoniales (tenencia de participaciones, gestión de patrimonio).
  4. Palabras clave por sector. Manda la actividad que se menciona primero: es la que el fundador escribe al principio.

Amplitud: cuántos sectores distintos aparecen en el objeto social. Un objeto «amplio» (4 o más sectores) suele
ser una lista de actividades para no tener que modificar los estatutos más adelante, no una empresa que haga
de todo; por eso se separa la actividad principal (lo primero que se menciona) de la amplitud.
"""
import csv
import re
import unicodedata
from dataclasses import dataclass
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent


def normal(t: str) -> str:
    t = unicodedata.normalize("NFD", t.lower())
    t = "".join(c for c in t if unicodedata.category(c) != "Mn")
    return re.sub(r"\s+", " ", re.sub(r"[^a-z0-9ñ ]", " ", t)).strip()


# Sectores legibles a partir de las divisiones CNAE (2 cifras).
SECTORES = {
    "agro": ("Agricultura, ganadería y pesca", range(1, 10)),
    "industria": ("Industria y fabricación", range(10, 34)),
    "energia": ("Energía, agua y residuos", range(35, 40)),
    "construccion": ("Construcción e instalaciones", range(41, 44)),
    "comercio": ("Comercio", range(45, 48)),
    "transporte": ("Transporte y logística", range(49, 54)),
    "hosteleria": ("Hostelería y alojamiento", range(55, 57)),
    "tecnologia": ("Tecnología, información y medios", range(58, 64)),
    "finanzas": ("Finanzas y seguros", range(64, 67)),
    "inmobiliaria": ("Inmobiliaria", range(68, 69)),
    "profesionales": ("Servicios profesionales y técnicos", range(69, 76)),
    "servicios_empresa": ("Servicios a empresas", range(77, 83)),
    "educacion": ("Educación y formación", range(85, 86)),
    "salud": ("Salud y servicios sociales", range(86, 89)),
    "ocio": ("Ocio, cultura y deporte", range(90, 94)),
    "talleres": ("Talleres y reparación", range(95, 96)),
    "personales": ("Servicios personales (estética, peluquería…)", range(94, 97)),
}
HOLDING = "holding"
NOMBRES = {k: v[0] for k, v in SECTORES.items()} | {HOLDING: "Holding y gestión de patrimonio", "sin_clasificar": "Sin pista suficiente"}


def sector_de_division(div: int) -> str | None:
    return next((k for k, (_, r) in SECTORES.items() if div in r), None)


def sector_de_codigo(cod: str) -> str | None:
    if cod.startswith("642") or cod.startswith("643"):
        return HOLDING
    if cod[:3] == "452" or cod[:2] == "95":
        return "talleres"  # talleres de vehículos (45.2 en CNAE-2009, 95.3 en CNAE-2025) y otras reparaciones (95)
    if cod == "4110":
        return "inmobiliaria"  # promoción inmobiliaria: CNAE-2009 la pone en construcción; para el lector es inmobiliaria
    return sector_de_division(int(cod[:2]))


# Títulos CNAE de 4 cifras, normalizados, de más largo a más corto (para que gane el más específico).
TITULOS: list[tuple[str, str]] = []
CODIGOS: set[str] = set()
# Se cargan las dos versiones: CNAE-2009 y CNAE-2025 (en vigor desde 2025; mantiene la numeración de divisiones).
for version in ("cnae2009.csv", "cnae2025.csv"):
    with open(RAIZ / "data" / version) as f:
        for fila in csv.DictReader(f):
            if len(fila["codigo"]) == 4 and fila["codigo"].isdigit():
                CODIGOS.add(fila["codigo"])
                t = normal(fila["titulo"])
                if len(t) >= 12 and (t, fila["codigo"]) not in TITULOS:  # títulos muy cortos dan falsos positivos
                    TITULOS.append((t, fila["codigo"]))
TITULOS.sort(key=lambda x: -len(x[0]))

# Palabras clave (sobre texto normalizado, sin tildes). «Fuertes»: indican sector por sí solas.
CLAVES = {
    "construccion": r"construcc|edificac|albanil|reformas?\b|rehabilitac|obra civil|obras\b|demolic|excavac|fontaner|electricidad|instalaciones? electric|climatizac|calefacc|carpinteria|cerrajer|pintura y|pintores|aislamiento|impermeabiliz|placas solares",
    "inmobiliaria": r"actividad inmobiliaria|(compraventa|adquisicion|promocion)[^.;]{0,60}(inmuebles|fincas)|inmobiliari|inmuebles|arrendamiento de (viviendas|locales|inmuebles|bienes)|alquiler de (viviendas|locales|inmuebles)|promocion inmobiliaria|compraventa de (fincas|viviendas|inmuebles)|fincas rusticas|\bsolares\b",
    "hosteleria": r"establecimientos? de restauracion|restauracion colectiva|puestos de comida|comedores|restaurant|\bbares?\b|cafeter|hosteler|catering|alojamiento|hotel|hostal|apartamentos turistic|viviendas? de uso turistic|vivienda turistica|albergue|camping|comidas|bebidas",
    "tecnologia": r"\bdrones\b|plataformas? tecnologic|soluciones digitales|software|informatic|programac|aplicaciones (moviles|informaticas|web)|desarrollo web|paginas web|plataformas? digital|inteligencia artificial|telecomuni?c|\bedicion|audiovisual|produccion (de )?(video|cine|contenido)|videojuego|ciberseguridad|hosting",
    "profesionales": r"investigacion,? desarrollo|\bi d i\b|consultor|asesor|asesoramiento|ingenieria|arquitectura|juridic|abogad|abogacia|contabilidad|fiscal|auditor|gestoria|publicidad|marketing|diseno grafico|diseno de interiores|fotograf|traduccion|investigacion|veterinari|estudios de mercado|relaciones publicas",
    "servicios_empresa": r"alquiler (directo |temporal |operativo )?de (autocaravanas|coches|furgonetas|motocicletas|vehiculos|maquinaria|equipos|baterias)|sin conductor|limpieza|seguridad privada|vigilancia|agencias? de viajes|alquiler de (vehiculos|maquinaria|equipos|coches)|renting|trabajo temporal|seleccion de personal|centros? de llamadas|organizacion de (eventos|convenciones)|jardineria|mantenimiento de edificios|servicios administrativos",
    "transporte": r"transporte|mensajeria|paqueteria|logistic|almacenaje|almacenamiento|mudanzas|\btaxis?\b|vtc|reparto|distribucion de mercancias",
    "salud": r"clinic|servicios sanitarios|centros? sanitari|asistencia sanitaria|actividades sanitarias|\bmedic(o|a|os|as)\b|medicina|dental|odontolog|fisioterap|psicolog|enfermer|farmac|(?<!fibra )\bopticas?\b|podolog|nutricion|residencias? (de|para) (mayores|ancianos|personas)|geriatr|asistencia (social|domiciliaria)|atencion a la dependencia|personas dependientes|cuidado de (personas|mayores)",
    "personales": r"peluquer|estetic|belleza|barberia|tatuaje|manicura|masaje|\bspa\b|bienestar|lavanderia|tintoreria|funerari",
    "educacion": r"educac|ensenanza|\bformacion|academia|escuela|guarderia|\bclases\b|idiomas|autoescuela|\bcursos\b",
    "ocio": r"deport|gimnas|fitness|\bocio\b|espectacul|artistic|music|cultural|eventos|museo|\bjuegos?\b|apuestas|parque|ludoteca",
    "agro": r"agricol|agricultura|ganader|cultivo|explotacion agraria|\bpesca\b|acuicultura|forestal|viticultura|olivar|apicultura|semillas",
    "industria": r"reparacion,? (revision,? )?(y )?mantenimiento (preventivo y correctivo )?de maquinaria|fabricacion|elaboracion de|manufactur|industrial|taller de|carpinteria metalica|metalurg|textil|confeccion|imprenta|artes graficas|envasado|transformacion de",
    "energia": r"energia|renovable|fotovoltaic|\bsolar\b|eolic|generacion de electricidad|gestion de residuos|reciclaje|tratamiento de aguas|biomasa|hidrogeno",
    "finanzas": r"(?<!no )(?<!salvo el )(?<!excepto el )(?<!excluido el )financier|seguros|correduria|credito|inversion en|capital riesgo|criptoactiv|prestamos",
    "comercio": r"(comercializacion|compraventa|compra venta|venta|distribucion|importacion|exportacion)( y [a-z]+)?( al por (mayor|menor))? de (toda clase de |todo tipo de )?(productos|articulos|bienes(?! inmuebles| inmobiliarios| raices)|mercancias|prendas|alimentos|maquinaria|equipos|recambios|materiales|muebles|vinos)|comercio,? (tanto )?al (por )?(menor|mayor)|tienda|venta al por|venta minorista|venta mayorista|venta online|comercio electronico|e commerce|importacion|exportacion|supermercado|ferreteria|concesionario|vehiculos de motor",
    "talleres": r"reparacion (y mantenimiento )?(integral )?(de )?(toda clase de )?(vehiculos|automoviles|motocicletas|ordenadores|electrodomesticos|moviles)|reparacion y mantenimiento de vehiculos|mantenimiento integral (y )?mecanica|chapa y pintura|taller mecanico|talleres? de (reparacion|automocion)|neumaticos",
}
# «Débiles»: aparecen en casi cualquier objeto social; solo cuentan si no hay nada más.
DEBILES = {"comercio": r"comercializacion|compraventa|compra venta|venta de|distribucion"}
HOLDING_RE = re.compile(
    r"tenencia[^.;]{0,80}(acciones|participaciones|valores)|participaciones sociales|acciones y participaciones|valores mobiliarios|titulos valores|fondos propios de entidades|sociedad holding|sociedad(es)? holding|holding y|sociedades participadas|gestion de participaciones|direccion y gestion de participaciones|tenencia[^.;]{0,80}(bienes, derechos|activos)|participacion (por cuenta propia )?en (otras )?sociedades|adquisicion de (acciones|participaciones)|gestion de carteras|gestion (de su )?patrimonio|patrimonio (mobiliario|inmobiliario|empresarial)"
)
CNAE_RE = re.compile(r"(?<!\d)(\d{2})[.\s]?(\d{2})(?!\d)")


@dataclass
class Clasificacion:
    principal: str
    metodo: str  # cnae | titulo | holding | palabras | sin_pista
    sectores: list[str]  # todos los sectores que aparecen, en orden de aparición

    @property
    def amplitud(self) -> str:
        n = len(self.sectores)
        return "sin_pista" if n == 0 else "especifico" if n == 1 else "varias" if n <= 3 else "amplio"


def codigos_cnae(texto: str) -> list[str]:
    # Solo se aceptan cifras que vienen cerca de «CNAE» o «actividad principal» y existen en la lista oficial.
    out = []
    for m in re.finditer(r"cnae|c n a e|actividad principal|codigo", texto):
        for c in CNAE_RE.finditer(texto[m.end() : m.end() + 40]):
            cod = c.group(1) + c.group(2)
            if cod in CODIGOS and cod not in out:
                out.append(cod)
    return out


def apariciones(t: str) -> dict[str, int]:
    """Primera posición en el texto de cada sector (títulos CNAE y palabras clave fuertes)."""
    pos: dict[str, int] = {}

    def anotar(sector, i):
        if sector and (sector not in pos or i < pos[sector]):
            pos[sector] = i

    for titulo, cod in TITULOS:
        i = t.find(titulo)
        if i >= 0:
            anotar(sector_de_codigo(cod), i)
    for sector, patron in CLAVES.items():
        m = re.search(patron, t)
        if m:
            anotar(sector, m.start())
    return pos


def clasificar(objeto: str) -> Clasificacion:
    t = normal(objeto)
    pos = apariciones(t)
    m_hold = HOLDING_RE.search(t)
    if m_hold:
        pos.setdefault(HOLDING, m_hold.start())
    sectores = sorted(pos, key=pos.get)
    if not sectores and re.fullmatch(r"\d{2} ?\d{2}", t) and t.replace(" ", "") in CODIGOS:
        s = sector_de_codigo(t.replace(" ", ""))  # el objeto social es solo un código CNAE
        return Clasificacion(s, "cnae", [s]) if s else Clasificacion("sin_clasificar", "sin_pista", [])
    if not sectores:
        m = re.search(DEBILES["comercio"], t)
        if m:
            return Clasificacion("comercio", "palabras", ["comercio"])
        return Clasificacion("sin_clasificar", "sin_pista", [])

    codigos = codigos_cnae(t)
    if codigos:
        principal = sector_de_codigo(codigos[0])
        if principal == "finanzas" and m_hold and m_hold.start() < 200:
            principal = HOLDING  # gestión de participaciones con un código financiero genérico
        if principal and principal not in sectores:
            sectores.insert(0, principal)
        return Clasificacion(principal or sectores[0], "cnae", sectores)

    # «Actividad principal: …» manda sobre el orden de aparición.
    m = re.search(r"actividad principal (es )?(la de )?", t)
    if m:
        resto = t[m.end() : m.end() + 160]
        candidatos = apariciones(resto)
        if candidatos:
            return Clasificacion(min(candidatos, key=candidatos.get), "titulo", sectores)

    # Holding en las primeras líneas: es una sociedad patrimonial aunque luego enumere más actividades.
    if m_hold and m_hold.start() < 200:
        return Clasificacion(HOLDING, "holding", sectores)

    primero = sectores[0]
    metodo = "titulo" if any(t.find(tit) == pos[primero] for tit, _ in TITULOS) else "palabras"
    return Clasificacion(primero, metodo, sectores)
