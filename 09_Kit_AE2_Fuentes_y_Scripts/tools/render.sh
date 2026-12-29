#!/usr/bin/env bash
# render.sh — Regenera el PNG y el PDF del diagrama a partir del SVG.
#
# Dependencias: ImageMagick (convert), Pillow o pdftoppm. Opcionalmente LibreOffice.
# Uso:  bash tools/render.sh
set -euo pipefail

cd "$(dirname "$0")/.."
SVG="12_DIAGRAMA_TOPOLOGIA_AE2.svg"
PNG="12_DIAGRAMA_TOPOLOGIA_AE2.png"
PDF="12_DIAGRAMA_TOPOLOGIA_AE2.pdf"

[ -f "$SVG" ] || { echo "falta $SVG: corré primero python3 tools/generar_kit_ae2.py"; exit 1; }

# PNG a ~150 dpi (el SVG mide 1640 x 1010 px, queda ≈ 2390 x 1470 px)
if command -v convert >/dev/null; then
  convert -background white -density 150 "$SVG" -resize 2000x "$PNG"
else
  echo "falta ImageMagick (convert)"; exit 1
fi
echo "OK  $PNG  ($(identify -format '%wx%h' "$PNG"))"

# PDF de una sola pagina a partir del PNG
python3 - "$PNG" "$PDF" <<'PY'
import sys
from PIL import Image
src, dst = sys.argv[1], sys.argv[2]
im = Image.open(src).convert("RGB")
im.save(dst, "PDF", resolution=150.0)
print("OK  %s  (%s)" % (dst, "x".join(map(str, im.size))))
PY
