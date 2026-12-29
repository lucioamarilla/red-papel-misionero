#!/usr/bin/env python3
# plantillas_docx.py — Deriva las plantillas DOCX de entrega desde tools/plantilla_base.docx.
#
# La base es una copia del docx de referencia del usuario (Descargas/
# 10_Lucio_Amarilla_Informe_Gerencial-Version_4-1.docx). Acá se le inyectan
# los estilos que pandoc necesita y la base no trae, más el membrete:
#
#   SourceCode / VerbatimChar : bloques de config monoespaciados 9.5 pt
#                               sobre fondo #1E1E1E (texto #EAEAEA)
#   Table                     : cabecera #1F497D con texto blanco, filas
#                               alternas F2F6FA, bordes sutiles
#   Hyperlink, TOCHeading,
#   Caption..., Compact, etc. : estilos que el docx de pandoc referencia
#   header/footer             : membrete (Papel Misionero | UCU) + página
#
# Salida (siempre reconstruida desde la base):
#   tools/plantilla_pm_profesional.docx
#   tools/plantilla_pm_academica.docx
#
#   python3 tools/plantillas_docx.py
import re
import shutil
import zipfile
from pathlib import Path

KIT = Path(__file__).resolve().parent.parent
BASE = KIT / "tools" / "plantilla_base.docx"
OUT_PROF = KIT / "tools" / "plantilla_pm_profesional.docx"
OUT_ACA = KIT / "tools" / "plantilla_pm_academica.docx"

W = 'xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"'
R = 'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"'

# ---------------------------------------------------------------- estilos
ESTILOS = """
<w:style w:type="character" w:styleId="DefaultParagraphFont"><w:name w:val="Default Paragraph Font"/><w:uiPriority w:val="99"/><w:semiHidden/><w:unhideWhenUsed/></w:style>
<w:style w:type="paragraph" w:customStyle="1" w:styleId="SourceCode">
  <w:name w:val="Source Code"/><w:basedOn w:val="Normal"/><w:link w:val="VerbatimChar"/><w:uiPriority w:val="99"/>
  <w:pPr><w:wordWrap w:val="off"/><w:spacing w:before="0" w:after="0" w:line="240" w:lineRule="auto"/><w:shd w:val="clear" w:color="auto" w:fill="1E1E1E"/><w:ind w:left="170" w:right="170"/></w:pPr>
  <w:rPr><w:rFonts w:ascii="Courier New" w:hAnsi="Courier New" w:cs="Courier New"/><w:color w:val="EAEAEA"/><w:sz w:val="19"/><w:szCs w:val="19"/></w:rPr>
</w:style>
<w:style w:type="character" w:customStyle="1" w:styleId="VerbatimChar">
  <w:name w:val="Verbatim Char"/><w:basedOn w:val="DefaultParagraphFont"/><w:link w:val="SourceCode"/><w:uiPriority w:val="99"/>
  <w:rPr><w:rFonts w:ascii="Courier New" w:hAnsi="Courier New" w:cs="Courier New"/><w:shd w:val="clear" w:color="auto" w:fill="1E1E1E"/><w:color w:val="EAEAEA"/><w:sz w:val="19"/><w:szCs w:val="19"/></w:rPr>
</w:style>
<w:style w:type="paragraph" w:customStyle="1" w:styleId="Compact">
  <w:name w:val="Compact"/><w:basedOn w:val="Normal"/><w:uiPriority w:val="99"/>
  <w:pPr><w:contextualSpacing/></w:pPr>
</w:style>
<w:style w:type="paragraph" w:customStyle="1" w:styleId="FirstParagraph">
  <w:name w:val="First Paragraph"/><w:basedOn w:val="Normal"/><w:uiPriority w:val="99"/>
</w:style>
<w:style w:type="paragraph" w:customStyle="1" w:styleId="BodyText">
  <w:name w:val="Body Text"/><w:basedOn w:val="Normal"/><w:uiPriority w:val="99"/>
  <w:pPr><w:spacing w:after="120" w:line="276" w:lineRule="auto"/></w:pPr>
</w:style>
<w:style w:type="table" w:customStyle="1" w:styleId="Table">
  <w:name w:val="Table"/><w:basedOn w:val="TableNormal"/><w:uiPriority w:val="59"/>
  <w:tblPr>
    <w:tblBorders>
      <w:top w:val="single" w:sz="4" w:space="0" w:color="BFBFBF"/>
      <w:left w:val="single" w:sz="4" w:space="0" w:color="BFBFBF"/>
      <w:bottom w:val="single" w:sz="4" w:space="0" w:color="BFBFBF"/>
      <w:right w:val="single" w:sz="4" w:space="0" w:color="BFBFBF"/>
      <w:insideH w:val="single" w:sz="4" w:space="0" w:color="D9D9D9"/>
      <w:insideV w:val="single" w:sz="4" w:space="0" w:color="D9D9D9"/>
    </w:tblBorders>
    <w:tblCellMar><w:top w:w="60" w:type="dxa"/><w:left w:w="100" w:type="dxa"/><w:bottom w:w="60" w:type="dxa"/><w:right w:w="100" w:type="dxa"/></w:tblCellMar>
  </w:tblPr>
  <w:tblStylePr w:type="firstRow">
    <w:rPr><w:b/><w:color w:val="FFFFFF"/></w:rPr>
    <w:tcPr><w:shd w:val="clear" w:color="auto" w:fill="1F497D"/></w:tcPr>
  </w:tblStylePr>
  <w:tblStylePr w:type="band1Horz">
    <w:tcPr><w:shd w:val="clear" w:color="auto" w:fill="F2F6FA"/></w:tcPr>
  </w:tblStylePr>
</w:style>
<w:style w:type="paragraph" w:customStyle="1" w:styleId="Placeholder">
  <w:name w:val="Placeholder"/><w:basedOn w:val="Normal"/><w:uiPriority w:val="99"/>
  <w:pPr>
    <w:shd w:val="clear" w:color="auto" w:fill="FFF6F6"/>
    <w:pBdr>
      <w:top w:val="dashed" w:sz="8" w:space="4" w:color="C0504D"/>
      <w:left w:val="dashed" w:sz="8" w:space="4" w:color="C0504D"/>
      <w:bottom w:val="dashed" w:sz="8" w:space="4" w:color="C0504D"/>
      <w:right w:val="dashed" w:sz="8" w:space="4" w:color="C0504D"/>
    </w:pBdr>
    <w:spacing w:before="100" w:after="100"/>
  </w:pPr>
</w:style>
<w:style w:type="paragraph" w:customStyle="1" w:styleId="Advertencia">
  <w:name w:val="Advertencia"/><w:basedOn w:val="Normal"/><w:uiPriority w:val="99"/>
  <w:pPr>
    <w:shd w:val="clear" w:color="auto" w:fill="FDECEA"/>
    <w:pBdr><w:left w:val="single" w:sz="24" w:space="4" w:color="C0504D"/></w:pBdr>
    <w:spacing w:before="100" w:after="100"/><w:ind w:left="170"/>
  </w:pPr>
</w:style>
<w:style w:type="paragraph" w:customStyle="1" w:styleId="Nota">
  <w:name w:val="Nota"/><w:basedOn w:val="Normal"/><w:uiPriority w:val="99"/>
  <w:pPr>
    <w:shd w:val="clear" w:color="auto" w:fill="EAF1F8"/>
    <w:pBdr><w:left w:val="single" w:sz="24" w:space="4" w:color="1F497D"/></w:pBdr>
    <w:spacing w:before="100" w:after="100"/><w:ind w:left="170"/>
  </w:pPr>
</w:style>
<w:style w:type="paragraph" w:customStyle="1" w:styleId="Tip">
  <w:name w:val="Tip"/><w:basedOn w:val="Normal"/><w:uiPriority w:val="99"/>
  <w:pPr>
    <w:shd w:val="clear" w:color="auto" w:fill="EAF5EA"/>
    <w:pBdr><w:left w:val="single" w:sz="24" w:space="4" w:color="1F7A3D"/></w:pBdr>
    <w:spacing w:before="100" w:after="100"/><w:ind w:left="170"/>
  </w:pPr>
</w:style>
<w:style w:type="table" w:customStyle="1" w:styleId="FigureTable">
  <w:name w:val="Figure Table"/><w:basedOn w:val="TableNormal"/><w:uiPriority w:val="99"/>
  <w:tblPr>
    <w:tblBorders>
      <w:top w:val="none" w:sz="0" w:space="0" w:color="auto"/>
      <w:left w:val="none" w:sz="0" w:space="0" w:color="auto"/>
      <w:bottom w:val="none" w:sz="0" w:space="0" w:color="auto"/>
      <w:right w:val="none" w:sz="0" w:space="0" w:color="auto"/>
      <w:insideH w:val="none" w:sz="0" w:space="0" w:color="auto"/>
      <w:insideV w:val="none" w:sz="0" w:space="0" w:color="auto"/>
    </w:tblBorders>
  </w:tblPr>
</w:style>
<w:style w:type="character" w:customStyle="1" w:styleId="Hyperlink">
  <w:name w:val="Hyperlink"/><w:basedOn w:val="DefaultParagraphFont"/><w:uiPriority w:val="99"/><w:unhideWhenUsed/>
  <w:rPr><w:color w:val="1F497D"/><w:u w:val="single"/></w:rPr>
</w:style>
<w:style w:type="paragraph" w:customStyle="1" w:styleId="TOCHeading">
  <w:name w:val="TOC Heading"/><w:basedOn w:val="Normal"/><w:next w:val="Normal"/><w:uiPriority w:val="39"/><w:qFormat/>
  <w:pPr><w:keepNext/><w:spacing w:before="240" w:after="120"/><w:outlineLvl w:val="9"/></w:pPr>
  <w:rPr><w:b/><w:color w:val="1F497D"/><w:sz w:val="28"/><w:szCs w:val="28"/></w:rPr>
</w:style>
<w:style w:type="paragraph" w:customStyle="1" w:styleId="Caption">
  <w:name w:val="Caption"/><w:basedOn w:val="Normal"/><w:uiPriority w:val="35"/>
  <w:pPr><w:keepNext/><w:jc w:val="center"/><w:spacing w:before="60" w:after="160"/></w:pPr>
  <w:rPr><w:i/><w:color w:val="404040"/><w:sz w:val="18"/><w:szCs w:val="18"/></w:rPr>
</w:style>
<w:style w:type="paragraph" w:customStyle="1" w:styleId="ImageCaption">
  <w:name w:val="Image Caption"/><w:basedOn w:val="Caption"/><w:uiPriority w:val="35"/>
</w:style>
<w:style w:type="paragraph" w:customStyle="1" w:styleId="TableCaption">
  <w:name w:val="Table Caption"/><w:basedOn w:val="Caption"/><w:uiPriority w:val="35"/>
</w:style>
<w:style w:type="paragraph" w:customStyle="1" w:styleId="BlockText">
  <w:name w:val="Block Text"/><w:basedOn w:val="Normal"/><w:uiPriority w:val="99"/>
  <w:pPr><w:ind w:left="720" w:right="720"/></w:pPr>
  <w:rPr><w:i/><w:color w:val="404040"/></w:rPr>
</w:style>
<w:style w:type="paragraph" w:customStyle="1" w:styleId="FootnoteText">
  <w:name w:val="Footnote Text"/><w:basedOn w:val="Normal"/><w:uiPriority w:val="99"/>
  <w:pPr><w:spacing w:after="0" w:line="240" w:lineRule="auto"/></w:pPr>
  <w:rPr><w:sz w:val="18"/><w:szCs w:val="18"/></w:rPr>
</w:style>
<w:style w:type="character" w:customStyle="1" w:styleId="FootnoteReference">
  <w:name w:val="Footnote Reference"/><w:basedOn w:val="DefaultParagraphFont"/><w:uiPriority w:val="99"/>
  <w:rPr><w:vertAlign w:val="superscript"/></w:rPr>
</w:style>
"""

# --------------------------------------------------------------- membrete
def header_xml(variant):
    if variant == "academico":
        line1 = ("Universidad de la Cuenca del Plata · Facultad de Ingeniería", "24", "1")
        line2 = ("Ingeniería en Sistemas · Materia: Redes de Datos", "16", "0")
        cuerpo = (
            f'<w:p><w:pPr><w:jc w:val="center"/></w:pPr>'
            f'<w:r><w:rPr><w:b/><w:color w:val="1F497D"/><w:sz w:val="{line1[1]}"/></w:rPr>'
            f'<w:t xml:space="preserve">{line1[0]}</w:t></w:r></w:p>'
            f'<w:p><w:pPr><w:jc w:val="center"/><w:spacing w:after="0"/>'
            f'<w:pBdr><w:bottom w:val="single" w:sz="6" w:space="2" w:color="1F497D"/></w:pBdr></w:pPr>'
            f'<w:r><w:rPr><w:color w:val="595959"/><w:sz w:val="{line2[1]}"/></w:rPr>'
            f'<w:t xml:space="preserve">{line2[0]}</w:t></w:r></w:p>'
        )
    else:
        cuerpo = (
            f'<w:p><w:pPr><w:jc w:val="center"/>'
            f'<w:pBdr><w:bottom w:val="single" w:sz="6" w:space="2" w:color="1F497D"/></w:pBdr></w:pPr>'
            f'<w:r><w:rPr><w:b/><w:color w:val="1F497D"/><w:sz w:val="24"/></w:rPr>'
            f'<w:t>Papel Misionero</w:t></w:r></w:p>'
        )
    return f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n<w:hdr {W}>{cuerpo}</w:hdr>'


FOOTER = (
    '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
    f'<w:ftr {W}>'
    '<w:p><w:pPr><w:jc w:val="center"/></w:pPr>'
    '<w:r><w:rPr><w:color w:val="595959"/><w:sz w:val="17"/></w:rPr><w:t xml:space="preserve">Página </w:t></w:r>'
    '<w:fldSimple w:instr=" PAGE "><w:r><w:rPr><w:color w:val="595959"/><w:sz w:val="17"/></w:rPr><w:t>1</w:t></w:r></w:fldSimple>'
    '</w:p></w:ftr>'
)

REL_TIPO = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"


# ----------------------------------------------------- variante "corregido"
# Estilo del 00_Informe_Ejecutivo corregido por el usuario (Google Docs):
# cuerpo Calibri 11 pt, títulos Calibri bold #2E74B5 (13/12/11 pt),
# tabla con cabecera gris #D9D9D9, sin membrete (sin header/footer).
_HEADING_CORREGIDO = {"Heading1": "26", "Heading2": "24", "Heading3": "22"}


def _adaptar_corregido(styles: str) -> str:
    styles = styles.replace("Arial", "Calibri")          # docDefaults y afines
    for sid, sz in _HEADING_CORREGIDO.items():
        m = re.search(r'(<w:style [^>]*w:styleId="%s">)(.*?)(</w:style>)' % sid,
                      styles, re.S)
        if not m:
            continue
        rpr = (f'<w:rPr><w:rFonts w:ascii="Calibri" w:hAnsi="Calibri"/><w:b/>'
               f'<w:color w:val="2E74B5"/><w:sz w:val="{sz}"/>'
               f'<w:szCs w:val="{sz}"/></w:rPr>')
        cuerpo = m.group(2)
        if re.search(r'<w:rPr>.*?</w:rPr>', cuerpo, re.S):
            cuerpo = re.sub(r'<w:rPr>.*?</w:rPr>', rpr, cuerpo, count=1, flags=re.S)
        else:
            cuerpo += rpr
        styles = styles[:m.start()] + m.group(1) + cuerpo + m.group(3) + styles[m.end():]
    # índice: azul del estilo
    styles = styles.replace('<w:color w:val="1F497D"/><w:sz w:val="28"/><w:szCs w:val="28"/>',
                            '<w:color w:val="2E74B5"/><w:sz w:val="26"/><w:szCs w:val="26"/>')
    # tabla: cabecera gris con texto negro, sin bandas
    styles = styles.replace(
        '<w:rPr><w:b/><w:color w:val="FFFFFF"/></w:rPr>\n'
        '    <w:tcPr><w:shd w:val="clear" w:color="auto" w:fill="1F497D"/></w:tcPr>',
        '<w:rPr><w:b/><w:color w:val="000000"/></w:rPr>\n'
        '    <w:tcPr><w:shd w:val="clear" w:color="auto" w:fill="D9D9D9"/></w:tcPr>')
    styles = re.sub(r'<w:tblStylePr w:type="band1Horz">.*?</w:tblStylePr>',
                    "", styles, flags=re.S)
    # enlaces
    styles = styles.replace('<w:color w:val="1F497D"/><w:u w:val="single"/>',
                            '<w:color w:val="2E74B5"/><w:u w:val="single"/>')
    return styles


def construir(variant: str, salida: Path):
    """Construye una plantilla completa desde la base."""
    zin = zipfile.ZipFile(BASE)
    partes = {n: zin.read(n) for n in zin.namelist()}
    zin.close()

    # 1. estilos: inyectar antes de </w:styles> (+ adaptar variante corregido)
    styles = partes["word/styles.xml"].decode("utf-8")
    if 'w:styleId="SourceCode"' not in styles:
        styles = styles.replace("</w:styles>", ESTILOS + "</w:styles>")
    if variant == "corregido":
        styles = _adaptar_corregido(styles)
    partes["word/styles.xml"] = styles.encode("utf-8")

    # 2. sectPr: márgenes 2.5 cm (1417 twips); header/footer sólo si aplica
    doc = partes["word/document.xml"].decode("utf-8")
    m = re.search(r"<w:sectPr[^>]*>", doc)
    if not m:
        raise SystemExit("plantilla_base.docx sin <w:sectPr>")
    if variant != "corregido":
        ref = ('<w:headerReference w:type="default" r:id="rId101"/>'
               '<w:footerReference w:type="default" r:id="rId102"/>')
        doc = doc[: m.end()] + ref + doc[m.end():]
    doc = re.sub(
        r'<w:pgMar w:bottom="\d+" w:top="\d+" w:left="\d+" w:right="\d+"',
        '<w:pgMar w:bottom="1417" w:top="1417" w:left="1417" w:right="1417"',
        doc, count=1)
    partes["word/document.xml"] = doc.encode("utf-8")

    if variant != "corregido":
        # 3. header/footer
        partes["word/header1.xml"] = header_xml(variant).encode("utf-8")
        partes["word/footer1.xml"] = FOOTER.encode("utf-8")

        # 4. relaciones
        rels = partes["word/_rels/document.xml.rels"].decode("utf-8")
        if "rId101" not in rels:
            nuevos = (
                f'<Relationship Id="rId101" Type="{REL_TIPO}/header" Target="header1.xml"/>'
                f'<Relationship Id="rId102" Type="{REL_TIPO}/footer" Target="footer1.xml"/>'
            )
            rels = rels.replace("</Relationships>", nuevos + "</Relationships>")
        partes["word/_rels/document.xml.rels"] = rels.encode("utf-8")

        # 5. content types
        ct = partes["[Content_Types].xml"].decode("utf-8")
        if "/word/header1.xml" not in ct:
            nuevos = (
                '<Override PartName="/word/header1.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.header+xml"/>'
                '<Override PartName="/word/footer1.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.footer+xml"/>'
            )
            ct = ct.replace("</Types>", nuevos + "</Types>")
        partes["[Content_Types].xml"] = ct.encode("utf-8")

    # 6. escribir
    with zipfile.ZipFile(salida, "w", zipfile.ZIP_DEFLATED) as zout:
        for nombre, datos in partes.items():
            zout.writestr(nombre, datos)
    return salida


def main():
    for f in (OUT_PROF, OUT_ACA):
        if f.exists():
            f.unlink()
    construir("profesional", OUT_PROF)
    construir("academico", OUT_ACA)
    print(f"OK  {OUT_PROF.name}  ({OUT_PROF.stat().st_size} B)")
    print(f"OK  {OUT_ACA.name}  ({OUT_ACA.stat().st_size} B)")
    out_corr = KIT / "tools" / "plantilla_pm_corregido.docx"
    if out_corr.exists():
        out_corr.unlink()
    construir("corregido", out_corr)
    print(f"OK  {out_corr.name}  ({out_corr.stat().st_size} B)")


if __name__ == "__main__":
    main()
