# ===========================================================================
# Generador de PDF mínimo (sin dependencias) para la tabla de puertos.
# Escribe un PDF vectorial con las fuentes base-14 Helvetica, de modo que el
# texto se pueda seleccionar y buscar. El ancho de las columnas se controla
# al milímetro, cosa que los conversores HTML->PDF no respetan.
# ===========================================================================
import re
import zlib
from pathlib import Path

A4L_W, A4L_H = 842.0, 595.0          # A4 apaisado, en puntos
MARGEN = 30.0
AZUL = (0.043, 0.431, 0.659)
AZUL_OSC = (0.906, 0.941, 0.969)
GRIS = (0.290, 0.357, 0.408)
TINTA = (0.086, 0.137, 0.180)
ROJO = (0.776, 0.157, 0.157)
FILA_ALT = (0.957, 0.973, 0.984)
LINEA = (0.812, 0.855, 0.886)


# Lo unico que hay que sustituir son los caracteres que no existen ni en cp1252
# ni en latin-1. Las comillas angulares, rayas y elipsis SI existen en cp1252.
TRAD = {"\u2192": "->", "\u2190": "<-", "\u00a0": " ", "\u2265": ">="}


def _esc(t: str) -> bytes:
    """Escapa un texto para un literal de cadena PDF.

    Se codifica en cp1252 (WinAnsi), que es lo que declaran las fuentes base-14
    del PDF, y no en UTF-8: si no, las tildes y las comillas salen corruptas."""
    out = bytearray()
    for ch in t:
        ch = TRAD.get(ch, ch)
        try:
            b = ch.encode("cp1252")
        except UnicodeEncodeError:
            b = b"?"
        if ch in "()\\":
            out += b"\\" + b
        elif b[0] < 32:
            out += b" "                      # sin tabuladores ni saltos
        else:
            out += b
    return bytes(out)


class PDF:
    """PDF vectorial minimo: solo lo necesario para tablas de texto.

    Se usa para la tabla de puertos porque los conversores HTML -> PDF disponibles
    en el sistema no respetan los anchos de columna.
    """

    def __init__(self, titulo_doc: str = ""):
        self.titulo_doc = titulo_doc
        self.ops: list[list[str]] = []
        self.page = None
        self.y = 0.0

    # ------------------------------------------------------------ paginacion
    def nueva_pagina(self, ancho: float = A4L_W, alto: float = A4L_H):
        self.page = []
        self.ops.append(self.page)
        self.ancho, self.alto = ancho, alto
        self.y = alto - MARGEN

    def pie(self, texto_izq: str = "", pagina: int = 1, total: int = 1):
        y = MARGEN - 14
        self.linea(MARGEN, y + 6, self.ancho - MARGEN, y + 6, LINEA, 0.6)
        self.texto(MARGEN, y, texto_izq, 7.5, GRIS)
        self.texto(self.ancho - MARGEN, y, "pagina %d de %d" % (pagina, total),
                   7.5, GRIS, "F2", "r")

    # ------------------------------------------------------------ primitivas
    def texto(self, x, y, s, size=8.0, color=TINTA, font="F1", align="l"):
        if not s:
            return
        ancho = self.med(s, size, font)
        if align == "c":
            x -= ancho / 2
        elif align == "r":
            x -= ancho
        self.page.append("BT /%s %.2f Tf %.3f %.3f %.3f rg %.2f %.2f Td (%s) Tj ET"
                         % (font, size, color[0], color[1], color[2], x, y, _esc(s).decode("cp1252", "replace")))

    @staticmethod
    def med(s, size, font="F1"):
        """Ancho aproximado de un texto en Helvetica (fuente base-14)."""
        k = 0.55 if font == "F2" else 0.50
        return len(s) * size * k

    def ajusta(self, s, size, ancho, font="F1"):
        """Recorta el texto con puntos suspensivos para que entre en el ancho."""
        if self.med(s, size, font) <= ancho:
            return s
        k = 0.55 if font == "F2" else 0.50
        cab = int((ancho - 3 * size * k) / (size * k))
        return s[:max(0, cab)] + "..."

    def rect(self, x, y, w, h, color):
        self.page.append("%.3f %.3f %.3f rg %.2f %.2f %.2f %.2f re f"
                         % (color[0], color[1], color[2], x, y, w, h))

    def borde(self, x, y, w, h, color, g=0.5):
        self.page.append("%.3f %.3f %.3f RG %.2f w %.2f %.2f %.2f %.2f re S"
                         % (color[0], color[1], color[2], g, x, y, w, h))

    def linea(self, x1, y1, x2, y2, color, g=0.6):
        self.page.append("%.3f %.3f %.3f RG %.2f w %.2f %.2f m %.2f %.2f l S"
                         % (color[0], color[1], color[2], g, x1, y1, x2, y2))

    # ---------------------------------------------------------------- tablas
    def tabla(self, headers, filas, pesos, size=7.6, alto_fila=12.0, alto_hdr=15.0,
              num=()):
        util = self.ancho - 2 * MARGEN
        anchos = [util * p / sum(pesos) for p in pesos]
        # encabezado (se repite en cada pagina)
        if self.y - alto_hdr < MARGEN + 24:
            self.nueva_pagina()
            self.pie(pagina=len(self.ops), total=1)
        x = MARGEN
        self.rect(MARGEN, self.y - alto_hdr + 3, util, alto_hdr, AZUL)
        for h, a in zip(headers, anchos):
            self.texto(x + 4, self.y - alto_hdr + 7, self.ajusta(str(h), size, a - 6, "F2"),
                       size, (1, 1, 1), "F2")
            x += a
        self.y -= alto_hdr
        # filas
        for i, f in enumerate(filas):
            if self.y - alto_fila < MARGEN + 18:
                self.nueva_pagina()
                self.pie(pagina=len(self.ops), total=1)
                self.rect(MARGEN, self.y - alto_hdr + 3, util, alto_hdr, AZUL)
                x = MARGEN
                for h, a in zip(headers, anchos):
                    self.texto(x + 4, self.y - alto_hdr + 7,
                               self.ajusta(str(h), size, a - 6, "F2"), size, (1, 1, 1), "F2")
                    x += a
                self.y -= alto_hdr
            if i % 2 == 1:
                self.rect(MARGEN, self.y - alto_fila + 3.5, util, alto_fila, FILA_ALT)
            x = MARGEN
            for j, (c, a) in enumerate(zip(f, anchos)):
                al = "r" if j in num else "l"
                self.texto(x + a - 4 if al == "r" else x + 4, self.y - alto_fila + 7,
                           self.ajusta(str(c), size, a - 8, "F2" if str(c).startswith("<b>") else "F1"),
                           size, TINTA, "F2" if str(c).startswith("<b>") else "F1", al)
                x += a
            self.linea(MARGEN, self.y - alto_fila + 3.5, self.ancho - MARGEN,
                       self.y - alto_fila + 3.5, LINEA, 0.4)
            self.y -= alto_fila
        self.y -= 6

    def titulo(self, s, size=16, color=TINTA, gap=10):
        if self.y - size < MARGEN + 24:
            self.nueva_pagina()
            self.pie(pagina=len(self.ops), total=1)
        self.texto(MARGEN, self.y - size, s, size, color, "F2")
        self.y -= size + gap

    def bajada(self, s, size=8.2, color=GRIS, gap=8, ancho=None):
        ancho = ancho or (self.ancho - 2 * MARGEN)
        palabras, linea, y = s.split(" "), "", self.y - size
        for w in palabras:
            if self.med(linea + " " + w, size) > ancho:
                self.texto(MARGEN, y, linea, size, color)
                y -= size + 2.5
                linea = w
            else:
                linea = (linea + " " + w).strip()
        if linea:
            self.texto(MARGEN, y, linea, size, color)
            y -= size + 2.5
        self.y = y - gap

    def seccion(self, s, size=11.5):
        self.titulo(s, size, AZUL, 6)
        self.linea(MARGEN, self.y + 2, self.ancho - MARGEN, self.y + 2, AZUL, 1.0)
        self.y -= 4

    def sub(self, s, size=9.0):
        if self.y - size < MARGEN + 24:
            self.nueva_pagina()
            self.pie(pagina=len(self.ops), total=1)
        self.texto(MARGEN, self.y - size, s, size, AZUL, "F2")
        self.y -= size + 5

    # --------------------------------------------------------------- salida
    def guardar(self, ruta: str):
        # renumera el numero de pagina real en el pie
        total = len(self.ops)
        for i, ops in enumerate(self.ops, 1):
            ops[:] = [re.sub(r"pagina \d+ de \d+", "pagina %d de %d" % (i, total), op)
                      for op in ops]
        objetos: list[bytes] = []

        def obj(b: bytes) -> int:
            objetos.append(b)
            return len(objetos)

        n_pages = len(self.ops)
        catalogo = 1
        paginas = 2
        f1, f2 = 3, 4
        first_page_obj = 5
        ids_pag = [first_page_obj + 2 * i for i in range(n_pages)]
        objetos += [b"", b"", b"", b""]     # placeholders 1..4

        for i, ops in enumerate(self.ops):
            flujo = zlib.compress("\n".join(ops).encode("cp1252", "replace"))
            pid = obj(("<< /Type /Page /Parent %d 0 R /MediaBox [0 0 %.0f %.0f] "
                       "/Resources << /Font << /F1 %d 0 R /F2 %d 0 R >> >> /Contents %d 0 R >>"
                       % (paginas, A4L_W, A4L_H, f1, f2, first_page_obj + 2 * i + 1)
                       ).encode("latin-1"))
            cid = obj(b"<< /Length %d /Filter /FlateDecode >>\nstream\n" % len(flujo)
                      + flujo + b"\nendstream")
            assert pid == ids_pag[i] and cid == first_page_obj + 2 * i + 1

        objetos[catalogo - 1] = ("<< /Type /Catalog /Pages %d 0 R >>" % paginas).encode()
        objetos[paginas - 1] = ("<< /Type /Pages /Count %d /Kids [%s] >>"
                                % (n_pages, " ".join("%d 0 R" % i for i in ids_pag))).encode()
        objetos[f1 - 1] = b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica /Encoding /WinAnsiEncoding >>"
        objetos[f2 - 1] = b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica-Bold /Encoding /WinAnsiEncoding >>"

        info = obj(("/Title (%s) /Producer (generar_kit.py) /Creator (generar_kit.py)"
                    % _esc(self.titulo_doc).decode("cp1252", "replace")).encode("latin-1"))
        out = bytearray(b"%PDF-1.4\n%\xe2\xe3\xcf\xd3\n")
        offsets = []
        for i, body in enumerate(objetos, 1):
            offsets.append(len(out))
            out += b"%d 0 obj\n" % i + body + b"\nendobj\n"
        xref = len(out)
        out += b"xref\n0 %d\n" % (len(objetos) + 1)
        out += b"0000000000 65535 f \n"
        for o in offsets:
            out += b"%010d 00000 n \n" % o
        out += (b"trailer\n<< /Size %d /Root %d 0 R /Info %d 0 R >>\nstartxref\n%d\n%%%%EOF"
                % (len(objetos) + 1, catalogo, info, xref))
        Path(ruta).write_bytes(bytes(out))
        return ruta
