#!/usr/bin/env python3
# ===========================================================================
# generar_entregables_ae2.py — Genera el paquete de entregables AE2
# «Papel Misionero» a partir de las fuentes del repo.
#
#   python3 tools/generar_entregables_ae2.py
#
# Pasos:
#   1. Reconstruye las plantillas DOCX (tools/plantillas_docx.py).
#   2. Crea entregables_AE2/ con 04_Configuraciones/ (16 configs de
#      fuentes_entregables/configs/).
#   3. Genera los gráficos SVG del Ejecutivo y el diagrama a 300 dpi
#      (inkscape) en fuentes_entregables/fig/.
#   4. Para cada documento (4 + checklist): expansión de {{inc:...}},
#      pandoc → DOCX (reference-doc + TOC movido al marcador [[INDICE]]),
#      pandoc → HTML embebido → Chromium headless → PDF.
#   5. Copia los anexos (diagrama 300 dpi + SVG, etiquetas, CSVs).
#   6. Escribe README.md y arma Entregables_AE2_PapelMisionero_v1.0.zip.
#   7. Verifica los criterios de aceptación (fallo => código de salida 1).
# ===========================================================================
import re
import shutil
import subprocess
import sys
import zipfile
import xml.etree.ElementTree as ET
from pathlib import Path

KIT = Path(__file__).resolve().parent.parent
FUENTES = KIT / "fuentes_entregables"
OUT = KIT / "entregables_AE2"
CSS = KIT / "tools" / "entregables_ae2.css"
ZIP = KIT / "Entregables_AE2_PapelMisionero_v1.0.zip"

# Chromium es un snap: perfil y temporales en un directorio visible de $HOME.
BASURA = Path.home() / "tmp_render_ae2"
PERFIL = BASURA / "perfil"
CHROME = (shutil.which("chromium") or shutil.which("chromium-browser")
          or shutil.which("google-chrome"))

DOCS = [
    ("00_Informe_Ejecutivo.md", "00_Informe_Ejecutivo", "profesional", False),
    ("01_Informe_Tecnico_AsBuilt.md", "01_Informe_Tecnico_AsBuilt", "profesional", True),
    ("02_Manual_Operacion_Mantenimiento.md", "02_Manual_Operacion_Mantenimiento", "profesional", True),
    ("03_Informe_Academico.md", "03_Informe_Academico", "academico", True),
]
CHECKLIST = ("04_Checklist_Verificacion.md", "Checklist_Verificacion", "profesional", True)

MEMBRETE = {
    "profesional": '<div class="membrete">Papel Misionero</div>',
    "academico": ('<div class="membrete">Universidad de la Cuenca del Plata · '
                  'Facultad de Ingeniería'
                  '<span class="sub">Ingeniería en Sistemas · Materia: Redes de Datos'
                  '</span></div>'),
}
PLANTILLA = {
    "profesional": KIT / "tools" / "plantilla_pm_profesional.docx",
    "academico": KIT / "tools" / "plantilla_pm_academica.docx",
    "corregido": KIT / "tools" / "plantilla_pm_corregido.docx",
}

# ------------------------------------------------- 01 corregido (carátula)
# Renglones de la carátula del 00_Informe_Ejecutivo corregido por el usuario
# (mismos textos, fuentes, tamaños y negritas); el título se adapta.
CARATULA = [
    ("Facultad de Ingeniería, Tecnología y Arquitectura", 12, False),
    ("Ingeniería en Sistemas de Información", 12, False),
    ("Universidad de la Cuenca del Plata", 12, False),
    ("Sede Posadas", 12, False),
    ("Redes de Datos", 16, True),
    ("Red de Datos y Cableado Estructurado", 14, True),
    ("{TITULO}", 13, False),
    ("Organización modelada: Papel Misionero", 12, True),
    ("Alumno: Amarilla Lucio", 11, False),
    ("Docente a cargo: Quintana Walter", 11, False),
    ("Posadas, Misiones — Octubre de 2026", 11, False),
]


def caratula_openxml(titulo: str) -> str:
    """Bloque de carátula estilo académico (espejo del 00 corregido)."""
    def esc(s):
        return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")

    ps = []
    for texto, pt, negrita in CARATULA:
        texto = titulo if texto == "{TITULO}" else texto
        sz = pt * 2
        rpr = ('<w:rPr><w:rFonts w:ascii="Calibri" w:hAnsi="Calibri" w:cs="Calibri"/>'
               + ("<w:b/><w:bCs/>" if negrita else "")
               + f'<w:sz w:val="{sz}"/><w:szCs w:val="{sz}"/></w:rPr>')
        ps.append('<w:p><w:pPr><w:jc w:val="center"/>'
                  + rpr + "</w:pPr><w:r>" + rpr
                  + f'<w:t xml:space="preserve">{esc(texto)}</w:t></w:r></w:p>')
    return "```{=openxml}\n" + "\n".join(ps) + "\n```"


def transformar_corregido(texto: str) -> str:
    """Del md del As-Built: quita YAML y Control de versiones; inserta carátula."""
    texto = re.sub(r"\A---\n.*?\n---\n\s*", "", texto, count=1, flags=re.S)
    m = re.search(r"(?s)# Control de versiones.*?\[\[INDICE\]\]", texto)
    if not m:
        raise SystemExit("no se encontró la sección de control/índice en el md del 01")
    cover = caratula_openxml("Informe Técnico y de Diseño (As-Built)")
    texto = texto[:m.start()] + cover + "\n\n[[INDICE]]" + texto[m.end():]
    return expandir(texto)

FALLOS = []

# El lookahead debe aplicarse carácter por carácter ((?:(?!</w:p>).)*?):
# con un star interno suelto el match cruza párrafos y se come la portada.
_P_MARCADOR = r"<w:p\b[^>]*>(?:(?!</w:p>).)*?\[\[INDICE\]\](?:(?!</w:p>).)*?</w:p>"


def fallo(msg):
    FALLOS.append(msg)
    print("  FALLO:", msg)


def ok(msg):
    print("  OK:", msg)


# ------------------------------------------------------------ subprocesos
def correr(cmd, **kw):
    r = subprocess.run(cmd, capture_output=True, text=True, **kw)
    if r.returncode != 0:
        raise SystemExit("comando falló: %s\n%s" % (" ".join(map(str, cmd)),
                                                    (r.stderr or r.stdout)[-1200:]))
    return r


def pandoc(texto, args, cwd=None):
    r = subprocess.run(["pandoc"] + args, input=texto, capture_output=True,
                       text=True, cwd=cwd)
    if r.returncode != 0:
        raise SystemExit("pandoc falló:\n" + r.stderr[-1500:])
    return r


def chromium_pdf(html_path: Path, pdf_path: Path):
    """HTML → PDF con el Chromium headless (patrón de tools/entregables.py)."""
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
        raise SystemExit("Chromium no generó %s\n%s" % (destino, r.stderr[-1500:]))
    pdf_path.parent.mkdir(parents=True, exist_ok=True)
    shutil.move(str(destino), str(pdf_path))
    destino.unlink(missing_ok=True)


# ------------------------------------------------------------ fuentes md
def expandir(texto: str) -> str:
    """Reemplaza {{inc:ruta}} por un bloque de código con el archivo."""
    def _inc(m):
        ruta = FUENTES / m.group(1)
        if not ruta.exists():
            raise SystemExit("no existe " + str(ruta))
        return "```text\n" + ruta.read_text().rstrip() + "\n```"
    return re.sub(r"\{\{inc:([^}]+)\}\}", _inc, texto)


# ------------------------------------------------------------ docx
def docx_post(path: Path, tiene_toc: bool):
    """Mueve el campo TOC de pandoc al marcador [[INDICE]] (o lo ignora)."""
    z = zipfile.ZipFile(path)
    partes = {n: z.read(n) for n in z.namelist()}
    z.close()
    doc = partes["word/document.xml"].decode("utf-8")

    if tiene_toc:
        pos = doc.find("TOC \\o")
        if pos < 0:
            raise SystemExit("pandoc no insertó el campo TOC en " + path.name)
        i_s = doc.rfind("<w:sdt>", 0, pos)
        i_e = doc.find("</w:sdt>", pos) + len("</w:sdt>")
        sdt = doc[i_s:i_e]
        doc = doc[:i_s] + doc[i_e:]
        marc = re.search(_P_MARCADOR, doc, re.S)
        if not marc:
            raise SystemExit("marcador [[INDICE]] no encontrado en " + path.name)
        doc = doc[:marc.start()] + sdt + doc[marc.end():]
    else:
        doc = re.sub(_P_MARCADOR, "", doc, flags=re.S)

    partes["word/document.xml"] = doc.encode("utf-8")
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as zo:
        for n, d in partes.items():
            zo.writestr(n, d)


# ------------------------------------------------------------ html
def html_post(html: str, variante: str, tiene_toc: bool) -> str:
    """Inyecta el membrete y ubica el índice en el marcador [[INDICE]]."""
    html = html.replace("<body>", "<body>\n" + MEMBRETE[variante], 1)
    if tiene_toc:
        m = re.search(r'<nav id="TOC".*?</nav>', html, re.S)
        if not m:
            raise SystemExit("pandoc no generó nav#TOC")
        nav = m.group(0)
        html = html[:m.start()] + html[m.end():]
        if '<p>[[INDICE]]</p>' not in html:
            raise SystemExit("marcador [[INDICE]] no encontrado en el HTML")
        html = html.replace('<p>[[INDICE]]</p>', nav, 1)
    else:
        html = html.replace("<p>[[INDICE]]</p>", "", 1)
    return html


# ------------------------------------------------------------ gráficos SVG
AZUL = "#1F497D"
AZUL2 = "#4F81BD"
AZUL3 = "#9DC3E6"
GRIS = "#A6A6A6"
GRIS_CL = "#D9D9D9"
VERDE = "#1F7A3D"
ROJO = "#C0504D"
FUENTE = "font-family='Liberation Sans, Arial, sans-serif'"


def _svg(w, h, cuerpo, titulo=""):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" '
            f'viewBox="0 0 {w} {h}"><rect width="{w}" height="{h}" fill="white"/>'
            f'{cuerpo}</svg>')


def svg_presupuesto():
    datos = [("Hardware de red", 16400, AZUL),
             ("Cableado y materiales", 7100, AZUL2),
             ("Mano de obra", 1900, AZUL3),
             ("Licencias y soporte", 900, GRIS)]
    total = sum(d[1] for d in datos)
    w, h, cx, cy, r = 900, 540, 250, 280, 170
    import math
    partes, ang = [], -90.0
    for nombre, val, color in datos:
        frac = val / total
        a0, a1 = math.radians(ang), math.radians(ang + 360 * frac)
        ang += 360 * frac
        x0, y0 = cx + r * math.cos(a0), cy + r * math.sin(a0)
        x1, y1 = cx + r * math.cos(a1), cy + r * math.sin(a1)
        larga = 1 if frac > 0.5 else 0
        partes.append(f'<path d="M {cx} {cy} L {x0:.1f} {y0:.1f} A {r} {r} 0 '
                      f'{larga} 1 {x1:.1f} {y1:.1f} Z" fill="{color}" '
                      f'stroke="white" stroke-width="2"/>')
    # leyenda
    lx, ly = 500, 150
    for i, (nombre, val, color) in enumerate(datos):
        y = ly + i * 62
        partes.append(f'<rect x="{lx}" y="{y}" width="26" height="26" rx="3" fill="{color}"/>')
        partes.append(f'<text x="{lx+36}" y="{y+13}" {FUENTE} font-size="17" fill="#222">'
                      f'{nombre}</text>')
        partes.append(f'<text x="{lx+36}" y="{y+34}" {FUENTE} font-size="15" fill="#555">'
                      f'USD {val:,}'.replace(",", ".") + f' — {val/total*100:.0f}%</text>')
    partes.append(f'<text x="{w/2}" y="46" {FUENTE} font-size="21" font-weight="bold" '
                  f'fill="{AZUL}" text-anchor="middle">Distribución del presupuesto por rubro</text>')
    partes.append(f'<text x="{w/2}" y="{h-24}" {FUENTE} font-size="14" fill="#666" '
                  f'text-anchor="middle">Total referencial USD {total:,}'.replace(",", ".") +
                  ' — estimación sobre volúmenes del proyecto</text>')
    return _svg(w, h, "".join(partes))


def svg_antes_despues():
    datos = [("Enlaces de respaldo", 1, 4, "unidades"),
             ("Convergencia ante corte", 40, 4, "segundos (menor es mejor)"),
             ("Etiquetas de circuito", 0, 270, "stickers"),
             ("Salidas carrier con NAT", 1, 2, "interfaces")]
    w, h = 900, 560
    partes = [f'<text x="{w/2}" y="42" {FUENTE} font-size="21" font-weight="bold" '
              f'fill="{AZUL}" text-anchor="middle">Mejora estimada: antes (AE1) vs. después (AE2)</text>']
    x0, barra_max, y = 330, 460, 90
    for nombre, antes, despues, unidad in datos:
        escala = max(antes, despues) or 1
        partes.append(f'<text x="20" y="{y+22}" {FUENTE} font-size="17" fill="#222">{nombre}</text>')
        partes.append(f'<text x="20" y="{y+44}" {FUENTE} font-size="13" fill="#777">{unidad}</text>')
        ba = (antes / escala) * barra_max if escala else 0
        bd = (despues / escala) * barra_max if escala else 0
        partes.append(f'<rect x="{x0}" y="{y}" width="{max(ba,2):.0f}" height="26" fill="{GRIS}" rx="3"/>')
        partes.append(f'<text x="{x0+max(ba,2)+8:.0f}" y="{y+19}" {FUENTE} font-size="15" '
                      f'fill="#555">{antes}</text>')
        partes.append(f'<rect x="{x0}" y="{y+34}" width="{max(bd,2):.0f}" height="26" fill="{AZUL}" rx="3"/>')
        partes.append(f'<text x="{x0+max(bd,2)+8:.0f}" y="{y+53}" {FUENTE} font-size="15" '
                      f'font-weight="bold" fill="{AZUL}">{despues}</text>')
        y += 112
    partes.append(f'<rect x="{x0}" y="{h-56}" width="22" height="14" fill="{GRIS}"/>')
    partes.append(f'<text x="{x0+30}" y="{h-44}" {FUENTE} font-size="14" fill="#555">Antes (AE1)</text>')
    partes.append(f'<rect x="{x0+170}" y="{h-56}" width="22" height="14" fill="{AZUL}"/>')
    partes.append(f'<text x="{x0+200}" y="{h-44}" {FUENTE} font-size="14" fill="#555">Después (AE2)</text>')
    return _svg(w, h, "".join(partes))


def svg_vlans():
    datos = [("V10\nAdmin.", 21, "#1f4e9c"), ("V11\nDatos", 21, "#2e9bd6"),
             ("V20\nProd.", 7, "#1f7a3d"), ("V30\nCCTV", 33, "#333333"),
             ("V40\nVoIP", 39, "#888888"), ("V50\nWi-Fi", 14, "#7a3fa0"),
             ("V99\nGestión", 15, "#d9a400")]
    w, h = 900, 520
    base_y, top = 430, 100
    escala = (base_y - top) / 42
    partes = [f'<text x="{w/2}" y="42" {FUENTE} font-size="21" font-weight="bold" '
              f'fill="{AZUL}" text-anchor="middle">Equipos conectados por segmento de red (VLAN)</text>']
    bw, gap, x = 84, 34, 90
    for etiqueta, val, color in datos:
        bh = val * escala
        partes.append(f'<rect x="{x}" y="{base_y-bh}" width="{bw}" height="{bh}" fill="{color}" rx="3"/>')
        partes.append(f'<text x="{x+bw/2}" y="{base_y-bh-8}" {FUENTE} font-size="16" '
                      f'font-weight="bold" fill="#222" text-anchor="middle">{val}</text>')
        for j, linea in enumerate(etiqueta.split("\n")):
            partes.append(f'<text x="{x+bw/2}" y="{base_y+22+j*18}" {FUENTE} font-size="14" '
                          f'fill="#444" text-anchor="middle">{linea}</text>')
        x += bw + gap
    partes.append(f'<line x1="70" y1="{base_y}" x2="{w-40}" y2="{base_y}" stroke="#999" stroke-width="1.5"/>')
    partes.append(f'<text x="{w/2}" y="{h-16}" {FUENTE} font-size="13" fill="#777" '
                  f'text-anchor="middle">135 equipos finales + 15 de infraestructura (12 SVI de gestión y 3 servidores)</text>')
    return _svg(w, h, "".join(partes))


def svg_gantt():
    tareas = [("Diseño y planificación", 1, 2), ("Adquisición de material", 3, 4),
              ("Cableado estructurado", 5, 6), ("Instalación y configuración", 7, 7),
              ("Etiquetado", 7, 7), ("Pruebas de aceptación", 8, 8),
              ("Puesta en marcha", 9, 9), ("Entrega documental", 9, 9)]
    w, h = 900, 500
    x0, ancho, y0, alto = 300, 560, 90, 42
    partes = [f'<text x="{w/2}" y="42" {FUENTE} font-size="21" font-weight="bold" '
              f'fill="{AZUL}" text-anchor="middle">Cronograma resumido (9 semanas)</text>']
    for s in range(1, 10):
        x = x0 + (s - 1) * ancho / 9
        partes.append(f'<line x1="{x:.0f}" y1="66" x2="{x:.0f}" y2="{y0+len(tareas)*alto}" '
                      f'stroke="#DDD" stroke-width="1"/>')
        partes.append(f'<text x="{x+ancho/18:.0f}" y="80" {FUENTE} font-size="14" fill="#555" '
                      f'text-anchor="middle">S{s}</text>')
    colores = [AZUL, AZUL2, AZUL, AZUL2, AZUL3, AZUL, AZUL2, AZUL3]
    for i, (nombre, di, df) in enumerate(tareas):
        y = y0 + i * alto
        bx = x0 + (di - 1) * ancho / 9
        bw = (df - di + 1) * ancho / 9 - 6
        partes.append(f'<text x="16" y="{y+26}" {FUENTE} font-size="16" fill="#222">{nombre}</text>')
        partes.append(f'<rect x="{bx:.0f}" y="{y+6}" width="{bw:.0f}" height="26" '
                      f'fill="{colores[i]}" rx="4"/>')
    return _svg(w, h, "".join(partes))


def generar_figuras():
    fig = FUENTES / "fig"
    fig.mkdir(exist_ok=True)
    svgs = {"presupuesto": svg_presupuesto, "antes_despues": svg_antes_despues,
            "vlans_area": svg_vlans, "gantt": svg_gantt}
    for nombre, fn in svgs.items():
        (fig / f"{nombre}.svg").write_text(fn(), encoding="utf-8")
    # el diagrama de topología del repo es fuente del paquete
    shutil.copy(KIT / "12_DIAGRAMA_TOPOLOGIA_AE2.svg", fig / "topologia.svg")
    for svg in fig.glob("*.svg"):
        png = svg.with_suffix(".png")
        correr(["inkscape", "-d", "300", "-o", str(png), str(svg)])
        print(f"  fig: {png.name} ({png.stat().st_size // 1024} KB)")


# ------------------------------------------------------------ documentos
def build_doc(md_nombre: str, stem: str, variante: str, tiene_toc: bool,
              destino_dir: Path):
    """md fuente → DOCX + PDF en destino_dir. Devuelve (docx, pdf)."""
    texto = expandir((FUENTES / md_nombre).read_text(encoding="utf-8"))

    # --- DOCX
    docx = destino_dir / (stem + ".docx")
    args = ["-f", "markdown", "-t", "docx",
            "--reference-doc=" + str(PLANTILLA[variante]),
            "--number-sections", "--resource-path=" + str(FUENTES),
            "-o", str(docx)]
    if tiene_toc:
        args += ["--toc", "--metadata", "toc-title=Índice"]
    pandoc(texto, args)
    docx_post(docx, tiene_toc)

    # --- PDF (HTML intermedio embebido → Chromium)
    html_path = FUENTES / (stem + ".intermedio.html")
    args = ["-f", "markdown", "-s", "-t", "html5",
            "--embed-resources", "--css=" + str(CSS),
            "--number-sections", "-o", str(html_path)]
    if tiene_toc:
        args += ["--toc", "--metadata", "toc-title=Índice"]
    pandoc(texto, args)
    html = html_path.read_text(encoding="utf-8")
    html_path.write_text(html_post(html, variante, tiene_toc), encoding="utf-8")
    pdf = destino_dir / (stem + ".pdf")
    chromium_pdf(html_path, pdf)
    html_path.unlink(missing_ok=True)

    print(f"  {stem}: docx {docx.stat().st_size // 1024} KB · "
          f"pdf {pdf.stat().st_size // 1024} KB")
    return docx, pdf


def diagrama_anexo():
    """Diagrama topología → PDF A4 apaisado a 300 dpi + copia SVG."""
    from PIL import Image
    anexo = OUT / "05_Anexos"
    png300 = BASURA / "topologia300.png"
    BASURA.mkdir(parents=True, exist_ok=True)
    correr(["inkscape", "-d", "300", "-o", str(png300),
            str(FUENTES / "fig" / "topologia.svg")])
    im = Image.open(png300).convert("RGB")
    # A4 apaisado a 300 dpi = 3508 x 2480 px; el diagrama entra a escala 1:1
    lienzo = Image.new("RGB", (3508, 2480), "white")
    if im.width > 3328:
        im = im.resize((3328, round(im.height * 3328 / im.width)), Image.LANCZOS)
    if im.height > 2300:
        im = im.resize((round(im.width * 2300 / im.height), 2300), Image.LANCZOS)
    lienzo.paste(im, ((3508 - im.width) // 2, (2480 - im.height) // 2))
    destino = anexo / "Diagrama_Topologia_AE2.pdf"
    lienzo.save(destino, "PDF", resolution=300.0)
    shutil.copy(FUENTES / "fig" / "topologia.svg",
                anexo / "Diagrama_Topologia_AE2.svg")
    print(f"  Diagrama_Topologia_AE2.pdf ({destino.stat().st_size // 1024} KB, 300 dpi)")


def estructura():
    """Limpia y recrea entregables_AE2/ con las subcarpetas y configs."""
    pcts = list(OUT.glob("*.pkt")) if OUT.exists() else []
    if OUT.exists():
        shutil.rmtree(OUT)
    (OUT / "04_Configuraciones").mkdir(parents=True)
    (OUT / "05_Anexos").mkdir(parents=True)
    for f in sorted((FUENTES / "configs").glob("*.txt")):
        shutil.copy(f, OUT / "04_Configuraciones" / f.name)
    n = len(list((OUT / "04_Configuraciones").glob("*.txt")))
    print(f"  04_Configuraciones: {n} archivos")
    return pcts  # .pkt del operador, se restauran antes del zip


def anexos():
    anexo = OUT / "05_Anexos"
    shutil.copy(KIT / "01_CABLEADO_AE2.csv", anexo / "Cableado_AE2.csv")
    shutil.copy(KIT / "05_ETIQUETAS_AE2.csv", anexo / "Etiquetas_Datos.csv")
    shutil.copy(KIT / "ENTREGABLES" / "etiquetas" / "13_ETIQUETAS_IMPRIMIBLES.pdf",
                anexo / "Etiquetas_Imprimibles.pdf")
    for f in sorted(anexo.iterdir()):
        print(f"  05_Anexos/{f.name} ({f.stat().st_size // 1024} KB)")


def readme():
    (OUT / "README.md").write_text("""# Entregables AE2 — «Papel Misionero»

Paquete final de entrega de la Actividad de Evaluación 2 — Diseño de Red de
Datos y Cableado Estructurado.

## Contenido

| Archivo | Qué es |
|---|---|
| `00_Informe_Ejecutivo.pdf` / `.docx` | informe para gerencia/cliente (sin índice) |
| `01_Informe_Tecnico_AsBuilt.pdf` / `.docx` | documento técnico exhaustivo con índice |
| `02_Manual_Operacion_Mantenimiento.pdf` / `.docx` | guía de operación con índice |
| `03_Informe_Academico.pdf` / `.docx` | informe académico con índice |
| `04_Configuraciones/` | los 16 running-config de los equipos de red |
| `05_Anexos/` | checklist (PDF y DOCX), diagrama 300 dpi + SVG, etiquetas imprimibles, CSVs |
| `README.md` | este archivo |

## Notas de uso

- **Índice de los DOCX**: es el campo nativo de Word. Al abrir el documento,
  si el índice aparece vacío, hacer clic derecho → *Actualizar campo* (F9).
- **Índice de los PDF**: ya viene resuelto y es clickeable.
- **Configuraciones**: versión de entrega sin credenciales, con los tres
  hallazgos corregidos (documentados en la sección 9 del As-Built):
  `R1-INTERVLAN` y `SW-CORE-MDF` con `line vty 0 4` + `no login`, y `R1-EDGE`
  con NAT overload en `GigabitEthernet0/1` **y** `GigabitEthernet0/2`.
- **Packet Tracer**: el caso se modela en PT, pero la configuración final se
  aplica sobre los dispositivos físicos definidos al inicio del proyecto.
- **Para agregar el archivo `.pkt`** (PapelMisionero_AE2.pkt): copiarlo en
  esta carpeta y reempaquetar desde la raíz del repo con:

  ```bash
  zip -r Entregables_AE2_PapelMisionero_v1.0.zip entregables_AE2
  ```

## Regeneración

Desde la raíz del repositorio: `python3 tools/generar_entregables_ae2.py`
(las fuentes `.md` y las plantillas DOCX viven en el repo, fuera de esta
carpeta).
""", encoding="utf-8")
    print("  README.md")


def empaquetar():
    ZIP.unlink(missing_ok=True)
    shutil.make_archive(str(ZIP.with_suffix("")), "zip",
                        root_dir=KIT, base_dir="entregables_AE2")
    print(f"  {ZIP.name} ({ZIP.stat().st_size // 1024} KB)")


# ------------------------------------------------------------ verificación
def texto_pdf(pdf: Path) -> str:
    r = subprocess.run(["pdftotext", str(pdf), "-"], capture_output=True, text=True)
    return r.stdout


def enlaces_internos(pdf: Path) -> int:
    r = subprocess.run(["pdftohtml", "-stdout", "-i", "-noframes", str(pdf)],
                       capture_output=True, text=True)
    return len(re.findall(r'href="[^"]*#', r.stdout))


def verificar():
    print("\n== verificación de criterios de aceptación ==")
    # 1. estructura
    docx = list(OUT.glob("*.docx"))
    pdfs = list(OUT.glob("*.pdf"))
    if len(docx) == 4 and len(pdfs) == 4:
        ok("4 DOCX + 4 PDF en la raíz del paquete")
    else:
        fallo(f"esperaba 4+4 documentos, hay {len(docx)} docx / {len(pdfs)} pdf")
    cfgs = list((OUT / "04_Configuraciones").glob("*.txt"))
    if len(cfgs) == 16:
        ok("16 configuraciones en 04_Configuraciones/")
    else:
        fallo(f"sólo {len(cfgs)} configuraciones")
    anexos_esperados = ["Checklist_Verificacion.docx", "Checklist_Verificacion.pdf",
                        "Diagrama_Topologia_AE2.pdf", "Diagrama_Topologia_AE2.svg",
                        "Cableado_AE2.csv", "Etiquetas_Datos.csv",
                        "Etiquetas_Imprimibles.pdf"]
    faltan = [f for f in anexos_esperados if not (OUT / "05_Anexos" / f).exists()]
    if not faltan:
        ok("los 7 anexos presentes en 05_Anexos/")
    else:
        fallo("faltan anexos: " + ", ".join(faltan))
    if (OUT / "README.md").exists() and ZIP.exists():
        ok("README.md y zip en su lugar")
    else:
        fallo("falta README.md o el zip")

    # 2. fixes de configuración
    def leer(n):
        return (OUT / "04_Configuraciones" / n).read_text()
    checks = [
        ("R1-INTERVLAN vty no login", re.search(r"line vty 0 4\n no login", leer("R1-INTERVLAN.txt"))),
        ("SW-CORE-MDF vty no login", re.search(r"line vty 0 4\n no login", leer("SW-CORE-MDF.txt"))),
        ("R1-EDGE NAT Gi0/1", "RED-LOCAL interface GigabitEthernet0/1 overload" in leer("R1-EDGE.txt")),
        ("R1-EDGE NAT Gi0/2", "RED-LOCAL interface GigabitEthernet0/2 overload" in leer("R1-EDGE.txt")),
    ]
    for nombre, res in checks:
        ok(nombre) if res else fallo(nombre)
    creds = []
    for f in cfgs:
        if re.search(r"^ *(username|password|enable secret|enable password) ", f.read_text(), re.M):
            creds.append(f.name)
    if creds:
        fallo("credenciales en: " + ", ".join(creds))
    else:
        ok("sin líneas de credenciales en los 16 configs")

    # 3. índices clickeables en PDF (01/02/03) y ausencia en 00
    for stem in ["01_Informe_Tecnico_AsBuilt", "02_Manual_Operacion_Mantenimiento",
                 "03_Informe_Academico"]:
        pdf = OUT / (stem + ".pdf")
        n = enlaces_internos(pdf)
        if n >= 3:
            ok(f"{stem}: {n} enlaces internos de índice")
        else:
            fallo(f"{stem}: sólo {n} enlaces internos")
    t00 = texto_pdf(OUT / "00_Informe_Ejecutivo.pdf")
    if "Índice" not in t00:
        ok("00_Informe_Ejecutivo: sin índice")
    else:
        fallo("00_Informe_Ejecutivo: tiene índice")
    for stem in ["01_Informe_Tecnico_AsBuilt", "02_Manual_Operacion_Mantenimiento",
                 "03_Informe_Academico"]:
        if "Índice" in texto_pdf(OUT / (stem + ".pdf")):
            ok(f"{stem}: encabezado de índice presente")
        else:
            fallo(f"{stem}: no se ve el índice")

    # 4. numeración jerárquica + spot de tablas 1:1
    t01 = texto_pdf(OUT / "01_Informe_Tecnico_AsBuilt.pdf")
    if re.search(r"\b\d+\.\d+(\.\d+)?\s+[A-ZÁÉÍÓÚ]", t01):
        ok("01: numeración jerárquica en títulos")
    else:
        fallo("01: sin numeración jerárquica visible")
    for token in ["10.10.99.2", "10.10.99.21", "GigabitEthernet0/1 overload",
                  "no login", "0.0.255.255"]:
        if token in t01:
            ok(f"01: contiene «{token}»")
        else:
            fallo(f"01: falta «{token}»")

    # 5. hallazgos y aclaración PT
    if "Hallazgos e inconsistencias" in t01:
        ok("01: sección de hallazgos presente")
    else:
        fallo("01: falta sección de hallazgos")
    for stem in ["00_Informe_Ejecutivo", "01_Informe_Tecnico_AsBuilt",
                 "02_Manual_Operacion_Mantenimiento", "03_Informe_Academico"]:
        t = texto_pdf(OUT / (stem + ".pdf"))
        if "dispositivos físicos" in t:
            ok(f"{stem}: aclaración Packet Tracer / hardware físico")
        else:
            fallo(f"{stem}: falta la aclaración de alcance")

    # 6. diagrama ≥300 dpi
    r = subprocess.run(["pdfimages", "-list",
                        str(OUT / "05_Anexos" / "Diagrama_Topologia_AE2.pdf")],
                       capture_output=True, text=True)
    ppi = re.findall(r"\s(\d{3,4})\s+(\d{3,4})\s+\d+K", r.stdout)
    if ppi and int(ppi[0][0]) >= 300 and int(ppi[0][1]) >= 300:
        ok(f"diagrama a {ppi[0][0]}x{ppi[0][1]} ppi")
    else:
        fallo(f"diagrama sin resolución ≥300 dpi: {r.stdout[:200]}")

    # 7. manual y checklist coherentes con la versión sin credenciales
    t02 = texto_pdf(OUT / "02_Manual_Operacion_Mantenimiento.pdf")
    tck = texto_pdf(OUT / "05_Anexos" / "Checklist_Verificacion.pdf")
    for nombre, t in [("02_Manual", t02), ("Checklist", tck)]:
        if re.search(r"netadmin|PapelMisionero2026|N3t4dm1n", t):
            fallo(f"{nombre}: contiene credenciales de la versión endurecida")
        else:
            ok(f"{nombre}: sin credenciales")
    if "[PLACEHOLDER CAPTURA" in t02 and "PLACEHOLDER CAPTURA 9" in t02:
        ok("02_Manual: 9 placeholders de captura")
    else:
        fallo("02_Manual: placeholders de captura incompletos")

    # 7.5 membrete en la portada de cada PDF (hoja membretada)
    for stem, variante in [("00_Informe_Ejecutivo", "profesional"),
                           ("01_Informe_Tecnico_AsBuilt", "profesional"),
                           ("02_Manual_Operacion_Mantenimiento", "profesional"),
                           ("03_Informe_Academico", "academico")]:
        t = texto_pdf(OUT / (stem + ".pdf"))
        esperado = ("Papel Misionero" if variante == "profesional"
                    else "Universidad de la Cuenca del Plata")
        if esperado in t:
            ok(f"{stem}.pdf: hoja membretada ({variante})")
        else:
            fallo(f"{stem}.pdf: sin membrete {variante}")

    # 8. DOCX: XML válido, portada/intro intactas, TOC nativo y membrete
    for stem, variante, toc, md_fuente in [
        ("00_Informe_Ejecutivo", "profesional", False, "00_Informe_Ejecutivo.md"),
        ("01_Informe_Tecnico_AsBuilt", "profesional", True, "01_Informe_Tecnico_AsBuilt.md"),
        ("02_Manual_Operacion_Mantenimiento", "profesional", True, "02_Manual_Operacion_Mantenimiento.md"),
        ("03_Informe_Academico", "academico", True, "03_Informe_Academico.md"),
        ("05_Anexos/Checklist_Verificacion", "profesional", True, "04_Checklist_Verificacion.md"),
    ]:
        p = OUT / (stem + ".docx")
        try:
            z = zipfile.ZipFile(p)
            for n in z.namelist():
                if n.endswith(".xml") or n.endswith(".rels"):
                    ET.fromstring(z.read(n))
            doc = z.read("word/document.xml").decode()
            hdr = z.read("word/header1.xml").decode()
        except Exception as e:  # noqa: BLE001
            fallo(f"{stem}.docx ilegible: {e}")
            continue
        texto_docx = "".join(re.findall(r"<w:t[^>]*>([^<]*)</w:t>", doc))
        # portada/intro: el primer H1 de la fuente y el título YAML deben estar
        src = (FUENTES / md_fuente).read_text(encoding="utf-8")
        m_t = re.search(r'^title:\s*"?(.+?)"?$', src, re.M)
        m_h1 = re.search(r"^# (.+)$", src[m_t.end():] if m_t else src, re.M)
        if m_t and m_t.group(1) not in texto_docx:
            fallo(f"{stem}.docx: perdió el título de portada «{m_t.group(1)}»")
        elif m_h1 and m_h1.group(1) not in texto_docx:
            fallo(f"{stem}.docx: perdió la sección «{m_h1.group(1)}»")
        else:
            ok(f"{stem}.docx: portada/intro intactas")
        if ("TOC \\o" in doc) == toc:
            ok(f"{stem}.docx: campo TOC {'presente' if toc else 'ausente'}")
        else:
            fallo(f"{stem}.docx: TOC {'mal' if toc else 'no debería estar'}")
        esperado = "Papel Misionero" if variante == "profesional" else "Universidad de la Cuenca del Plata"
        if esperado in hdr:
            ok(f"{stem}.docx: membrete {variante}")
        else:
            fallo(f"{stem}.docx: membrete incorrecto")
        if "[[INDICE]]" in doc:
            fallo(f"{stem}.docx: quedó el marcador [[INDICE]] sin convertir")

    # 9. zip contiene la estructura
    if ZIP.exists():
        nombres = zipfile.ZipFile(ZIP).namelist()
        if any(n.endswith("00_Informe_Ejecutivo.pdf") for n in nombres) \
           and any(n.endswith("04_Configuraciones/R1-EDGE.txt") for n in nombres) \
           and any(n.endswith("05_Anexos/Etiquetas_Imprimibles.pdf") for n in nombres):
            ok("zip con documentos, configs y anexos")
        else:
            fallo("zip incompleto")
    return not FALLOS


# ------------------------------------------------- modo --corregido
# Cada documento se transforma desde su .md fuente: se quita la portada
# automática (YAML y/o tabla de control), se inserta la carátula académica
# (espejo del 00 corregido del usuario) y se construye sólo DOCX con la
# plantilla "corregido". Si un .docx tiene lock de LibreOffice se omite.

HOSTS = ["ISP-A", "ISP-B", "R1-EDGE", "ASA-MDF", "R1-INTERVLAN", "SW-CORE-MDF",
         "SW-ADM-A", "SW-ADM-B", "SW-ACPIO", "SW-PROD-A", "SW-PROD-B",
         "SW-CALID", "SW-EMPAQ", "SW-GUARD", "SW-RECEP", "SW-BASCU"]

CREDENCIALES = r"netadmin|PapelMisionero2026|N3t4dm1n"


def _quitar_yaml(texto: str) -> str:
    return re.sub(r"\A---\n.*?\n---\n\s*", "", texto, count=1, flags=re.S)


def _quitar_saltos(texto: str) -> str:
    return re.sub(r"```{=openxml}\n<w:p><w:r><w:br w:type=\"page\"/>"
                  r"</w:r></w:p>\n```\n?", "", texto)


def _quitar_tabla(texto: str, marca: str) -> str:
    i = texto.find(marca)
    if i < 0:
        raise SystemExit(f"falta la tabla «{marca}» en la fuente")
    j = texto.find("\n\n", i)
    if j < 0:
        raise SystemExit(f"tabla «{marca}» sin fin")
    return texto[:i] + texto[j + 2:]


def _t00(texto: str) -> str:
    texto = _quitar_yaml(texto)
    m = re.search(r"^# ", texto, re.M)
    if not m:
        raise SystemExit("00: sin primer encabezado #")
    return (caratula_openxml("Informe de Ejecutivo") + "\n\n"
            + texto[m.start():])


def _quitar_seccion(texto: str, encabezado_re: str) -> str:
    """Borra un encabezado (y su contenido) hasta el siguiente encabezado."""
    m = re.search(encabezado_re, texto, re.M)
    if not m:
        raise SystemExit(f"no se encontró la sección {encabezado_re!r}")
    fin = re.search(r"\n#{1,4} ", texto[m.end():])
    if not fin:
        raise SystemExit(f"la sección {encabezado_re!r} no tiene cierre")
    return texto[:m.start()] + texto[m.end() + fin.start() + 1:]


def _t02(texto: str) -> str:
    texto = _quitar_tabla(_quitar_yaml(texto), "| Dato | Valor |")
    texto = _quitar_saltos(texto)
    # Opción B (decisión del usuario): se prescinde de las capturas; la
    # numeración posterior la recalcula pandoc al no contar esas secciones.
    texto = _quitar_seccion(
        texto, r"^## Capturas de referencia de la interfaz de Packet Tracer.*$")
    texto = _quitar_seccion(
        texto, r"^# Capturas de operación en Packet Tracer.*$")
    # el placeholder suelto (cap. 5) que vivía en el troubleshooting del core
    texto = re.sub(r"::: \{custom-style=\"Placeholder\"[^\n]*\n.*?\n:::\n+",
                   "", texto, flags=re.S)
    return (caratula_openxml("Manual de Operación y Mantenimiento") + "\n\n"
            + texto.lstrip())


def _t03(texto: str) -> str:
    texto = _quitar_tabla(_quitar_yaml(texto), "| Institución | Detalle |")
    texto = _quitar_saltos(texto)
    return caratula_openxml("Informe Académico") + "\n\n" + texto.lstrip()


def _t04(texto: str) -> str:
    texto = re.sub(r"^# Checklist de verificación — AE2 «Papel Misionero»\n+",
                   "", texto, count=1, flags=re.M)
    texto = _quitar_saltos(texto)
    # los Pasos (H2) suben a H1: la carátula ya no ocupa un encabezado
    texto = re.sub(r"^## ", "# ", texto, flags=re.M)
    texto = re.sub(r"^### ", "## ", texto, flags=re.M)
    texto = re.sub(r"^#### ", "### ", texto, flags=re.M)
    return (caratula_openxml("Checklist de verificación") + "\n\n"
            + texto.lstrip())


# (salida, fuente, título de carátula, índice, numeración, transformación)
CORREGIDO_DOCS = [
    ("00_Informe_Ejecutivo", "00_Informe_Ejecutivo.md", "Informe de Ejecutivo",
     False, True, _t00),
    ("01_Informe_Tecnico_AsBuilt", "01_Informe_Tecnico_AsBuilt.md",
     "Informe Técnico y de Diseño (As-Built)", True, True, transformar_corregido),
    ("02_Manual_Operacion_Mantenimiento", "02_Manual_Operacion_Mantenimiento.md",
     "Manual de Operación y Mantenimiento", True, True, _t02),
    ("03_Informe_Academico", "03_Informe_Academico.md", "Informe Académico",
     True, True, _t03),
    ("05_Anexos/Checklist_Verificacion", "04_Checklist_Verificacion.md",
     "Checklist de verificación", True, False, _t04),
]

CONTROL_AUSENTE = {
    "00_Informe_Ejecutivo":
        "Diseño, instalación y puesta a marcha de la red de datos de la planta",
    "01_Informe_Tecnico_AsBuilt": "Control de versiones",
    "02_Manual_Operacion_Mantenimiento": "Operadores de la sala de comunicaciones",
    "03_Informe_Academico": "Herramienta principal",
    "05_Anexos/Checklist_Verificacion": "— AE2 «Papel Misionero»",
}


def verificar_corregido(docx: Path, salida: str, titulo: str, toc: bool,
                        numerar: bool) -> bool:
    print(f"\n== verificación {salida} ==")
    inicio = len(FALLOS)
    try:
        z = zipfile.ZipFile(docx)
        for n in z.namelist():
            if n.endswith((".xml", ".rels")):
                ET.fromstring(z.read(n))
        doc = z.read("word/document.xml").decode()
        st = z.read("word/styles.xml").decode()
        partes = z.namelist()
    except Exception as e:  # noqa: BLE001
        fallo(f"{salida}: docx ilegible: {e}")
        return False
    ok("XML válido")
    texto = "".join(re.findall(r"<w:t[^>]*>([^<]*)</w:t>", doc))

    # carátula: los renglones comunes + el título de este documento
    antes = len(FALLOS)
    for renglon in ["Facultad de Ingeniería, Tecnología y Arquitectura",
                    "Universidad de la Cuenca del Plata",
                    "Redes de Datos",
                    titulo,
                    "Organización modelada: Papel Misionero",
                    "Alumno: Amarilla Lucio",
                    "Docente a cargo: Quintana Walter",
                    "Posadas, Misiones — Octubre de 2026"]:
        if renglon not in texto:
            fallo(f"{salida}: carátula sin «{renglon}»")
    if len(FALLOS) == antes:
        ok("carátula completa")

    # portada automática eliminada
    control = CONTROL_AUSENTE[salida]
    if control not in texto:
        ok("sin portada/tabla automática")
    else:
        fallo(f"{salida}: quedó la portada automática «{control}»")

    # sin membrete
    if not any(n.startswith(("word/header", "word/footer")) for n in partes) \
       and "headerReference" not in doc:
        ok("sin header/footer")
    else:
        fallo(f"{salida}: tiene header/footer")

    # índice según el documento
    if toc:
        if "TOC \\o" in doc:
            ok("campo TOC nativo presente")
        else:
            fallo(f"{salida}: falta el campo TOC")
        if "[[INDICE]]" not in texto:
            ok("marcador [[INDICE]] resuelto")
        else:
            fallo(f"{salida}: marcador sin convertir")
    else:
        if "TOC \\o" not in doc and "Índice" not in texto:
            ok("sin índice (ejecutivo)")
        else:
            fallo(f"{salida}: no debería llevar índice")

    # estilo corregido
    if 'w:ascii="Calibri"' in st:
        ok("cuerpo Calibri")
    else:
        fallo(f"{salida}: el cuerpo no es Calibri")
    h1 = re.search(r'<w:style [^>]*w:styleId="Heading1"[^>]*>.*?</w:style>',
                   st, re.S)
    if h1 and 'w:val="2E74B5"' in h1.group(0) and 'w:val="26"' in h1.group(0):
        ok("Heading1: Calibri bold #2E74B5 13 pt")
    else:
        fallo(f"{salida}: Heading1 no adaptado")
    if 'fill="D9D9D9"' in st and "band1Horz" not in st:
        ok("tabla: cabecera gris sin bandas")
    else:
        fallo(f"{salida}: la tabla no tiene cabecera gris")
    if "SourceCode" in st and "Courier New" in st and "1E1E1E" in st:
        ok("bloques de código: Courier New sobre #1E1E1E")
    else:
        fallo(f"{salida}: estilo de código incorrecto")

    # numeración jerárquica (o no, en el checklist)
    n_sec = doc.count('w:val="SectionNumber"')
    if numerar:
        minimo = {"00_Informe_Ejecutivo": 6,
                  "01_Informe_Tecnico_AsBuilt": 20,
                  "02_Manual_Operacion_Mantenimiento": 10,
                  "03_Informe_Academico": 8}[salida]
        if n_sec >= minimo:
            ok(f"numeración jerárquica ({n_sec} títulos numerados)")
        else:
            fallo(f"{salida}: sólo {n_sec} títulos numerados")
    else:
        if n_sec == 0:
            ok("sin numeración automática (usa su secuencia Paso N)")
        else:
            fallo(f"{salida}: numeración automática inesperada ({n_sec})")

    # contenido específico por documento
    if salida == "00_Informe_Ejecutivo":
        n_img = doc.count("<w:drawing>")
        if n_img >= 4 and "Figura 1" in texto:
            ok(f"las 4 figuras embebidas ({n_img} drawings)")
        else:
            fallo(f"{salida}: figuras incompletas ({n_img})")
    elif salida == "01_Informe_Tecnico_AsBuilt":
        faltan = [h for h in HOSTS if f"hostname {h}" not in texto]
        if faltan:
            fallo(f"{salida}: configs sin hostnames: " + ", ".join(faltan))
        else:
            ok("los 16 bloques de config con hostname completos")
        for token in ["Hallazgos e inconsistencias", "dispositivos físicos",
                      "GigabitEthernet0/1 overload", "no login"]:
            if token in texto:
                ok(f"contenido: «{token}»")
            else:
                fallo(f"{salida}: falta «{token}»")
        if "<w:drawing>" in doc:
            ok("figura de topología embebida")
        else:
            fallo(f"{salida}: falta la figura de topología")
    elif salida == "02_Manual_Operacion_Mantenimiento":
        if ("[PLACEHOLDER CAPTURA" not in texto
                and "Capturas de referencia de la interfaz" not in texto
                and "Capturas de operación en Packet Tracer" not in texto):
            ok("sin secciones de capturas (opción B, decisión del usuario)")
        else:
            fallo(f"{salida}: quedaron secciones o placeholders de captura")
        if re.search(CREDENCIALES, texto):
            fallo(f"{salida}: contiene credenciales de la versión endurecida")
        else:
            ok("sin credenciales")
        if "dispositivos físicos" in texto:
            ok("aclaración Packet Tracer / hardware físico")
        else:
            fallo(f"{salida}: falta la aclaración de alcance")
    elif salida == "03_Informe_Academico":
        for token in ["Bibliografía y referencias", "IEEE 802.1Q",
                      "dispositivos físicos"]:
            if token in texto:
                ok(f"contenido: «{token}»")
            else:
                fallo(f"{salida}: falta «{token}»")
    elif salida == "04_Checklist_Verificacion":
        if re.search(CREDENCIALES, texto):
            fallo(f"{salida}: contiene credenciales")
        else:
            ok("sin credenciales")
        if "telnet 10.10.99.2" in texto:
            ok("bloque de administración remota (telnet sin credenciales)")
        else:
            fallo(f"{salida}: falta el bloque telnet")
        n_h1 = doc.count('<w:pStyle w:val="Heading1"')
        if n_h1 >= 12:
            ok(f"los Pasos promovidos a H1 ({n_h1} encabezados)")
        else:
            fallo(f"{salida}: sólo {n_h1} H1 (promoción incompleta)")

    return len(FALLOS) == inicio


def build_corregido():
    """Genera los documentos corregidos (sólo DOCX) en Entregables_AE2_Corregido/."""
    print("== 1. plantillas DOCX ==")
    sys.path.insert(0, str(KIT / "tools"))
    import plantillas_docx
    plantillas_docx.main()

    destino = KIT / "Entregables_AE2_Corregido"
    destino.mkdir(exist_ok=True)
    resultados, saltados = [], []
    for salida, fuente, titulo, toc, numerar, transform in CORREGIDO_DOCS:
        docx = destino / (salida + ".docx")
        lock = destino / (f".~lock.{Path(salida).name}.docx#")
        if lock.exists():
            saltados.append(salida)
            print(f"  SKIP {salida}.docx (abierto en LibreOffice — lock presente)")
            continue
        texto = expandir(transform((FUENTES / fuente).read_text(encoding="utf-8")))
        args = ["-f", "markdown", "-t", "docx",
                "--reference-doc=" + str(PLANTILLA["corregido"]),
                "--resource-path=" + str(FUENTES), "-o", str(docx)]
        if numerar:
            args.append("--number-sections")
        if toc:
            args += ["--toc", "--metadata", "toc-title=Índice"]
        pandoc(texto, args)
        docx_post(docx, toc)
        print(f"  {salida}.docx ({docx.stat().st_size // 1024} KB)")
        resultados.append((docx, salida, titulo, toc, numerar))

    if saltados:
        print(f"\naviso: omitido(s) por lock de LibreOffice: {', '.join(saltados)}")
    fallos = 0
    for docx, salida, titulo, toc, numerar in resultados:
        if not verificar_corregido(docx, salida, titulo, toc, numerar):
            fallos += 1
    if fallos:
        print(f"\nverificación con fallos en {fallos} documento(s)")
        return 1
    print("\nverificación OK — documentos corregidos listos")
    return 0


def main():
    if "--corregido" in sys.argv:
        return build_corregido()
    if not CHROME:
        raise SystemExit("no hay Chromium en el sistema")
    print("== 1. plantillas DOCX ==")
    sys.path.insert(0, str(KIT / "tools"))
    import plantillas_docx
    plantillas_docx.main()

    print("== 2. estructura y configuraciones ==")
    pcts = estructura()

    print("== 3. figuras (SVG → PNG 300 dpi) ==")
    generar_figuras()

    print("== 4. documentos (DOCX + PDF) ==")
    for md, stem, variante, toc in DOCS:
        build_doc(md, stem, variante, toc, OUT)

    print("== 5. checklist ==")
    md, stem, variante, toc = CHECKLIST
    build_doc(md, stem, variante, toc, OUT / "05_Anexos")

    print("== 6. anexos ==")
    diagrama_anexo()
    anexos()

    print("== 7. README, .pkt del operador y zip ==")
    for p in pcts:  # preserva el workspace del operador
        shutil.copy(p, OUT / p.name)
        print(f"  conservado {p.name}")
    readme()
    empaquetar()

    if verificar():
        print("\nverificación OK — paquete listo")
        return 0
    print(f"\nverificación con {len(FALLOS)} fallo(s)")
    return 1


if __name__ == "__main__":
    sys.exit(main())
