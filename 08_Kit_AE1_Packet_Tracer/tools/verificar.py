#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
verificar.py — Control de consistencia del kit de Packet Tracer.

Cruza los tres artefactos que tienen que contar la misma historia:
  03_MAPA_PUERTOS.csv  <->  configs/*.txt  <->  01_CABLEADO.csv

Comprueba que:
  * cada puerto del mapa tiene su bloque "interface" en la configuración, con la misma VLAN;
  * los puertos de PC y teléfono tienen VLAN de voz, y el resto no;
  * la alimentación (PoE) del mapa coincide con la del switch;
  * todo trunk usa una VLAN que exista en la base de VLANs del switch;
  * todo cable del backbone menciona un puerto que exista en las dos configuraciones;
  * los conteos por edificio coinciden con la Tabla IV/VII del informe.

Uso:  python3 tools/verificar.py     (devuelve 1 si encuentra problemas)
"""

from __future__ import annotations

import collections
import csv
import pathlib
import re
import sys

BASE = pathlib.Path(__file__).resolve().parent.parent
CONF = BASE / "configs"
NATIVE = 999
ESPERADO = {"PC": 41, "TEL": 39, "IMPR": 8, "CAM": 33, "AP": 14}
POR_EDIFICIO = {"Administracion": (48, 10), "Acopio": (15, 11), "Produccion": (26, 20),
                "Control de Calidad": (13, 11), "Empaque": (13, 11),
                "Guardias de Seguridad": (7, 11), "Recepcion y Control de Camiones": (9, 11),
                "Basculas": (4, 11)}


def leer_csv(nombre: str) -> list[dict]:
    with (BASE / nombre).open(encoding="utf-8") as f:
        return list(csv.DictReader(f, delimiter=";"))


def vlan_de(texto: str) -> int:
    return int(texto.split()[1])


LARGO = {"Fa0/": "FastEthernet0/", "Fi0/": "FastEthernet0/", "Gi0/": "GigabitEthernet0/",
         "Gig0/": "GigabitEthernet0/", "Te0/": "TenGigabitEthernet0/"}
CORTO = {"FastEthernet0/": "Fa0/", "GigabitEthernet0/": "Gi0/"}


def normaliza(pto: str) -> set:
    """Formas largas y abreviadas de un nombre de interfaz, para comparar."""
    base = pto.split()[0].split(" (")[0]
    out = {base}
    for a, l in LARGO.items():
        if base.startswith(a):
            out.add(l + base[len(a):])
    for c, l in CORTO.items():
        if base.startswith(c):
            out.add(c + base[len(c):])
    return out


def main() -> int:
    err: list[str] = []
    mapa = leer_csv("03_MAPA_PUERTOS.csv")
    cables = leer_csv("01_CABLEADO.csv")

    # ---------------------------------------------------------- mapa de puertos
    por_switch: dict[str, dict[str, dict]] = collections.defaultdict(dict)
    for f in mapa:
        clave = (f["switch"], f["puerto"])
        if clave in [(k, p) for k, ps in por_switch.items() for p in ps]:
            err.append("puerto duplicado en el mapa: %s %s" % clave)
        por_switch[f["switch"]][f["puerto"]] = f

    tipos = collections.Counter(f["tipo"] for f in mapa)
    if dict(tipos) != ESPERADO:
        err.append("conteo de equipos %s, se esperaba %s" % (dict(tipos), ESPERADO))
    if len(mapa) != 135:
        err.append("el mapa tiene %d puertos, se esperaban 135" % len(mapa))

    por_edif = collections.Counter(f["edificio"] for f in mapa)
    for edif, (n, vlan) in POR_EDIFICIO.items():
        if por_edif.get(edif) != n:
            err.append("%s: %s puertos en el mapa, la Tabla VII dice %d"
                       % (edif, por_edif.get(edif), n))
        filas_ed = [f for f in mapa if f["edificio"] == edif]
        vls = {vlan_de(f["vlan"]) for f in filas_ed}
        # un edificio usa su VLAN de datos, la de voz, la de CCTV y, si tiene AP, la de Wi-Fi
        esperados = {vlan, 30, 40} | ({50} if any(f["tipo"] == "AP" for f in filas_ed) else set())
        if vls != esperados:
            err.append("%s: VLANs %s, se esperaba %s" % (edif, sorted(vls), sorted(esperados)))

    # ---------------------------------------------- configuraciones de acceso
    for sw, puertos in sorted(por_switch.items()):
        ruta = CONF / ("%s.txt" % sw)
        if not ruta.exists():
            err.append("falta la configuración %s" % ruta.name)
            continue
        txt = ruta.read_text(encoding="utf-8")
        bloques = dict(re.findall(r"interface (Fa0/\d+)\n(.*?)(?=\n!|\Z)", txt, re.S))
        for pto in sorted(set(puertos) - set(bloques)):
            err.append("%s: el mapa asigna %s pero la config no lo define" % (sw, pto))
        for pto in sorted(set(bloques) - set(puertos)):
            err.append("%s: la config define %s pero el mapa no lo asigna" % (sw, pto))
        for pto, f in sorted(puertos.items()):
            b = bloques.get(pto, "")
            if "switchport access vlan %d" % vlan_de(f["vlan"]) not in b:
                err.append("%s %s: la config no tiene 'access vlan %s'"
                           % (sw, pto, vlan_de(f["vlan"])))
            if f["alimentacion"] not in b:
                err.append("%s %s: la config no tiene '%s'" % (sw, pto, f["alimentacion"]))
            voz = "switchport voice vlan 40" in b
            if f["tipo"] in ("PC", "TEL") and not voz:
                err.append("%s %s: falta 'switchport voice vlan 40' (puesto de trabajo)" % (sw, pto))
            if f["tipo"] not in ("PC", "TEL") and voz:
                err.append("%s %s: no debería tener VLAN de voz (es %s)" % (sw, pto, f["tipo"]))
            if f["nombre_dispositivo_pt"] not in b:
                err.append("%s %s: la descripción no nombra el equipo %s"
                       % (sw, pto, f["nombre_dispositivo_pt"]))
        for allow in re.findall(r"switchport trunk allowed vlan ([\d,]+)", txt):
            for v in allow.split(","):
                if not re.search(r"^vlan %s$" % v, txt, re.M):
                    err.append("%s: la VLAN %s del trunk no está en la vlan database" % (sw, v))
                if v == str(NATIVE):
                    err.append("%s: la VLAN nativa %d no debe estar permitida en el trunk" % (sw, NATIVE))
        if not re.search(r"^vlan %d$" % NATIVE, txt, re.M):
            err.append("%s: falta crear la VLAN %d (native de trunk)" % (sw, NATIVE))
        if "interface Vlan99" not in txt:
            err.append("%s: falta la SVI de gestión en VLAN 99" % sw)
        mgmt = re.search(r"interface Vlan99.*?ip address (\S+)", txt, re.S)
        if not mgmt:
            err.append("%s: la SVI de gestión no tiene dirección IP" % sw)

    # ----------------------------------------------------- SVI sin duplicados
    svis = {}
    for f in sorted(CONF.glob("SW-*.txt")):
        m = re.search(r"interface Vlan99.*?ip address (\S+)", f.read_text(encoding="utf-8"), re.S)
        if m:
            if m.group(1) in svis:
                err.append("la IP de gestión %s está repetida en %s y %s"
                           % (m.group(1), svis[m.group(1)], f.name))
            svis[m.group(1)] = f.name

    # ------------------------------------------------------------- cableado
    for c in cables:
        for dev, pto in ((c["origen"], c["puerto_origen"]), (c["destino"], c["puerto_destino"])):
            ruta = CONF / ("%s.txt" % dev)
            if not ruta.exists():
                continue          # equipos finales: no tienen archivo de config
            txt = ruta.read_text(encoding="utf-8")
            if not any(("interface " + n) in txt for n in normaliza(pto)):
                err.append("cable %s: %s no define el puerto %s" % (c["etiqueta"], dev, pto))

    # ---------------------------------------------------------------- salida
    print("mapa de puertos: %d filas" % len(mapa))
    print("  por tipo: %s" % dict(tipos))
    print("switches de acceso: %d" % len(por_switch))
    print("conexiones en la tabla de cableado: %d" % len(cables))
    print("IPs de gestión en VLAN 99: %d (%s)" % (len(svis), ", ".join(sorted(svis))))
    print()
    if err:
        print("PROBLEMAS (%d):" % len(err))
        for e in err:
            print("  -", e)
        return 1
    print("OK: mapa de puertos, configuraciones y cableado son consistentes")
    return 0


if __name__ == "__main__":
    sys.exit(main())
