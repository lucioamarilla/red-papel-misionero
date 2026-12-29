#!/usr/bin/env python3
# ===========================================================================
# entregables.py — arma la carpeta ENTREGABLES/ de la resolución AE2.
#
# Convierte todo el material del kit a los tres formatos de entrega:
#
#   documentos/*.md          -> documentos/*.pdf     (pandoc -> HTML -> Chrome)
#   configs/*.txt y *.md     -> configuraciones/*.pdf
#   *.csv                    -> tablas/*.csv  +  tablas/*.pdf
#   12_DIAGRAMA...(.pdf)     -> diagramas/*.pdf       (copia)
#   13_ETIQUETAS...(.html)   -> etiquetas/*.html      (copia) + *.pdf
#   —                        -> 00_INDICE.pdf
#
# El HTML intermedio usa tools/entregables.css, que replica el estilo de
# 06_TABLA_PUERTOS_AE2.html: azul #0b6ea8, tablas con cabecera azul y filas
# alternas, DejaVu Sans y DejaVu Sans Mono. No hace falta instalar nada:
# usa pandoc y el Chromium que ya están en el sistema.
#
#   python3 tools/entregables.py            # arma todo
#   python3 tools/entregables.py --indice   # rehace sólo el índice
# ===========================================================================
import csv
import html
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

KIT = Path(__file__).resolve().parent.parent        # .../AE2_Resolucion
OUT = KIT / "ENTREGABLES"
CSS = Path(__file__).resolve().parent / "entregables.css"
CHROME = shutil.which("chromium") or shutil.which("chromium-browser") \
    or shutil.which("google-chrome")
# El Chromium es un snap de Strict confinement: no ve los directorios ocultos de
# $HOME (ni /tmp, que es privado), así que el perfil y los temporales van en un
# directorio visible que se borra al terminar.
BASURA = Path.home() / "tmp_render_entregables"
MANIFIESTO = Path(__file__).resolve().parent / ".entregables_manifiesto.json"
PERFIL = BASURA / "perfil"

SUBTITULO = ("&laquo;Papel Misionero&raquo; &mdash; AE2, Actividad de Evaluaci&oacute;n 2 &middot; "
             "Dise&ntilde;o de Red de Datos y Cableado Estructurado &middot; "
             "Ingenier&iacute;a en Sistemas &middot; "
             "Universidad de la Cuenca del Plata &middot; Integrante: Lucio Amarilla")

# Extensiones de pandoc: lo que usan estos documentos y nada m&aacute;s.
PANDOC_FROM = ("markdown+pipe_tables+fenced_code_blocks+strikeout"
               "+autolink_bare_uris+raw_html+backtick_code_blocks")


# ============================================================ 1. manifiesto
# (origen, subcarpeta de salida, orientacion, consigna, descripcion para el índice)
# La orientacion se autodetecta por el ancho de las tablas, salvo que se fuerce.
DOCS = [
    ("README.md", "documentos", None, "todas",
     "Portada del kit: las seis consignas, qu&eacute; cambi&oacute; respecto de AE1 y "
     "los n&uacute;meros de control."),
    ("10_CAMBIOS_vs_AE1.md", "documentos", None, "todas",
     "Qu&eacute; cambia de AE1 a AE2, por qu&eacute;, y los cuatro errores a evitar al montar."),
    ("00_TUTORIAL_MAESTRO_AE2.md", "documentos", None, "todas",
     "El tutorial &uacute;nico: los 13 pasos de armado, las configuraciones embebidas, "
     "las conexiones y los comandos de verificaci&oacute;n con su salida esperada."),
    ("09_GUIA_ARMADO_AE2.md", "documentos", None, "1",
     "Gu&iacute;a de armado por fases, con verificaci&oacute;n obligatoria en cada paso."),
    ("00_INVENTARIO_AE2.md", "documentos", None, "1",
     "Los 19 equipos de red, sus modelos de Packet Tracer y el orden de armado."),
    ("07_STP_RSTP.md", "documentos", None, "2",
     "Los cuatro enlaces de respaldo, la ra&iacute;z, los costos, los roles esperados "
     "y la medici&oacute;n de STP contra RSTP."),
    ("11_DELTA_SGTE_D09.md", "documentos", None, "2",
     "El ducto nuevo de B&aacute;sculas y el delta exacto de la planilla de materiales."),
    ("04_ETIQUETADO.md", "documentos", None, "3",
     "Nomenclatura de etiquetas, colores por VLAN y procedimiento de aplicaci&oacute;n."),
    ("02_PLAN_DATOS_AE2.md", "documentos", None, "4 y 6",
     "VLANs, subredes, gateways en subinterfaz, DHCP, tabla de rutas y NAT."),
    ("06_TABLA_PUERTOS_AE2.md", "documentos", None, "4 y 5",
     "Los 135 puertos de trabajo con VLAN, tipo, equipo, patchera y rol de Spanning Tree."),
    ("08_PLAN_PRUEBAS_AE2.md", "documentos", None, "todas",
     "Diez bloques de prueba en el orden de las consignas, con la salida esperada."),
    ("14_ADAPTADOR_PT9.md", "documentos", None, "&mdash;",
     "Adaptaci&oacute;n del kit a tu versi&oacute;n de Packet Tracer: qu&eacute; modelos "
     "elegir y c&oacute;mo leer los nombres de puerto."),
]

TABLAS = [
    ("01_CABLEADO_AE2.csv", "1", "Las 159 conexiones con origen, puerto, destino, puerto, "
                                 "medio en Packet Tracer, medio real y distancia."),
    ("03_MAPA_PUERTOS_AE2.csv", "4 y 5", "Los 135 puertos de trabajo con VLAN, tipo, equipo, "
                                         "etiqueta de roseta, patchera, alimentaci&oacute;n e IP."),
    ("05_ETIQUETAS_AE2.csv", "3", "Las 135 etiquetas con los dos extremos, la patchera, "
                                  "el color y el color de VLAN."),
    ("06_MATRIZ_TRUNKS_AE2.csv", "2, 4 y 5", "Los 153 puertos de red y de acceso con su modo, "
                                              "VLANs, ducto y rol de STP."),
]

CONFIGS_TXT = [
    ("R1-INTERVLAN.txt", "6", "Router de interconexi&oacute;n inter-VLAN"),
    ("R1-EDGE.txt", "&mdash;", "Router de borde (ISP A)"),
    ("ISP-A.txt", "&mdash;", "Router del proveedor A"),
    ("ISP-B.txt", "&mdash;", "Router del proveedor B"),
    ("ASA5505.txt", "&mdash;", "Firewall perimetral"),
    ("SW-CORE-MDF.txt", "2, 4 y 5", "Switch core del MDF, ahora en L2 puro"),
    ("SW-ADM-A.txt", "4 y 5", "Banco 1 de Administraci&oacute;n"),
    ("SW-ADM-B.txt", "4 y 5", "Banco 2 de Administraci&oacute;n, con uplink de respaldo"),
    ("SW-PROD-A.txt", "4 y 5", "Banco 1 de Producci&oacute;n"),
    ("SW-PROD-B.txt", "4 y 5", "Banco 2 de Producci&oacute;n, con uplink de respaldo"),
    ("SW-ACPIO.txt", "4 y 5", "IDF de Acopio"),
    ("SW-CALID.txt", "4 y 5", "IDF de Control de Calidad"),
    ("SW-EMPAQ.txt", "4 y 5", "IDF de Empaque"),
    ("SW-GUARD.txt", "2, 4 y 5", "IDF de Guardias, con uplink de respaldo"),
    ("SW-RECEP.txt", "4 y 5", "IDF de Recepci&oacute;n"),
    ("SW-BASCU.txt", "2, 4 y 5", "IDF de B&aacute;sculas, con uplink de respaldo"),
]

CONFIGS_MD = [
    ("ENDPOINTS.md", "todas", "C&oacute;mo se configuran los 135 equipos finales en Packet Tracer"),
    ("CALL_AGENT.md", "6", "La central IP emulada y los tel&eacute;fonos"),
    ("PATCHERAS.md", "3", "La vista de rack de las 10 patcheras"),
]


# ============================================================ 2. utilidades
def aviso(msg: str):
    print(msg, flush=True)


def esc(s: str) -> str:
    return html.escape(s, quote=False)


def chrome_pdf(html_path: Path, pdf_path: Path):
    """Imprime un HTML local a PDF con el Chromium headless del sistema.

    El Chromium es un snap: no puede escribir en /tmp (que es privado) ni
    tomar el perfil de otro sitio, as&iacute; que el perfil y la salida
    provisional vivan bajo $HOME.
    """
    PERFIL.mkdir(parents=True, exist_ok=True)
    tmp = BASURA / "tmp"
    tmp.mkdir(parents=True, exist_ok=True)
    destino = tmp / (pdf_path.stem + ".pdf")
    cmd = [CHROME, "--headless=new", "--disable-gpu", "--no-sandbox",
           "--disable-extensions", "--disable-dev-shm-usage",
           "--no-pdf-header-footer", "--run-all-compositor-stages-before-draw",
           "--virtual-time-budget=8000",
           "--user-data-dir=%s" % PERFIL,
           "--print-to-pdf=%s" % destino,
           "file://%s" % html_path]
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=300)
    if not destino.exists() or destino.stat().st_size < 900:
        raise RuntimeError("Chromium no generó %s\n%s" % (destino, r.stderr[-1500:]))
    shutil.move(str(destino), str(pdf_path))
    destino.unlink(missing_ok=True)


def paginas(pdf: Path) -> int:
    """N&uacute;mero de p&aacute;ginas de un PDF, con ghostscript."""
    ruta = str(pdf).replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")
    r = subprocess.run(["gs", "-q", "-dNOSAFER", "-dNODISPLAY", "-c",
                        "(%s) (r) file runpdfbegin pdfpagecount = quit" % ruta],
                       capture_output=True, text=True, cwd=str(pdf.parent))
    try:
        return int(r.stdout.strip().split()[-1])
    except (ValueError, IndexError):
        return 0


def mediabox(pdf: Path):
    """[ancho, alto] en puntos, para verificar la orientación de cada hoja.

    Se lee con pdfinfo (poppler); el intérprete PDF de ghostscript no está
    compilado en esta instalación, así que no sirve para esto.
    """
    r = subprocess.run(["pdfinfo", str(pdf)], capture_output=True, text=True)
    m = re.search(r"Page size:\s+([\d.]+) x ([\d.]+)", r.stdout)
    return [float(m.group(1)), float(m.group(2))] if m else [0.0, 0.0]


def ancho_max_de_tablas(texto: str) -> int:
    """Cantidad m&aacute;xima de columnas de las tablas markdown del texto."""
    mx = 0
    for linea in texto.splitlines():
        s = linea.strip()
        if s.startswith("|") and s.count("|") >= 2 and not re.fullmatch(r"[\s|:-]+", s):
            mx = max(mx, s.count("|") - 1)
    return mx


def pandoc(texto: str) -> str:
    r = subprocess.run(["pandoc", "--from=" + PANDOC_FROM, "--to=html5",
                        "--wrap=none"], input=texto, capture_output=True, text=True)
    if r.returncode != 0:
        raise RuntimeError("pandoc falló: %s" % r.stderr[-800:])
    cuerpo = r.stdout.strip()
    # los bloques con lenguaje conocido (cisco, ios, text) son configuración:
    # van con la clase "cli", que usa un cuerpo más chico para que entre el
    # bloque entero en el ancho de la hoja.
    cuerpo = re.sub(r'<pre><code class="(?:sourceCode )?([^"]*)"',
                    lambda m: '<pre class="cli"><code class="%s"' % m.group(1), cuerpo)
    return cuerpo


def plantilla(cuerpo: str, titulo: str, apaisado: bool, pie_izq: str,
              pie_der: str, extra_head: str = "") -> str:
    css = CSS.read_text(encoding="utf-8")
    css = css.replace("__PAGE_SIZE__", "A4 landscape" if apaisado else "A4 portrait")
    css = css.replace("__PAGE_MARGINS__", "13mm 13mm 14mm 13mm" if apaisado
                      else "17mm 15mm 16mm 15mm")
    return """<!DOCTYPE html>
<html lang="es"%s>
<head>
<meta charset="utf-8">
<title>%s</title>
<style>
%s
</style>
%s
</head>
<body>
%s
<div class="pie"><div class="izq">%s</div><div class="der">%s</div></div>
</body>
</html>
""" % (' class="apaisado"' if apaisado else "", esc(titulo), css, extra_head, cuerpo,
       pie_izq, pie_der)


def guardar_html(nombre: str, contenido: str) -> Path:
    d = OUT / "_html"
    d.mkdir(parents=True, exist_ok=True)
    p = d / nombre
    p.write_text(contenido, encoding="utf-8")
    return p


def guardar_pdf(sub: str, nombre: str, contenido_html: str) -> Path:
    """Escribe el HTML intermedio y lo imprime a PDF."""
    d = OUT / sub
    d.mkdir(parents=True, exist_ok=True)
    h = guardar_html(nombre.replace(".pdf", ".html"), contenido_html)
    p = d / nombre
    chrome_pdf(h, p)
    return p


# Cabeceras de los CSV tal como se imprimen. Los nombres de campo del kit son
# largos ("etiqueta_roseta_periscopio") y con 15 o 18 columnas la tabla queda
# ilegible, así que en el PDF se abrevian; el CSV conserva los nombres originales.
CABECERAS = {
    "edificio": "Edificio", "switch": "Switch", "puerto": "Puerto", "vlan": "VLAN",
    "tipo": "Tipo", "nombre_dispositivo_pt": "Equipo PT", "descripcion": "Descripción",
    "etiqueta_roseta_periscopio": "Roseta", "etiqueta_patchera": "P° patchera",
    "patchera": "Patchera", "puerto_patchera": "N° patch.", "puesto": "Puesto",
    "alimentacion": "Alim.", "modo_ip": "Modo IP", "ip": "IP", "nota": "Nota",
    "etiqueta": "Etiqueta", "origen": "Origen", "puerto_origen": "P° origen",
    "destino": "Destino", "puerto_destino": "P° destino",
    "medio_en_packet_tracer": "Medio en PT", "medio_real_instalado": "Medio real",
    "distancia": "Distancia", "observacion": "Observación",
    "equipo": "Equipo", "modo": "Modo", "otro_extremo": "Otro extremo",
    "vlan_nativa_o_asignada": "VLAN nativa", "vlan_permitidas_o_seguridad": "VLANs perm.",
    "ducto_o_toma": "Ducto/toma", "largo": "Largo", "rol_spanning_tree": "Rol STP",
    "vlan_nombre": "VLAN", "sufijo_tipo": "Tipo", "servicio": "Servicio",
    "color_vlan": "Color", "rack": "Rack", "puerto_switch": "P° switch",
}


ANGOSTO = {"nombre_dispositivo_pt": "Equipo", "descripcion": "Descr.",
           "patchera": "Patch.", "etiqueta_patchera": "P° patch.",
           "puerto_switch": "P° sw.", "vlan_nombre": "VLAN", "color_vlan": "Color",
           "vlan_permitidas_o_seguridad": "VLANs", "medio_real_instalado": "Medio real",
           "medio_en_packet_tracer": "Medio PT", "otro_extremo": "Otro ext."}


def cabecera_larga(nombre: str, angosto: bool = False) -> str:
    """'puerto_patchera' -> 'N° patch.'; 'ip' -> 'IP'.

    Con angosto=True (tablas de más de 12 columnas) sebusca una abreviatura
    más corta todavía, porque a 18 columnas cualquier palabra se parte.
    """
    if angosto and nombre in ANGOSTO:
        return ANGOSTO[nombre]
    if nombre in CABECERAS:
        return CABECERAS[nombre]
    return nombre[:13].capitalize() if len(nombre) > 13 else nombre.capitalize()


# ============================================== 3. reescritura de referencias
# Los .md del kit nombran los archivos como "../03_MAPA_PUERTOS_AE2.csv" o
# "configs/R1-INTERVLAN.txt". En la carpeta de entrega cada uno vive en otro
# lugar, as&iacute; que se reescriben las rutas para que el lector pueda seguirlas.
MAPA_SUBCARPETA = {
    "configs": "configuraciones",
    "tablas": "tablas",
    "diagramas": "diagramas",
    "etiquetas": "etiquetas",
}


def reescribe_rutas(texto: str, origen_rel: str) -> str:
    """Adapta las referencias entre archivos del kit a la carpeta ENTREGABLES."""
    profundidad = origen_rel.count("/")          # p.ej. "documentos/x.pdf" -> 1

    # 1. configurations:  configs/LO_QUE_SEA.txt|md  ->  ../configuraciones/LO_QUE_SEA.pdf
    texto = re.sub(r"configs/([A-Za-z0-9_.-]+?)\.(?:txt|md)\b",
                   r"../configuraciones/\1.pdf", texto)

    # 2. tablas:  03_MAPA_PUERTOS_AE2.csv  ->  ../tablas/03_MAPA_PUERTOS_AE2.csv
    for base, _, _ in TABLAS:
        texto = re.sub(r"(?:\.\./)?(%s)\.csv\b" % re.escape(Path(base).stem),
                       r"../tablas/\1.csv", texto)

    # 3. diagrama: cualquier extensión del maestro -> el PDF que se entrega
    texto = re.sub(r"(?:\.\./)?12_DIAGRAMA_TOPOLOGIA_AE2\.(?:svg|png|txt|pdf)\b",
                   "../diagramas/12_DIAGRAMA_TOPOLOGIA_AE2.pdf", texto)

    # 4. etiquetas imprimibles
    texto = re.sub(r"(?:\.\./)?13_ETIQUETAS_IMPRIMIBLES\.html\b",
                   "../etiquetas/13_ETIQUETAS_IMPRIMIBLES.html", texto)

    # 5. documentos:  09_GUIA_ARMADO_AE2.md -> 09_GUIA_ARMADO_AE2.pdf  (misma carpeta)
    for md, sub, _, _, _ in DOCS:
        texto = re.sub(r"(?:\.\./)?(%s)\.md\b" % re.escape(Path(md).stem),
                       r"\1.pdf", texto)

    # 6. el resto de los .md de la ra&iacute;z que no est&aacute;n en el manifiesto
    for p in sorted(KIT.glob("*.md")):
        texto = re.sub(r"(?:\.\./)?(%s)\.md\b" % re.escape(p.stem),
                       r"\1.pdf", texto)

    # 7. configs/*.md citados sin la carpeta (ENDPOINTS.md, PATCHERAS.md, ...)
    for md, _, _ in CONFIGS_MD:
        texto = re.sub(r"(?<![\w/])%s\.md\b" % re.escape(Path(md).stem),
                       "../configuraciones/%s.pdf" % Path(md).stem, texto)

    # 8. los globs "configs/SW-*.txt" y "configs/*.txt": en la entrega son
    #    la carpeta de configuraciones, un PDF por equipo
    texto = re.sub(r"configs/(?:SW-\*|\*)\.txt",
                   "../configuraciones/ (un PDF por equipo)", texto)

    return texto


def titulo_de_config(texto: str, respaldo: str) -> tuple:
    """Saca el t&iacute;tulo y el subt&iacute;tulo del banner inicial del .txt."""
    lineas = []
    for linea in texto.splitlines()[:6]:
        if linea.lstrip().startswith("!"):
            limpia = re.sub(r"^[!\s=_-]+|[!\s=_-]+$", "", linea).strip()
            if limpia and limpia not in lineas:
                lineas.append(limpia)
        elif lineas:
            break
    if not lineas:
        return respaldo, ""
    return lineas[0], " &middot; ".join(lineas[1:])


# ================================================== 4. generadores por tipo
def gen_documento(md: str, sub: str, orientacion, consigna: str, desc: str):
    src = KIT / md
    texto = src.read_text(encoding="utf-8")
    wide = ancho_max_de_tablas(texto) >= 7
    apaisado = wide if orientacion is None else (orientacion == "apaisado")
    cuerpo = pandoc(reescribe_rutas(texto, sub))
    # el # inicial del .md es el título: se queda, y abajo va la bajada de la resolución
    m = re.match(r"<h1[^>]*>(.*?)</h1>\s*", cuerpo, re.S)
    titulo = re.sub(r"<[^>]+>", "", m.group(1)) if m else src.stem
    cuerpo = re.sub(r"^<h1[^>]*>.*?</h1>\s*", "", cuerpo, count=1, flags=re.S)
    cab = '<h1>%s</h1><p class="sub">%s</p>' % (esc(titulo), SUBTITULO)
    pie = ('AE2 &laquo;Papel Misionero&raquo; &middot; %s' % esc(src.stem),
           "Consigna %s" % consigna if consigna != "&mdash;" else "")
    html_doc = plantilla(cab + cuerpo, titulo, apaisado, pie[0], pie[1])
    pdf = guardar_pdf(sub, src.stem + ".pdf", html_doc)
    return dict(pdf=pdf, titulo=titulo, desc=desc, consigna=consigna,
                apaisado=apaisado, ancho=ancho_max_de_tablas(texto))


def gen_config_txt(txt: str, consigna: str, respaldo: str):
    src = KIT / "configs" / txt
    texto = src.read_text(encoding="utf-8")
    titulo, sub = titulo_de_config(texto, respaldo)
    ficha = ('<table class="ficha">'
             '<tr><th>Equipo</th><td><b>%s</b></td></tr>'
             '<tr><th>Qu&eacute; es</th><td>%s</td></tr>'
             '<tr><th>Consigna</th><td>%s</td></tr>'
             '<tr><th>Archivo de origen</th><td>configs/%s</td></tr>'
             '<tr><th>C&oacute;mo se pega</th><td>CLI &rarr; <code>enable</code> '
             '(pide <code>enable secret</code>) &rarr; peg&aacute; el bloque completo y '
             'Enter. El <code>end</code> del final devuelve al modo exec.</td></tr>'
             '</table>' % (esc(src.stem), sub or "&mdash;",
                           consigna if consigna != "&mdash;" else "&mdash;", esc(txt)))
    cab = '<h1>%s</h1><p class="sub">%s</p>' % (esc(src.stem), SUBTITULO)
    cuerpo = cab + ficha + '<pre class="cli">%s</pre>' % esc(texto.rstrip("\n"))
    html_doc = plantilla(cuerpo, src.stem, False,
                         'AE2 &laquo;Papel Misionero&raquo; &middot; configuraci&oacute;n de %s'
                         % esc(src.stem),
                         "Consigna %s" % consigna if consigna != "&mdash;" else "")
    pdf = guardar_pdf("configuraciones", src.stem + ".pdf", html_doc)
    return dict(pdf=pdf, titulo=src.stem, desc=sub or respaldo, consigna=consigna,
                apaisado=False, ancho=0)


def gen_config_md(md: str, consigna: str, desc: str):
    src = KIT / "configs" / md
    texto = reescribe_rutas(src.read_text(encoding="utf-8"), "configuraciones")
    cuerpo = pandoc(texto)
    m = re.match(r"<h1[^>]*>(.*?)</h1>\s*", cuerpo, re.S)
    titulo = re.sub(r"<[^>]+>", "", m.group(1)) if m else src.stem
    cuerpo = re.sub(r"^<h1[^>]*>.*?</h1>\s*", "", cuerpo, count=1, flags=re.S)
    cab = '<h1>%s</h1><p class="sub">%s</p>' % (esc(titulo), SUBTITULO)
    html_doc = plantilla(cab + cuerpo, titulo, False,
                         'AE2 &laquo;Papel Misionero&raquo; &middot; %s' % esc(src.stem),
                         "Consigna %s" % consigna if consigna != "&mdash;" else "")
    pdf = guardar_pdf("configuraciones", src.stem + ".pdf", html_doc)
    return dict(pdf=pdf, titulo=titulo, desc=desc, consigna=consigna,
                apaisado=False, ancho=0)


def gen_csv(csv_name: str, consigna: str, desc: str):
    src = KIT / csv_name
    destino = OUT / "tablas"
    destino.mkdir(parents=True, exist_ok=True)
    shutil.copy2(src, destino / csv_name)          # el CSV se entrega tal cual
    with src.open(encoding="utf-8", newline="") as f:
        filas = list(csv.reader(f, delimiter=";"))
    cab, datos = filas[0], filas[1:]
    angosto = len(cab) > 12
    thead = "<tr>%s</tr>" % "".join(
        "<th>%s</th>" % esc(cabecera_larga(c, angosto)) for c in cab)
    cuerpo = "".join("<tr>%s</tr>" % "".join("<td>%s</td>" % esc(c) for c in fila)
                     for fila in datos)
    # El reparto de anchos lo hace el navegador según el contenido, y con 15 o 18
    # columnas eso deja una columna giantísima y varias de 8 pt. Se reparte acá,
    # con la raíz del contenido más largo de cada columna (comprime las diferencias)
    # y se fija con table-layout:fixed, para que el resultado sea el mismo siempre.
    anchos = []
    for j in range(len(cab)):
        largo = max([len(cab[j])] + [len(f[j]) for f in datos if j < len(f)])
        anchos.append(max(4.0, min(46.0, largo ** 0.5)))
    total = sum(anchos)
    colgroup = "<colgroup>%s</colgroup>" % "".join(
        '<col style="width:%.2f%%">' % (100.0 * a / total) for a in anchos)
    tabla = ('<table class="datos">%s<thead>%s</thead><tbody>%s</tbody></table>'
             % (colgroup, thead, cuerpo))
    titulo = csv_name.replace("_AE2.csv", "").replace("_", " ")
    cab_t = ('<h1>Tabla de %s</h1><p class="sub">%s</p>' % (esc(titulo.lower()), SUBTITULO))
    nota = ('<p class="nota">Origen: <code>%s</code> &middot; %d filas &middot; '
            'separador <code>;</code> &middot; se entrega tambi&eacute;n en CSV editable.</p>'
            % (esc(csv_name), len(datos)))
    html_doc = plantilla(cab_t + nota + tabla, csv_name, True,
                         'AE2 &laquo;Papel Misionero&raquo; &middot; %s' % esc(csv_name),
                         "Consigna %s" % consigna)
    pdf = guardar_pdf("tablas", csv_name.replace(".csv", ".pdf"), html_doc)
    return dict(pdf=pdf, titulo="Tabla de %s" % titulo.lower(), desc=desc,
                consigna=consigna, apaisado=True, ancho=len(cab))


def gen_copia(sub: str, origen: Path, nombre_destino: str) -> Path:
    d = OUT / sub
    d.mkdir(parents=True, exist_ok=True)
    destino = d / nombre_destino
    shutil.copy2(origen, destino)
    return destino


def gen_pdf_de_html_existente(origen_html: Path, nombre_pdf: str, titulo: str,
                               sub: str, pie: str):
    """Imprime a PDF un HTML que ya tiene su propio CSS (hoja de etiquetas)."""
    d = OUT / sub
    d.mkdir(parents=True, exist_ok=True)
    destino = d / nombre_pdf
    chrome_pdf(origen_html, destino)
    return destino


# ================================================================== 5. índice
def construir_indice(entradas: dict):
    """Arma 00_INDICE.pdf: portada, las seis consignas y el detalle de archivos."""
    def filas(items):
        out = []
        for e in items:
            out.append(
                "<tr><td><code>%s</code></td><td>%s</td><td>%s</td>"
                "<td class=\"der\">%s</td></tr>"
                % (Path(e["rel"]).name, e["desc"], e["consigna"],
                   ("%d p&aacute;g." % e["pag"]) if e["pag"] else
                   ("%d KB" % e.get("kb", 0))))
        return "".join(out)

    def tabla(items):
        cab = ('<table><thead><tr><th>Archivo</th><th>Qu&eacute; es</th>'
               '<th>Consigna</th><th class="der">Tama&ntilde;o</th></tr></thead>'
               '<tbody>%s</tbody></table>')
        return cab % filas(items)

    secciones = []
    for titulo, sub in (("Documentos", "documentos"),
                        ("Configuraciones de los equipos", "configuraciones"),
                        ("Tablas de trabajo", "tablas"),
                        ("Diagrama y etiquetas", "diagramas")):
        subs = (sub, sub + "_csv") if sub == "tablas" else (sub,)
        items = [e for e in entradas["items"] if e["sub"] in subs]
        if not items:
            continue
        secciones.append("<h2>%s</h2>%s" % (titulo, tabla(items)))

    etiquetas = [e for e in entradas["items"] if e["sub"] in ("etiquetas", "diagramas")]
    extra = '<h2 class="seccion">Diagrama y material de impresi&oacute;n</h2>' + tabla(etiquetas)

    portada = """
<div class="portada" style="page-break-after: always">
  <div class="linea"></div>
  <h1>Entregables AE2<br>&laquo;Papel Misionero&raquo;</h1>
  <p class="sub">Capa 2, redundancia y ruteo inter-VLAN<br>
  <b>__NARCHIVOS__ archivos &middot; todo en PDF, HTML y CSV &middot;
  __NPAGINAS__ p&aacute;ginas en total</b></p>
  <p class="meta"><b>Actividad de Evaluaci&oacute;n 2 &middot; Redes de Datos</b><br>
  Ingenier&iacute;a en Sistemas &middot; Universidad de la Cuenca del Plata<br>
  <b>Integrante: Lucio Amarilla</b></p>
  <h2>N&uacute;meros de control</h2>
  <table><tbody>
  <tr><th>Equipos de red</th><td>19 (4 routers + 1 firewall + 11 switches + 2 servidores + 1 Call Agent)</td></tr>
  <tr><th>Equipos finales</th><td>137 (135 activos + 2 hosts de Internet)</td></tr>
  <tr><th>Puertos de acceso</th><td>135 (41 PC + 39 tel&eacute;fonos + 8 impresoras + 33 c&aacute;maras + 14 AP)</td></tr>
  <tr><th>Patcheras de cobre</th><td>10 &middot; <b>137</b> tomas f&iacute;sicas</td></tr>
  <tr><th>Troncales</th><td>15 (12 uplinks al core + 2 internos + 1 al router)</td></tr>
  <tr><th>Conexiones</th><td>159 (24 de red + 135 de equipo final)</td></tr>
  <tr><th>Enlaces de respaldo</th><td>4 (2 anillos in-rack + 2 pares de fibra por traza separada)</td></tr>
  <tr><th>VLANs de datos</th><td>7 + la 999 de nativo &middot; 7 subinterfaz <code>dot1Q</code> en el router</td></tr>
  <tr><th>Pools de DHCP</th><td>4 (VLANs 10, 11, 20 y 40) &middot; 2 redes RFC 1918 de infraestructura</td></tr>
  </tbody></table>
</div>
<h2>Las seis consignas</h2>
<table>
<thead><tr><th>Consigna</th><th>Resuelto en</th></tr></thead>
<tbody>
<tr><td><b>1)</b> Topolog&iacute;a completa en Packet Tracer, cada puesto con su puerto exacto</td>
    <td>09_GUIA_ARMADO_AE2.pdf, 01_CABLEADO_AE2.pdf, 00_INVENTARIO_AE2.pdf,
        00_TUTORIAL_MAESTRO_AE2.pdf</td></tr>
<tr><td><b>2)</b> Enlaces redundantes, f&iacute;sicos y con STP/RSTP</td>
    <td>07_STP_RSTP.pdf, 06_MATRIZ_TRUNKS_AE2.pdf, 11_DELTA_SGTE_D09.pdf,
        12_DIAGRAMA_TOPOLOGIA_AE2.pdf</td></tr>
<tr><td><b>3)</b> Etiquetado en el lado terminal y en la patchera</td>
    <td>04_ETIQUETADO.pdf, 05_ETIQUETAS_AE2.pdf, 13_ETIQUETAS_IMPRIMIBLES.pdf,
        PATCHERAS.pdf</td></tr>
<tr><td><b>4)</b> VLANs en los dispositivos de capa 2</td>
    <td>02_PLAN_DATOS_AE2.pdf, 06_TABLA_PUERTOS_AE2.pdf, configuraciones/*.pdf</td></tr>
<tr><td><b>5)</b> Cada interfaz como acceso o trunk</td>
    <td>06_TABLA_PUERTOS_AE2.pdf, 06_MATRIZ_TRUNKS_AE2.pdf, configuraciones/*.pdf</td></tr>
<tr><td><b>6)</b> Router con subinterfaces para el ruteo inter-VLAN</td>
    <td>02_PLAN_DATOS_AE2.pdf, R1-INTERVLAN.pdf, ENDPOINTS.pdf, CALL_AGENT.pdf</td></tr>
</tbody></table>
<p class="nota">Los documentos son autocontenidos: el PDF &laquo;00_TUTORIAL_MAESTRO_AE2&raquo;
alcanza para montar y probar la topolog&iacute;a sin abrir nada m&aacute;s.</p>
<h2>Cr&eacute;ditos (s&oacute;lo para el laboratorio)</h2>
<table class="ficha"><tbody>
<tr><th>Habilitaci&oacute;n</th><td><code>PapelMisionero2026</code></td></tr>
<tr><th>Usuario SSH</th><td><code>netadmin</code> / <code>N3t4dm1n</code></td></tr>
<tr><th>Consola y vty</th><td><code>PapelMisionero2026</code></td></tr>
</tbody></table>
"""

    cuerpo = portada + "".join(secciones) + extra
    cuerpo = cuerpo.replace("__NARCHIVOS__", str(len(entradas["items"]) + 1))
    cuerpo = cuerpo.replace("__NPAGINAS__", str(sum(e["pag"] for e in entradas["items"]) + 4))
    html_doc = plantilla(cuerpo, "Índice de entregables", False,
                         "AE2 &laquo;Papel Misionero&raquo; &middot; &iacute;ndice de entregables",
                         "")
    p = guardar_pdf("", "00_INDICE.pdf", html_doc)
    return p


# ==================================================================== 6. main
def main():
    solo_indice = "--indice" in sys.argv
    if not CHROME:
        sys.exit("falta chromium: no se puede imprimir a PDF")
    OUT.mkdir(exist_ok=True)
    items = []

    def registrar(sub, nombre, **kw):
        pdf = OUT / sub / nombre
        items.append(dict(rel="%s/%s" % (sub, nombre) if sub else nombre,
                          desc=kw.get("desc", ""), consigna=kw.get("consigna", "&mdash;"),
                          pag=paginas(pdf), kb=max(1, pdf.stat().st_size // 1024),
                          sub=sub, apaisado=kw.get("apaisado")))

    if solo_indice:
        # No se regenera nada: se relee el manifiesto de la corrida anterior y
        # se vuelve a imprimir sólo el índice, que es lo único que cambia.
        import json
        if not MANIFIESTO.exists():
            sys.exit("no hay manifiesto: corré primero python3 tools/entregables.py")
        items = json.loads(MANIFIESTO.read_text(encoding="utf-8"))
    else:
        aviso("documentos ...")
        for md, sub, orient, consigna, desc in DOCS:
            d = gen_documento(md, sub, orient, consigna, desc)
            registrar(sub, d["pdf"].name, desc=desc, consigna=consigna,
                      apaisado=d["apaisado"])
            aviso("  %-46s %3d pág.  %s" % (d["pdf"].name, paginas(d["pdf"]),
                                            "apaisado" if d["apaisado"] else "vertical"))

        aviso("configuraciones (.txt) ...")
        for txt, consigna, respaldo in CONFIGS_TXT:
            d = gen_config_txt(txt, consigna, respaldo)
            registrar("configuraciones", d["pdf"].name, desc=d["desc"], consigna=consigna)
        aviso("  %d configuraciones" % len(CONFIGS_TXT))

        aviso("configuraciones (.md) ...")
        for md, consigna, desc in CONFIGS_MD:
            d = gen_config_md(md, consigna, desc)
            registrar("configuraciones", d["pdf"].name, desc=desc, consigna=consigna)

        aviso("tablas (CSV + PDF imprimible) ...")
        for csv_name, consigna, desc in TABLAS:
            d = gen_csv(csv_name, consigna, desc)
            registrar("tablas", d["pdf"].name, desc=desc + " (tambi&eacute;n en CSV)",
                      consigna=consigna, apaisado=True)
            items.append(dict(rel="tablas/" + csv_name, desc="el CSV original, editable",
                              consigna=consigna, pag=0, kb=(OUT / "tablas" / csv_name).stat().st_size // 1024,
                              sub="tablas_csv"))

        aviso("diagrama y etiquetas ...")
        p = gen_copia("diagramas", KIT / "12_DIAGRAMA_TOPOLOGIA_AE2.pdf",
                      "12_DIAGRAMA_TOPOLOGIA_AE2.pdf")
        registrar("diagramas", p.name, desc="El diagrama de la topolog&iacute;a completa, "
                                            "en A4 apaisado. El SVG maestro queda en el kit.",
                  consigna="1 y 2", apaisado=True)
        p = gen_copia("etiquetas", KIT / "13_ETIQUETAS_IMPRIMIBLES.html",
                      "13_ETIQUETAS_IMPRIMIBLES.html")
        registrar("etiquetas", p.name, desc="135 stickers listos para imprimir, "
                                            "24 por hoja A4 (navegable en el navegador)",
                  consigna="3", apaisado=False)
        p = gen_pdf_de_html_existente(KIT / "13_ETIQUETAS_IMPRIMIBLES.html",
                                      "13_ETIQUETAS_IMPRIMIBLES.pdf",
                                      "Etiquetas imprimibles", "etiquetas", "etiquetas")
        registrar("etiquetas", p.name, desc="La misma hoja de etiquetas en PDF, para imprimir "
                                            "sin abrir el navegador", consigna="3",
                  apaisado=False)

        # PDF único con las 16 configuraciones de red, para imprimir o revisar
        combinaciones = [t for t, _, _ in CONFIGS_TXT if t not in ("ISP-A.txt", "ISP-B.txt")]
        if shutil.which("pdfunite"):
            aviso("  PDF combinado de configuraciones ...")
            combinado = OUT / "configuraciones" / "00_CONFIGURACIONES_COMPLETAS.pdf"
            subprocess.run(["pdfunite"] + [str(OUT / "configuraciones" / f"{Path(t).stem}.pdf")
                                           for t in combinaciones]
                           + [str(combinado)], check=True)
            registrar("configuraciones", combinado.name,
                      desc="Las 16 configuraciones de red encadenadas, con portada y "
                           "una p&aacute;gina por equipo", consigna="todas")
            aviso("    %-46s %3d pág." % (combinado.name, paginas(combinado)))

    # el índice se arma al final, cuando ya se conocen las páginas de cada PDF
    aviso("índice ...")
    items.sort(key=lambda e: (e["sub"], e["rel"]))
    p = construir_indice(dict(items=items))
    aviso("  %s  (%d pág.)" % (p.name, paginas(p)))

    # verificación: cada PDF tiene que salir en la orientación que se pidió
    import json
    malos = []
    for e in items:
        if not e["pag"] or "apaisado" not in e:
            continue
        w, h = mediabox(OUT / e["rel"])
        if (w > h) != bool(e["apaisado"]):
            malos.append("%s (sale %s)" % (e["rel"], "apaisado" if w > h else "vertical"))
    if malos:
        aviso("AVISO: orientación distinta de la pedida: %s" % ", ".join(malos))
    MANIFIESTO.write_text(json.dumps(items, ensure_ascii=False, indent=1),
                          encoding="utf-8")
    shutil.rmtree(OUT / "_html", ignore_errors=True)
    shutil.rmtree(BASURA, ignore_errors=True)
    aviso("\n%d archivos de entregable en %s" % (len(items) + 1, OUT))


if __name__ == "__main__":
    main()