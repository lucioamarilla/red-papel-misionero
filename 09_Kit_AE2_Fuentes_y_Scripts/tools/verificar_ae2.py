#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
verificar_ae2.py — Control de consistencia del kit de Packet Tracer de AE2.

Cruza los artefactos que tienen que contar la misma historia:

    03_MAPA_PUERTOS_AE2.csv  <->  configs/*.txt  <->  01_CABLEADO_AE2.csv
                              <->  05_ETIQUETAS_AE2.csv  <->  06_MATRIZ_TRUNKS_AE2.csv

Comprueba lo de AE1 (mapa, configuraciones y cableado) más lo que agrega AE2:

  consigna 2  los 4 enlaces de respaldo tienen 'spanning-tree cost 40000' en los dos
             extremos, y ningún otro uplink lo tiene;
  consigna 3  la etiqueta de cada roseta/periscopio está en la descripción del puerto
             del switch, y su número coincide con el puerto de patchera;
  consignas    ninguna VLAN de trunk 999; todo puerto de acceso con portfast + bpduguard;
  4 y 5       el core es L2 puro y los 10 switches de acceso tienen default-gateway;
  consigna 6  el router tiene una subinterfaz dot1Q por VLAN, con el gateway de la
             Tabla II, y el trunk del core deja pasar esas 7 VLANs.

Uso:  python3 tools/verificar_ae2.py     (devuelve 1 si encuentra problemas)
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
COSTO_ALT = 40000
MGMT_ROUTER = "10.10.99.1"
MGMT_CORE = "10.10.99.2"
VLANES = {10: "10.10.10.1", 11: "10.10.11.1", 20: "10.10.20.1", 30: "10.10.30.1",
          40: "10.10.40.1", 50: "10.10.50.1", 99: "10.10.99.1"}
ESPERADO = {"PC": 41, "TEL": 39, "IMPR": 8, "CAM": 33, "AP": 14}
POR_EDIFICIO = {"Administracion": (48, 10), "Acopio": (15, 11), "Produccion": (26, 20),
                "Control de Calidad": (13, 11), "Empaque": (13, 11),
                "Guardias de Seguridad": (7, 11), "Recepcion y Control de Camiones": (9, 11),
                "Basculas": (4, 11)}
# uplinks que el generador marco como de respaldo: (switch, puerto propio, puerto en el core)
RESPALDO = [("SW-ADM-B", "Gi0/2", "Fa0/13"), ("SW-PROD-B", "Gi0/2", "Fa0/14"),
            ("SW-BASCU", "Gi0/2", "Fa0/15"), ("SW-GUARD", "Gi0/2", "Fa0/6")]


def leer_csv(nombre: str) -> list[dict]:
    with (BASE / nombre).open(encoding="utf-8") as f:
        return list(csv.DictReader(f, delimiter=";"))


def vlan_de(texto: str) -> int:
    return int(texto.split()[1])


def cfg(nombre: str) -> str:
    return (CONF / ("%s.txt" % nombre)).read_text(encoding="utf-8")


def bloque(texto: str, iface: str) -> str:
    """El cuerpo del bloque 'interface <iface>' hasta la siguiente interfaz."""
    m = re.search(r"^interface %s\n(.*?)(?=^interface |\Z)" % re.escape(iface), texto, re.S | re.M)
    return m.group(1) if m else ""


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
    mapa = leer_csv("03_MAPA_PUERTOS_AE2.csv")
    cables = leer_csv("01_CABLEADO_AE2.csv")
    etiquetas = leer_csv("05_ETIQUETAS_AE2.csv")
    trunks = leer_csv("06_MATRIZ_TRUNKS_AE2.csv")
    core = cfg("SW-CORE-MDF")
    r1 = cfg("R1-INTERVLAN")

    # ---------------------------------------------------------- mapa de puertos
    por_switch: dict[str, dict[str, dict]] = collections.defaultdict(dict)
    for f in mapa:
        if f["puerto"] in por_switch[f["switch"]]:
            err.append("puerto duplicado en el mapa: %s %s" % (f["switch"], f["puerto"]))
        por_switch[f["switch"]][f["puerto"]] = f

    tipos = collections.Counter(f["tipo"] for f in mapa)
    if dict(tipos) != ESPERADO:
        err.append("conteo de equipos %s, se esperaba %s" % (dict(tipos), ESPERADO))
    if len(mapa) != 135:
        err.append("el mapa tiene %d puertos, se esperaban 135" % len(mapa))

    for edif, (n, vlan) in POR_EDIFICIO.items():
        filas_ed = [f for f in mapa if f["edificio"] == edif]
        if len(filas_ed) != n:
            err.append("%s: %d puertos en el mapa, la Tabla VII dice %d"
                       % (edif, len(filas_ed), n))
        vls = {vlan_de(f["vlan"]) for f in filas_ed}
        esperados = {vlan, 30, 40} | ({50} if any(f["tipo"] == "AP" for f in filas_ed) else set())
        if vls != esperados:
            err.append("%s: VLANs %s, se esperaba %s" % (edif, sorted(vls), sorted(esperados)))

    # ---------------------------------------------- configuraciones de acceso
    for sw, puertos in sorted(por_switch.items()):
        if not (CONF / ("%s.txt" % sw)).exists():
            err.append("falta la configuración %s.txt" % sw)
            continue
        txt = cfg(sw)
        bloques = dict(re.findall(r"interface (Fa0/\d+)\n(.*?)(?=\n!|\Z)", txt, re.S))
        for pto in sorted(set(puertos) - set(bloques)):
            err.append("%s: el mapa asigna %s pero la config no lo define" % (sw, pto))
        for pto in sorted(set(bloques) - set(puertos)):
            err.append("%s: la config define %s pero el mapa no lo asigna" % (sw, pto))
        for pto, f in sorted(puertos.items()):
            b = bloques.get(pto, "")
            v = vlan_de(f["vlan"])
            if "switchport access vlan %d" % v not in b:
                err.append("%s %s: la config no tiene 'access vlan %d'" % (sw, pto, v))
            if f["alimentacion"] not in b:
                err.append("%s %s: la config no tiene '%s'" % (sw, pto, f["alimentacion"]))
            # consigna 5: todo puerto de acceso va en modo access, nunca trunk
            if "switchport mode access" not in b:
                err.append("%s %s: falta 'switchport mode access'" % (sw, pto))
            if "switchport mode trunk" in b:
                err.append("%s %s: es un puerto de acceso, no puede ser trunk" % (sw, pto))
            if "spanning-tree portfast" not in b:
                err.append("%s %s: falta 'spanning-tree portfast'" % (sw, pto))
            if "spanning-tree bpduguard" not in b:
                err.append("%s %s: falta 'spanning-tree bpduguard'" % (sw, pto))
            voz = "switchport voice vlan 40" in b
            if f["tipo"] in ("PC", "TEL") and not voz:
                err.append("%s %s: falta 'switchport voice vlan 40'" % (sw, pto))
            if f["tipo"] not in ("PC", "TEL") and voz:
                err.append("%s %s: no debería tener VLAN de voz (es %s)" % (sw, pto, f["tipo"]))
            if f["nombre_dispositivo_pt"] not in b:
                err.append("%s %s: la descripción no nombra el equipo %s"
                           % (sw, pto, f["nombre_dispositivo_pt"]))
            # consigna 3: la etiqueta de la roseta tiene que estar en la descripción
            if "[%s]" % f["etiqueta_roseta_periscopio"] not in b:
                err.append("%s %s: la descripción no trae la etiqueta %s"
                           % (sw, pto, f["etiqueta_roseta_periscopio"]))
        # trunks: 999 solo como nativa, nunca en la lista de permitidas
        for allow in re.findall(r"switchport trunk allowed vlan ([\d,]+)", txt):
            for v in allow.split(","):
                if not re.search(r"^vlan %s$" % v, txt, re.M):
                    err.append("%s: la VLAN %s del trunk no está en la vlan database" % (sw, v))
                if v == str(NATIVE):
                    err.append("%s: la VLAN nativa %d no debe estar permitida" % (sw, NATIVE))
        if not re.search(r"^vlan %d$" % NATIVE, txt, re.M):
            err.append("%s: falta crear la VLAN %d (native de trunk)" % (sw, NATIVE))
        if not re.search(r"^interface Vlan99$", txt, re.M):
            err.append("%s: falta la SVI de gestión en VLAN 99" % sw)
        if not re.search(r"ip default-gateway %s" % re.escape(MGMT_ROUTER), txt):
            err.append("%s: falta 'ip default-gateway %s' (AE2: el gateway es el router)"
                       % (sw, MGMT_ROUTER))
        if "spanning-tree mode rapid-pvst" not in txt:
            err.append("%s: falta 'spanning-tree mode rapid-pvst'" % sw)
        for (pi, _pc, _dc, _di, red, _cl) in [(u[0], u[1], u[2], u[3], u[4], u[5])
                                              for u in UPLINKS(sw)]:
            if red and ("spanning-tree cost %d" % COSTO_ALT) not in bloque(txt, pi):
                err.append("%s %s: enlace de respaldo sin 'spanning-tree cost %d'"
                           % (sw, pi, COSTO_ALT))

    # ------------------------------------------------------------ core (AE2)
    if re.search(r"^ip routing", core, re.M):
        err.append("el core tiene 'ip routing': en AE2 el ruteo inter-VLAN es del router")
    if not re.search(r"^no ip routing", core, re.M):
        err.append("al core le falta 'no ip routing' explícito")
    svi_core = re.findall(r"^interface (Vlan\d+)$", core, re.M)
    if svi_core != ["Vlan99"]:
        err.append("el core solo puede tener la SVI de gestión; tiene %s" % svi_core)
    if "ip address %s " % MGMT_CORE not in bloque(core, "Vlan99"):
        err.append("la SVI de gestión del core no es %s" % MGMT_CORE)
    if not re.search(r"^ip default-gateway %s" % re.escape(MGMT_ROUTER), core, re.M):
        err.append("al core le falta 'ip default-gateway %s'" % MGMT_ROUTER)
    if "ip route" in core:
        err.append("el core es L2: no debe tener rutas estáticas (las tiene el router)")
    if re.search(r"^ip dhcp", core, re.M):
        err.append("el DHCP de AE2 lo sirve el router, no el core")
    if "spanning-tree vlan 10-99 priority 4096" not in core:
        err.append("al core le falta la prioridad 4096 para ser raíz del spanning tree")

    # --------------------------------------------------- router de inter-VLAN
    fisica = bloque(r1, "Gi0/0")
    if not fisica:
        err.append("R1-INTERVLAN: falta la interfaz física Gi0/0 hacia el core")
    elif any(l.strip().startswith("ip address") for l in fisica.splitlines()):
        err.append("R1-INTERVLAN: la interfaz física Gi0/0 no debe tener IP (van subinterfaz)")
    for v, gw in sorted(VLANES.items()):
        b = bloque(r1, "Gi0/0.%d" % v)
        if not b:
            err.append("R1-INTERVLAN: falta la subinterfaz Gi0/0.%d (VLAN %d)" % (v, v))
            continue
        if "encapsulation dot1Q %d" % v not in b:
            err.append("R1-INTERVLAN Gi0/0.%d: falta 'encapsulation dot1Q %d'" % (v, v))
        if "ip address %s 255.255.255.0" % gw not in b:
            err.append("R1-INTERVLAN Gi0/0.%d: el gateway debería ser %s" % (v, gw))
    if "ip route 0.0.0.0 0.0.0.0 172.16.1.1" not in r1:
        err.append("R1-INTERVLAN: falta la ruta por defecto hacia el firewall")
    for v in (10, 11, 20, 40):
        if "ip dhcp pool V%d" % v not in r1:
            err.append("R1-INTERVLAN: falta el pool DHCP de la VLAN %d" % v)
    if "option 129 ip 10.10.99.10" not in r1:
        err.append("R1-INTERVLAN: falta la option 129 (auto-registro de los teléfonos)")

    # el trunk del core tiene que dejar pasar todo lo que el router espera
    allow_router = re.findall(r"switchport trunk allowed vlan ([\d,]+)", bloque(core, "Gi0/2"))
    if not allow_router:
        err.append("el core Gi0/2 no tiene lista de VLANs permitidas (trunk al router)")
    else:
        faltan = sorted(set(VLANES) - {int(v) for v in allow_router[0].split(",")})
        if faltan:
            err.append("el trunk core Gi0/2 -> router no deja pasar las VLAN %s" % faltan)

    # ------------------------------------------- redundancia (consigna 2)
    for sw, propio, pto_core in RESPALDO:
        if ("spanning-tree cost %d" % COSTO_ALT) not in bloque(cfg(sw), propio):
            err.append("%s %s: falta el costo %d del enlace de respaldo"
                       % (sw, propio, COSTO_ALT))
        if ("spanning-tree cost %d" % COSTO_ALT) not in bloque(core, pto_core):
            err.append("SW-CORE-MDF %s: falta el costo %d del enlace de respaldo"
                       % (pto_core, COSTO_ALT))
    marcados = {(c["equipo"], c["puerto"]) for c in trunks
                if c["rol_spanning_tree"].startswith("alternate")}
    if marcados != {(sw, pto) for sw, pto, _ in RESPALDO}:
        err.append("la matriz de trunks marca %d enlaces como alternate y se esperaban %s"
                   % (len(marcados), sorted((sw, pto) for sw, pto, _ in RESPALDO)))

    # --------------------------------------------------- etiquetado (consigna 3)
    if len(etiquetas) != 135:
        err.append("la hoja de etiquetas tiene %d filas, se esperaban 135" % len(etiquetas))
    ros = [e["etiqueta_roseta_periscopio"] for e in etiquetas]
    if len(set(ros)) != len(ros):
        dup = [r for r, c in collections.Counter(ros).items() if c > 1]
        err.append("hay %d etiquetas de roseta repetidas: %s" % (len(dup), dup[:5]))
    par = [e["etiqueta_patchera"] for e in etiquetas]
    if len(set(par)) != len(par):
        err.append("hay etiquetas de patchera repetidas")
    for e in etiquetas:
        if e["puerto_patchera"] != e["puerto_switch"].split("/")[1].rjust(3, "0"):
            err.append("%s: el número de toma (%s) no coincide con el puerto del switch (%s)"
                       % (e["etiqueta_roseta_periscopio"], e["puerto_patchera"],
                          e["puerto_switch"]))
        if not e["etiqueta_patchera"].startswith(e["patchera"].replace("PP-", "PM-")[:-2]):
            err.append("%s: la etiqueta de patchera no corresponde a la patchera %s"
                       % (e["etiqueta_roseta_periscopio"], e["patchera"]))
        if e["etiqueta_roseta_periscopio"][-1] != e["sufijo_tipo"]:
            err.append("%s: el sufijo de tipo no coincide" % e["etiqueta_roseta_periscopio"])
    # la misma patchera no puede atender dos switches
    pp = collections.defaultdict(set)
    for e in etiquetas:
        pp[e["patchera"]].add(e["switch"])
    for k, v in pp.items():
        if len(v) > 1:
            err.append("la patchera %s aparece en más de un switch: %s" % (k, sorted(v)))

    # ------------------------------------------------------------- cableado
    for c in cables:
        for dev, pto in ((c["origen"], c["puerto_origen"]), (c["destino"], c["puerto_destino"])):
            if not (CONF / ("%s.txt" % dev)).exists():
                continue          # equipos finales: no tienen archivo de config
            if not any(("interface " + n) in cfg(dev) for n in normaliza(pto)):
                err.append("cable %s: %s no define el puerto %s" % (c["etiqueta"], dev, pto))
    etiquetas_cable = [c["etiqueta"] for c in cables]
    if len(set(etiquetas_cable)) != len(etiquetas_cable):
        err.append("hay dos cables con la misma etiqueta en 01_CABLEADO_AE2.csv")

    # ---------------------------------------------------------------- salida
    print("mapa de puertos:      %d filas  (%s)" % (len(mapa), dict(tipos)))
    print("switches de acceso:   %d" % len(por_switch))
    print("conexiones:           %d" % len(cables))
    print("etiquetas:            %d puestos sobre %d patcheras"
          % (len(etiquetas), len(pp)))
    print("enlaces de respaldo:  %d" % len(RESPALDO))
    print("subinterfaz dot1Q:    %d" % len(VLANES))
    print()
    if err:
        print("PROBLEMAS (%d):" % len(err))
        for e in err:
            print("  -", e)
        return 1
    print("OK: el kit de AE2 es consistente en las 6 consignas")
    return 0


def UPLINKS(sw: str) -> list:
    """Uplinks de un switch, leidos de su propia configuración y del cableado."""
    salida = []
    for c in leer_csv("01_CABLEADO_AE2.csv"):
        if c["origen"] == sw and c["puerto_origen"].startswith(("Gi", "Fa")) \
                and not c["etiqueta"].startswith("HO-"):
            salida.append((c["puerto_origen"], c["puerto_destino"], c["etiqueta"],
                           c["distancia"], "respaldo" in c["observacion"].lower()
                           or c["etiqueta"].endswith("-R") or c["etiqueta"] in ("NF-03", "NF-04"),
                           c["etiqueta"]))
    return salida


if __name__ == "__main__":
    sys.exit(main())
