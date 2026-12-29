#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
generar_kit.py
Genera el kit de topología y configuración para Cisco Packet Tracer de la
Actividad de Evaluación 1 — "Diseño de Red de Datos y Cableado Estructurado,
Planta Industrial Papel Misionero".

Fuente de verdad: Tablas I, II, IV, VI y VII del informe AE1_Redes_de_Datos.pdf.
Regenera los CSV, la tabla de puertos, el inventario, las configuraciones CLI y el SVG.

Uso:
    python3 tools/generar_kit.py
"""

from __future__ import annotations

import csv
import math
import sys
import warnings
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from pdf_min import PDF  # noqa: E402  (generador de PDF propio, sin dependencias)

warnings.filterwarnings("ignore", category=DeprecationWarning)
import crypt  # type: ignore  # noqa: E402  (hash tipo 5 de Cisco para enable secret)

BASE = Path(__file__).resolve().parents[1]
PUERTOS_POR_SWITCH = 24          # 3560-24PS: Fa0/1 .. Fa0/24
BANCOS_MAX = PUERTOS_POR_SWITCH  # un edificio puede ocupar varios switches

# ------------------------------------------------------------- credenciales
PASSWORD = "PapelMisionero2026"
SECRET = crypt.crypt(PASSWORD, "$1$PM")
USER = "netadmin"
USER_SECRET = crypt.crypt("N3t4dm1n", "$1$AD")
DOMAIN = "papelmisionero.local"
DNS1 = "10.10.99.11"     # SRV-ARCHIVOS, con el servicio DNS habilitado
DNS2 = "10.10.99.12"     # SRV-CORREO
CALL_AGENT = "10.10.99.10"
NATIVE = 999

# ------------------------------------------------------------------- VLANs
# id: (nombre, red, prefijo, gateway, usa DHCP)
VLAN = {
    10: ("Datos/Administracion", "10.10.10.0", 24, "10.10.10.1", True),
    11: ("Datos Generales", "10.10.11.0", 24, "10.10.11.1", True),
    20: ("Produccion", "10.10.20.0", 24, "10.10.20.1", True),
    30: ("CCTV", "10.10.30.0", 24, "10.10.30.1", False),
    40: ("VoIP", "10.10.40.0", 24, "10.10.40.1", True),
    50: ("Wi-Fi", "10.10.50.0", 24, "10.10.50.1", False),
    99: ("Gestion", "10.10.99.0", 24, "10.10.99.1", False),
    NATIVE: ("SIN-USO (native de trunk)", "-", 0, "-", False),
}

# Se usa solo en la documentacion (md / html / pdf), asi que va con acentuacion correcta.
# En las configuraciones de CLI los textos van sin acentos a proposito: el IOS de Packet
# Tracer trabaja en 7 bits y no los muestra bien.
OBS_VLAN = {
    10: "Exclusiva de Administración: no se asigna a ningún otro edificio.",
    11: "Datos generales de los 6 edificios remotos con PCs.",
    20: "Tráfico de PCs y sistemas del área de Producción.",
    30: "Las 33 cámaras IP; trunkeada en los 8 switches de acceso.",
    40: "39 teléfonos IP por PoE + central UCM6304.",
    50: "14 AP Wi-Fi por PoE.",
    99: "Gestión: servidores, central IP, SVI de los 10 switches y SSH.",
}

# Nombres de edificio con acentuación, sólo para la documentación.
ACC = {"Administracion": "Administración", "Recepcion": "Recepción",
       "Produccion": "Producción", "Basculas": "Básculas", "Gestion": "Gestión",
       "Camara": "Cámara", "Telefono": "Teléfono", "camara": "cámara",
       "telefono": "teléfono", "camaras": "cámaras", "telefonos": "teléfonos",
       "Punto de acceso": "Punto de acceso"}


def acc(t: str) -> str:
    for a, b in ACC.items():
        t = t.replace(a, b)
    return t

# ------------------------------------------------------------- edificios
# uplinks: (puerto en el switch, puerto en el core, ducto, longitud m, redundante)
EDIFICIOS = [
    dict(
        clave="ADM", nombre="Administracion", switch="SW-ADM", nombre_corto="Administracion",
        nombre_largo="Administracion (MDF, mismo rack que el Core)",
        en_mdf=True, vlan_datos=10, trunks=[10, 30, 40, 50, 99], mgmt="10.10.99.21",
        uplinks=[("Gi0/1", "Gi0/1", None, None, False)],
        pcs=18, tels=20, impr=3, cams=4, aps=3,
        impr_ips=["10.10.10.51", "10.10.10.52", "10.10.10.53"],
        rack="42U compartido con el Core", pos=(560, 300), pos_extra=(-64, 96),
        nota="48 puertos activos: se implementa con 2 switches de 24p (A y B) unidos por un "
             "troncal, porque Packet Tracer no siempre expone un modelo de 48p con PoE+.",
    ),
    dict(
        clave="ACPIO", nombre="Acopio", switch="SW-ACPIO", nombre_corto="Acopio",
        nombre_largo="IDF Acopio",
        en_mdf=False, vlan_datos=11, trunks=[11, 30, 40, 50, 99], mgmt="10.10.99.22",
        uplinks=[("Gi0/1", "Fa0/1", "D-02", 242, False)],
        pcs=3, tels=3, impr=1, cams=6, aps=2,
        impr_ips=["10.10.11.31"],
        rack="12U de pared", pos=(1000, 100), pos_extra=(0, 0),
        nota="",
    ),
    dict(
        clave="PROD", nombre="Produccion", switch="SW-PROD", nombre_corto="Produccion",
        nombre_largo="IDF Produccion",
        en_mdf=False, vlan_datos=20, trunks=[11, 20, 30, 40, 50, 99], mgmt="10.10.99.23",
        uplinks=[("Gi0/1", "Fa0/2", "D-01", 245, False)],
        pcs=6, tels=5, impr=1, cams=10, aps=4,
        impr_ips=["10.10.20.51"],
        rack="18U de pared", pos=(1000, 240), pos_extra=(0, 0),
        nota="Tramo de mayor EMI (motores y variadores): la fibra es inmune a esa interferencia.",
    ),
    dict(
        clave="CALID", nombre="Control de Calidad", switch="SW-CALID",
        nombre_corto="Control de Calidad", nombre_largo="IDF Control de Calidad",
        en_mdf=False, vlan_datos=11, trunks=[11, 30, 40, 50, 99], mgmt="10.10.99.24",
        uplinks=[("Gi0/1", "Fa0/3", "D-03", 111, False)],
        pcs=6, tels=3, impr=1, cams=2, aps=1,
        impr_ips=["10.10.11.41"],
        rack="12U de pared", pos=(1000, 380), pos_extra=(0, 0),
        nota="",
    ),
    dict(
        clave="EMPAQ", nombre="Empaque", switch="SW-EMPAQ", nombre_corto="Empaque",
        nombre_largo="IDF Empaque",
        en_mdf=False, vlan_datos=11, trunks=[11, 30, 40, 50, 99], mgmt="10.10.99.25",
        uplinks=[("Gi0/1", "Fa0/4", "D-04", 117, False)],
        pcs=3, tels=3, impr=1, cams=4, aps=2,
        impr_ips=["10.10.11.51"],
        rack="12U de pared", pos=(1000, 520), pos_extra=(0, 0),
        nota="",
    ),
    dict(
        clave="GUARD", nombre="Guardias de Seguridad", switch="SW-GUARD",
        nombre_corto="Guardias", nombre_largo="IDF Guardias de Seguridad",
        en_mdf=False, vlan_datos=11, trunks=[11, 30, 40, 50, 99], mgmt="10.10.99.26",
        uplinks=[("Gi0/1", "Fa0/5", "D-05", 236, False),
                 ("Gi0/2", "Fa0/6", "D-06", 80, True)],
        pcs=2, tels=2, impr=0, cams=2, aps=1,
        impr_ips=[],
        rack="12U de pared", pos=(1000, 660), pos_extra=(0, 0),
        nota="Enlace crítico (CCTV perimetral y control de accesos): segundo enlace por traza "
             "separada, conmutado por RSTP.",
    ),
    dict(
        clave="RECEP", nombre="Recepcion y Control de Camiones", switch="SW-RECEP",
        nombre_corto="Recepcion y Camiones", nombre_largo="IDF Recepcion y Control de Camiones",
        en_mdf=False, vlan_datos=11, trunks=[11, 30, 40, 50, 99], mgmt="10.10.99.27",
        uplinks=[("Gi0/1", "Fa0/7", "D-07", 176, False)],
        pcs=2, tels=2, impr=1, cams=3, aps=1,
        impr_ips=["10.10.11.61"],
        rack="12U de pared", pos=(1000, 800), pos_extra=(0, 0),
        nota="Trama compartida con Basculas por proximidad fisica (Tabla VI).",
    ),
    dict(
        clave="BASCU", nombre="Basculas", switch="SW-BASCU", nombre_corto="Basculas",
        nombre_largo="IDF Basculas",
        en_mdf=False, vlan_datos=11, trunks=[11, 30, 40, 50, 99], mgmt="10.10.99.28",
        uplinks=[("Gi0/1", "Fa0/8", "D-08", 165, False)],
        pcs=1, tels=1, impr=0, cams=2, aps=0,
        impr_ips=[],
        rack="12U de pared", pos=(1000, 940), pos_extra=(0, 0),
        nota="",
    ),
]
EDIF = {e["clave"]: e for e in EDIFICIOS}

# ------------------------------------------- equipos de red del MDF y borde
MDF_EQUIPOS = [
    dict(dev="SRV-ARCHIVOS", pto="Fa0/10", vlan=99, ip=DNS1, modelo="Server-PT",
         pos=(500, 470), pos_extra=(0, 0),
         desc="Servidor de Archivos (FTP/HTTP) + DNS, IP %s" % DNS1),
    dict(dev="SRV-CORREO", pto="Fa0/11", vlan=99, ip=DNS2, modelo="Server-PT",
         pos=(620, 470), pos_extra=(0, 0),
         desc="Servidor de Correo (SMTP/POP3), IP %s" % DNS2),
    dict(dev="CALL-AGENT", pto="Fa0/12", vlan=99, ip=CALL_AGENT, modelo="Call Agent",
         pos=(740, 470), pos_extra=(0, 0),
         desc="Central IP emulada en Packet Tracer (sustituye a la UCM6304), IP %s" % CALL_AGENT),
]

RED_BORDE = [
    dict(dev="ISP-A", modelo="Router-PT", pos=(120, 240), pos_extra=(0, 0),
         desc="Carrier primario 203.0.113.0/29, ruta fisicamente separada"),
    dict(dev="ISP-B", modelo="Router-PT", pos=(120, 340), pos_extra=(0, 0),
         desc="Carrier secundario 198.51.100.0/29, ruta fisicamente separada"),
    dict(dev="R1-EDGE", modelo="Cisco 2911", pos=(300, 290), pos_extra=(0, 0),
         desc="Router de borde: 1 enlace al ASA + 2 acometidas de ISP"),
    dict(dev="ASA5505", modelo="Cisco ASA 5505", pos=(440, 290), pos_extra=(0, 0),
         desc="Firewall perimetral: inside/outside, NAT e inspeccion"),
]

# =============================================================== utilidades
def prefijo(red: str) -> str:
    """10.10.10.0 -> 10.10.10 (para armar rangos DHCP legibles)."""
    return red.rsplit(".", 1)[0]


def vname(v: int) -> str:
    return VLAN[v][0]


def m(pref: int) -> str:
    return "255.255.255.0" if pref == 24 else "/%d" % pref


def guardar(rel: str, lineas: list[str]) -> Path:
    p = BASE / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text("\n".join(lineas).rstrip() + "\n", encoding="utf-8")
    return p


def guardar_config(nombre: str, lineas: list[str]) -> Path:
    """Escribe una configuración de red, previa validación de interfaces."""
    return guardar("configs/%s.txt" % nombre, chequea_interfaces(lineas, nombre))


def guardar_csv(rel: str, header: list[str], filas: list[list]) -> Path:
    p = BASE / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    with p.open("w", newline="", encoding="utf-8") as f:
        wr = csv.writer(f, delimiter=";")
        wr.writerow(header)
        wr.writerows(filas)
    return p


def chequea_interfaces(lineas: list[str], nombre: str) -> list[str]:
    """Falla si una configuracion define dos veces la misma interfaz."""
    vistas: dict[str, int] = {}
    for l in lineas:
        if l.startswith("interface "):
            iface = l.split(None, 1)[1].strip()
            vistas[iface] = vistas.get(iface, 0) + 1
    dup = {k: v for k, v in vistas.items() if v > 1}
    if dup:
        raise SystemExit("ERROR en %s: interfaces definidas mas de una vez: %s" % (nombre, dup))
    return lineas


def banner(titulo: str, subtitulo: str = "", ancho: int = 72) -> list[str]:
    out = ["!" + "=" * (ancho - 2), "!" + titulo.center(ancho - 2) + "!"]
    if subtitulo:
        out.append("!" + subtitulo.center(ancho - 2) + "!")
    out += ["!" + "=" * (ancho - 2)]
    return out


# ================================================ switches y puertos de acceso
def repartir(total: int) -> list[int]:
    """Reparte los puertos de un edificio en bancos de 24, lo más parejo posible."""
    n = max(1, math.ceil(total / PUERTOS_POR_SWITCH))
    base, resto = divmod(total, n)
    return [base + (1 if i < resto else 0) for i in range(n)]


def construir_switches() -> list[dict]:
    """Un switch por cada banco de hasta 24 puertos que necesita cada edificio.

    uplinks: hacia el core. uplinks_internos: hacia el siguiente banco del mismo
    edificio (solo Administración y Producción, que superan los 24 puertos).
    Cada uplink es (puerto_propio, puerto_otro, ducto, longitud, redundante, clase)
    con clase en {backbone, inrack, interno}.
    """
    sws: list[dict] = []
    n_svi = 20                       # 10.10.99.21 .. 10.10.99.30, uno por switch
    for e in EDIFICIOS:
        total = e["pcs"] + e["tels"] + e["impr"] + e["cams"] + e["aps"]
        e["_bancos"] = max(1, math.ceil(total / PUERTOS_POR_SWITCH))
        e.pop("mgmt", None)
        for b in range(1, e["_bancos"] + 1):
            nombre = e["switch"] if e["_bancos"] == 1 else "%s-%s" % (e["switch"], "AB"[b - 1])
            n_svi += 1
            sw = dict(edificio=e, nombre=nombre, banco=b, bancos=e["_bancos"], uplinks=[],
                      uplinks_internos=[], mgmt="10.10.99.%d" % n_svi)
            if b == 1:
                sw["uplinks"] = [u + ("inrack" if u[2] is None else "backbone",)
                                 for u in e["uplinks"]]
            if b < e["_bancos"]:
                # este banco origina el troncal hacia el banco siguiente, en Gi0/2
                sw["uplinks_internos"] = [
                    ("Gi0/2", "%s Gi0/1" % (e["switch"] + "-" + "AB"[b]), "in-rack", None,
                     False, "interno")]
            elif b > 1:
                # este banco recibe el troncal del banco anterior, en Gi0/1
                sw["uplinks_internos"] = [
                    ("Gi0/1", "%s Gi0/2" % (e["switch"] + "-A"), "in-rack", None, False, "interno")]
            sw["puertos"] = []
            sws.append(sw)
    return sws


SWITCHES = construir_switches()


def modelo_puertos() -> list[dict]:
    """Asigna un puerto de acceso por dispositivo, en bloques por tipo.

    Orden: 1) PCs, 2) teléfonos IP, 3) impresoras, 4) cámaras IP, 5) AP Wi-Fi.
    135 dispositivos = 135 puertos activos (137 tomas físicas: 2 de voz de reserva).
    """
    filas: list[dict] = []
    cam_n, ap_n = 10, 10
    for e in EDIFICIOS:
        cola: list[dict] = []
        for i in range(1, e["pcs"] + 1):
            cola.append(dict(tipo="PC", n=i, vlan=e["vlan_datos"], nombre="PC-%s-%02d" % (e["clave"], i),
                             desc="Puesto %d - datos" % i, alim="power inline never", modo="DHCP",
                             ip="DHCP %s.100-199" % prefijo(VLAN[e["vlan_datos"]][1]), nota="",
                             posicion=min(i, e["pcs"] or i)))
        for i in range(1, e["tels"] + 1):
            cola.append(dict(tipo="TEL", n=i, vlan=40, nombre="TEL-%s-%02d" % (e["clave"], i),
                             desc="Telefono IP puesto %d - voz" % i, alim="power inline auto",
                             modo="DHCP", ip="DHCP 10.10.40.100-199",
                             nota="" if i <= e["pcs"] else "toma de voz instalada sin equipo (reserva)",
                             posicion=min(i, e["pcs"] or i)))
        for i in range(1, e["impr"] + 1):
            cola.append(dict(tipo="IMPR", n=i, vlan=e["vlan_datos"],
                             nombre="IMPR-%s-%02d" % (e["clave"], i),
                             desc="Impresora / fotocopiadora %d" % i, alim="power inline never",
                             modo="estatica", ip=e["impr_ips"][i - 1], nota="", posicion=0))
        for i in range(1, e["cams"] + 1):
            cola.append(dict(tipo="CAM", n=i, vlan=30, nombre="CAM-%s-%02d" % (e["clave"], i),
                             desc="Camara IP %d - CCTV" % i, alim="power inline auto",
                             modo="estatica", ip="10.10.30.%d" % cam_n, nota="", posicion=0))
            cam_n += 1
        for i in range(1, e["aps"] + 1):
            cola.append(dict(tipo="AP", n=i, vlan=50, nombre="AP-%s-%02d" % (e["clave"], i),
                             desc="Punto de acceso Wi-Fi %d" % i, alim="power inline auto",
                             modo="estatica", ip="10.10.50.%d" % ap_n, nota="", posicion=0))
            ap_n += 1
        e["_puertos_tot"] = len(cola)
        tamanos = repartir(len(cola))
        e["_reparto"] = tamanos

        for sw in [s for s in SWITCHES if s["edificio"] is e]:
            ini = sum(tamanos[:sw["banco"] - 1])
            banco = cola[ini:ini + tamanos[sw["banco"] - 1]]
            for k, item in enumerate(banco, start=1):
                f = dict(item, edificio=e["nombre"], switch=sw["nombre"], puerto="Fa0/%d" % k)
                filas.append(f)
                sw["puertos"].append(f)
    return filas


PUERTOS = modelo_puertos()
TOTAL_PUERTOS = len(PUERTOS)
SW = {s["nombre"]: s for s in SWITCHES}


def uplinks_de(sw: dict) -> list:
    """Todos los uplinks de un switch de acceso (al core e internos)."""
    return list(sw["uplinks"]) + list(sw["uplinks_internos"])


# ============================================================ 01_CABLEADO.csv
def modelo_cables() -> list[list[str]]:
    cab: list[list[str]] = []

    def add(etq, o, op, d, dp, medio_real, dist, obs):
        cab.append([etq, o, op, d, dp, "cobre", medio_real, dist, obs])

    for sw in SWITCHES:
        for (pi, pc, ducto, dist, red, clase) in uplinks_de(sw):
            if clase == "interno" and sw["banco"] > 1:
                continue          # el mismo cable ya lo lista el banco que lo origina
            if clase == "interno":
                etq, dr, mr = "NF-00B", "in-rack", "cobre UTP Cat6A"
                obs = ("Troncal interno entre los dos bancos de %s (%d + %d puertos)"
                       % (sw["edificio"]["nombre"],
                          len(SW[sw["nombre"]]["puertos"]),
                          len([s for s in SWITCHES if s["edificio"] is sw["edificio"]
                               and s["banco"] == 2][0]["puertos"])))
            elif clase == "inrack":
                etq, dr, mr = "NF-00", "in-rack", "cobre UTP Cat6A"
                obs = ("El MDF esta dentro del edificio de Administracion: enlace interno de rack, "
                       "no forma parte del metraje de fibra de campo (Tabla I)")
            else:
                etq = (ducto + "-R") if red else ducto
                dr, mr = "%d m" % dist, "fibra OS2 12 hilos"
                obs = ("Ruta redundante por traza fisicamente separada (Tablas I y VI)" if red
                       else "Ducto subterraneo HDPE, zanja 0,40 x 0,80 m (Tabla VI)")
            add(etq, sw["nombre"], pi,
                "SW-CORE-MDF" if clase != "interno" else pc.split()[0],
                pc if clase != "interno" else pc.split()[-1],
                mr, dr, obs)
    add("NF-01", "SW-CORE-MDF", "Fa0/9", "ASA5505", "Gig0/1 (inside)", "cobre UTP Cat6A",
        "1 m", "Enlace de area de datos dentro del rack 42U del MDF")
    add("NF-02", "ASA5505", "Gig0/0 (outside)", "R1-EDGE", "Gi0/0", "cobre UTP Cat6A",
        "2 m", "Enlace dentro del rack 42U del MDF")
    add("ISP-1", "R1-EDGE", "Gi0/1", "ISP-A", "Fa0/0", "fibra de carrier / radioenlace", "-",
        "Acometida ISP 1, ruta fisicamente separada (Tabla I)")
    add("ISP-2", "R1-EDGE", "Gi0/2", "ISP-B", "Fa0/0", "fibra de carrier / radioenlace", "-",
        "Acometida ISP 2, ruta fisicamente separada (Tabla I)")
    add("ISP-1T", "ISP-A", "Fa0/1", "PC-ISP-A", "Fa0", "cobre UTP Cat6A", "1 m",
        "Host que representa un servicio de Internet")
    add("ISP-2T", "ISP-B", "Fa0/1", "PC-ISP-B", "Fa0", "cobre UTP Cat6A", "1 m",
        "Host que representa un servicio de Internet")
    for eq in MDF_EQUIPOS:
        add("NF-" + eq["dev"], "SW-CORE-MDF", eq["pto"], eq["dev"], "Fa0", "cobre UTP Cat6A",
            "1 m", eq["desc"])
    for f in PUERTOS:
        add("HO-%s-%d" % (f["switch"].replace("SW-", ""), int(f["puerto"].split("/")[1])),
            f["switch"], f["puerto"], f["nombre"], "Fa0", "cobre UTP Cat6A", "~45 m", f["desc"])
    return cab


def gen_cableado() -> Path:
    return guardar_csv(
        "01_CABLEADO.csv",
        ["etiqueta", "origen", "puerto_origen", "destino", "puerto_destino",
         "medio_en_packet_tracer", "medio_real_instalado", "distancia", "observacion"],
        modelo_cables())


# ===================================================== 03_MAPA_PUERTOS.csv
def gen_mapa_puertos() -> Path:
    filas = [[f["edificio"], f["switch"], f["puerto"],
              "VLAN %d (%s)" % (f["vlan"], vname(f["vlan"])), f["tipo"], f["nombre"],
              f["desc"], f["posicion"] or "-", f["alim"], f["modo"], f["ip"], f["nota"] or "-"]
             for f in PUERTOS]
    return guardar_csv(
        "03_MAPA_PUERTOS.csv",
        ["edificio", "switch", "puerto", "vlan", "tipo", "nombre_dispositivo_pt",
         "descripcion", "puesto", "alimentacion", "modo_ip", "ip", "nota"], filas)


# =========================================================== configs de red
def trunk_block(iface: str, desc: str, vls: list[int]) -> list[str]:
    return [
        "interface " + iface,
        " description " + desc,
        " switchport mode trunk",
        " switchport trunk native vlan %d" % NATIVE,
        " switchport trunk allowed vlan %s" % ",".join(map(str, vls)),
        " no shutdown",
        "!",
    ]


def core_config() -> list[str]:
    L = banner("SW-CORE-MDF - Switch Core L3 del MDF (Centro de Computo)",
               "24p + uplinks · ip routing · servidor DHCP · raiz RSTP de la red")
    L += [
        "enable secret " + SECRET,
        "service password-encryption",
        "hostname SW-CORE-MDF",
        "no ip domain-lookup",
        "username %s privilege 15 secret %s" % (USER, USER_SECRET),
        "banner motd ^",
        "  SW-CORE-MDF  -  Centro de Computo Principal  -  Papel Misionero",
        "  Switch Core L3. Gestion: 10.10.99.1   Habilitacion: %s / %s" % (USER, PASSWORD),
        "^",
        "!",
        "! ---------------------------------------------------------------",
        "! VLANs (Tabla II del informe)",
        "! ---------------------------------------------------------------",
    ]
    for v in [10, 11, 20, 30, 40, 50, 99, NATIVE]:
        L += ["vlan %d" % v, " name %s" % vname(v).upper(), "!"]
    L += [
        "! ---------------------------------------------------------------",
        "! Routing entre VLANs: el core es el gateway de las 7 VLANs",
        "! ---------------------------------------------------------------",
        "ip routing",
        "!",
        "! ---------------------------------------------------------------",
        "! Backbone: uplinks a los IDF (Tablas I, V y VI)",
        "!",
        "! ADVERTENCIA PACKET TRACER: si tu modelo de core no expone 8 puertos",
        "! de uplink, renombra en bloque las interfaces Fa0/1 .. Fa0/8 con el",
        "! prefijo real que muestre el equipo antes de pegar este archivo.",
        "! ---------------------------------------------------------------",
    ]
    for sw in SWITCHES:
        e = sw["edificio"]
        for (pi, pc, ducto, dist, red, clase) in sw["uplinks"]:
            if clase == "inrack":
                desc = "UPLINK IN-RACK -> %s (mismo rack 42U del MDF)" % sw["nombre"]
            elif red:
                desc = "BACKBONE %s -> %s (%d m) - RUTA REDUNDANTE" % (ducto, e["switch"], dist)
            else:
                desc = ("BACKBONE %s -> %s (%d m) - fibra OS2 12 hilos en ducto HDPE"
                        % (ducto, e["switch"], dist))
            L += trunk_block(pc, desc, e["trunks"])
            if red:
                L += ["! Segundo enlace del par redundante: RSTP lo mantiene en",
                      "! alternate (bloqueado) y conmuta solo si se corta el principal.",
                      " spanning-tree cost 20000", "!"]
    L += [
        "! ---------------------------------------------------------------",
        "! Enlace al firewall perimetral y a los servidores / central IP",
        "! ---------------------------------------------------------------",
        "interface Fa0/9",
        " description NF-01 -> ASA5505 inside (dentro del rack 42U del MDF)",
        " switchport mode access",
        " switchport access vlan 99",
        " no shutdown",
        "!",
    ]
    for eq in MDF_EQUIPOS:
        L += [
            "interface " + eq["pto"],
            " description " + eq["desc"],
            " switchport mode access",
            " switchport access vlan 99",
            " no shutdown",
            "!",
        ]
    L += [
        "! ---------------------------------------------------------------",
        "! Interfaz virtuales (SVI) - una por VLAN (Tabla II)",
        "! ---------------------------------------------------------------",
    ]
    for v in [10, 11, 20, 30, 40, 50, 99]:
        L += [
            "interface Vlan%d" % v,
            " description SVI VLAN %d - %s" % (v, vname(v)),
            " ip address %s %s" % (VLAN[v][3], m(VLAN[v][2])),
            " no shutdown",
            "!",
        ]
    L += [
        "! ---------------------------------------------------------------",
        "! DHCP en VLAN 10, 11, 20 y 40. Las camaras (V30), los AP (V50) y",
        "! las impresoras llevan IP estatica: en Packet Tracer no todos los",
        "! clientes DHCP de camara y AP son confiables.",
        "! ---------------------------------------------------------------",
    ]
    for v in [10, 11, 20, 40]:
        L += [
            "ip dhcp excluded-address %s.1 %s.59" % (VLAN[v][1], VLAN[v][1]),
            "ip dhcp pool V%d" % v,
            " network %s %s" % (VLAN[v][1], m(VLAN[v][2])),
            " default-router %s" % VLAN[v][3],
            " dns-server %s %s" % (DNS1, DNS2),
            " domain-name %s" % DOMAIN,
            " range %s.100 %s.199" % (VLAN[v][1], VLAN[v][1]),
        ]
        if v == 40:
            L += [
                " option 129 ip %s" % CALL_AGENT,
                "! option 129 = auto-registro de los telefonos IP contra el Call",
                "! Agent; en el hardware real seria la central UCM6304 (Seccion IV)",
            ]
        L += [" exit", "!"]
    L += [
        "! ---------------------------------------------------------------",
        "! Spanning Tree: el core es la raiz de la red",
        "! ---------------------------------------------------------------",
        "spanning-tree mode rapid-pvst",
        "spanning-tree vlan 10-99 priority 4096",
        "!",
        "! ---------------------------------------------------------------",
        "! Ruta por defecto hacia el firewall perimetral",
        "! ---------------------------------------------------------------",
        "ip route 0.0.0.0 0.0.0.0 172.16.0.1",
        "!",
        "! ---------------------------------------------------------------",
        "! Administracion remota por SSH desde VLAN 99",
        "! ---------------------------------------------------------------",
        "ip ssh version 2",
        "line con 0",
        " password " + PASSWORD,
        " logging synchronous",
        "line vty 0 4",
        " password " + PASSWORD,
        " transport input ssh",
        " login local",
        "!",
        "end",
        "! copy running-config startup-config",
    ]
    return L


def acceso_config(sw: dict) -> list[str]:
    e = sw["edificio"]
    cab = ("%d puertos activos · trunk VLAN %s%s"
           % (len(sw["puertos"]), ",".join(map(str, e["trunks"])),
              " · banco %d de %d" % (sw["banco"], sw["bancos"]) if sw["bancos"] > 1 else ""))
    L = banner("%s - %s" % (sw["nombre"], e["nombre_largo"]), cab)
    L += [
        "enable secret " + SECRET,
        "service password-encryption",
        "hostname %s" % sw["nombre"],
        "no ip domain-lookup",
        "username %s privilege 15 secret %s" % (USER, USER_SECRET),
        "banner motd ^",
        "  %s  -  %s" % (sw["nombre"], e["nombre_largo"]),
        "  Gestion: %s   Habilitacion: %s / %s" % (sw["mgmt"], USER, PASSWORD),
        "^",
        "!",
        "spanning-tree mode rapid-pvst",
        "!",
        "! ---------------------------------------------------------------",
        "! VLANs presentes en este edificio (Tabla II del informe)",
        "! ---------------------------------------------------------------",
    ]
    for v in sorted(set(e["trunks"] + [NATIVE])):
        L += ["vlan %d" % v, " name %s" % vname(v).upper(), "!"]
    L += [
        "! ---------------------------------------------------------------",
        "! Uplink(s) de backbone hacia el Core (trunk 802.1Q)",
        "!",
        "! ADVERTENCIA PACKET TRACER: si tu modelo no expone Gi0/1 / Gi0/2,",
        "! renombra en bloque 'interface GigabitEthernet0/' por el prefijo real",
        "! que muestre el equipo (por ejemplo 'interface FastEthernet0/23').",
        "! ---------------------------------------------------------------",
    ]
    for (pi, pc, ducto, dist, red, clase) in uplinks_de(sw):
        if clase == "interno":
            desc = "TRONCAL INTERNO -> %s" % pc
        elif clase == "inrack":
            desc = "UPLINK IN-RACK -> SW-CORE-MDF (MDF en el mismo rack)"
        elif red:
            desc = "BACKBONE %s -> SW-CORE-MDF (%d m) - RUTA REDUNDANTE" % (ducto, dist)
        else:
            desc = "BACKBONE %s -> SW-CORE-MDF (%d m) - fibra OS2 12 hilos" % (ducto, dist)
        L += trunk_block(pi, desc, e["trunks"])
        if red:
            L += [
                "! Enlace redundante del par: RSTP lo mantiene bloqueado y",
                "! activa solo si se corta el principal (prueba de corte).",
                " spanning-tree cost 20000",
                "!",
            ]
    L += [
        "! ---------------------------------------------------------------",
        "! SVI de gestion en VLAN 99",
        "! ---------------------------------------------------------------",
        "interface Vlan99",
        " description SVI Gestion - %s" % sw["mgmt"],
        " ip address %s 255.255.255.0" % sw["mgmt"],
        " no shutdown",
        "!",
        "! ---------------------------------------------------------------",
        "! Puertos de acceso: %d puertos = %d equipos" % (len(sw["puertos"]), len(sw["puertos"])),
        "! Orden: PCs, telefonos IP, impresoras, camaras IP y AP Wi-Fi.",
        "! ---------------------------------------------------------------",
    ]
    for f in sw["puertos"]:
        L += [
            "interface " + f["puerto"],
            " description " + f["desc"] + " - " + f["nombre"],
            " switchport mode access",
            " switchport access vlan %d" % f["vlan"],
        ]
        if f["tipo"] in ("PC", "TEL"):
            L += [" switchport voice vlan 40"]
        L += [
            " spanning-tree portfast",
            " spanning-tree bpduguard enable",
            " " + f["alim"],
            " no shutdown",
            "!",
        ]
    L += [
        "! ---------------------------------------------------------------",
        "! Administracion remota por SSH desde VLAN 99",
        "! ---------------------------------------------------------------",
        "ip ssh version 2",
        "line con 0",
        " password " + PASSWORD,
        "line vty 0 4",
        " password " + PASSWORD,
        " transport input ssh",
        " login local",
        "!",
        "end",
        "! copy running-config startup-config",
    ]
    return L


def r1_config() -> list[str]:
    L = banner("R1-EDGE - Router de borde del Centro de Computo",
               "2911 · 2 acometidas de ISP por rutas separadas · NAT overload")
    L += [
        "enable secret " + SECRET,
        "service password-encryption",
        "hostname R1-EDGE",
        "no ip domain-lookup",
        "username %s privilege 15 secret %s" % (USER, USER_SECRET),
        "banner motd ^",
        "  R1-EDGE  -  Router de borde  -  Papel Misionero",
        "^",
        "!",
        "! ---------------------------------------------------------------",
        "! Interfaz hacia el firewall perimetral (dentro del rack del MDF)",
        "! ---------------------------------------------------------------",
        "interface Gi0/0",
        " description NF-02 -> ASA5505 outside - 172.16.1.0/30",
        " ip address 172.16.1.2 255.255.255.252",
        " no shutdown",
        "!",
        "! ---------------------------------------------------------------",
        "! Acometida ISP 1 (principal) e ISP 2 (respaldo, ruta separada)",
        "! ---------------------------------------------------------------",
        "interface Gi0/1",
        " description ISP-1 -> Carrier A - 203.0.113.0/29",
        " ip address 203.0.113.2 255.255.255.248",
        " no shutdown",
        "!",
        "interface Gi0/2",
        " description ISP-2 -> Carrier B - 198.51.100.0/29",
        " ip address 198.51.100.2 255.255.255.248",
        " no shutdown",
        "!",
        "! ---------------------------------------------------------------",
        "! Tabla de rutas: la red interna se alcanza por el firewall",
        "! ---------------------------------------------------------------",
        "ip route 10.10.0.0 255.255.0.0 172.16.1.1",
        "ip route 0.0.0.0 0.0.0.0 203.0.113.1",
        "ip route 0.0.0.0 0.0.0.0 198.51.100.1 20",
        "!",
        "! ---------------------------------------------------------------",
        "! NAT de salida de toda la planta hacia los dos carriers",
        "! ---------------------------------------------------------------",
        "ip nat inside source list RED-LOCAL interface Gi0/1 overload",
        "ip nat inside source list RED-LOCAL interface Gi0/2 overload",
        "ip access-list extended RED-LOCAL",
        " permit ip 10.10.0.0 0.0.255.0 any",
        " deny   ip any any",
        "!",
        "ip ssh version 2",
        "line con 0",
        " password " + PASSWORD,
        "line vty 0 4",
        " password " + PASSWORD,
        " transport input ssh",
        " login local",
        "!",
        "end",
        "! copy running-config startup-config",
    ]
    return L


def asa_config() -> list[str]:
    L = banner("ASA5505 - Firewall perimetral del Centro de Computo",
               "inside 172.16.0.1/30 · outside 172.16.1.1/30 · NAT + servicios publicados")
    L += [
        "enable", "configure terminal", "",
        "! ---------------------------------------------------------------",
        "! Administracion del firewall",
        "! ---------------------------------------------------------------",
        "enable password %s" % PASSWORD,
        "passwd %s" % PASSWORD,
        "enable secret " + SECRET,
        "hostname ASA-MDF",
        "no names",
        "service password-encryption",
        "name 10.10.0.0 255.255.0.0 RED-INTERNA",
        "!",
        "! ---------------------------------------------------------------",
        "! Interfaces: outside hacia R1-EDGE, inside hacia SW-CORE-MDF.",
        "! Si tu Packet Tracer rotula los puertos como 'Port 1' / 'Port 2',",
        "! reemplaza Gig0/0 y Gig0/1 por esos nombres.",
        "! ---------------------------------------------------------------",
        "interface Gig0/0",
        " nameif outside",
        " security-level 0",
        " ip address 172.16.1.1 255.255.255.252",
        " no shutdown",
        "exit", "!",
        "interface Gig0/1",
        " nameif inside",
        " security-level 100",
        " ip address 172.16.0.1 255.255.255.252",
        " no shutdown",
        "exit", "!",
        "interface Management0/0",
        " management-only",
        " no shutdown",
        "exit", "!",
        "! ---------------------------------------------------------------",
        "! La red interna vive detras del core, que hace el ruteo entre",
        "! VLANs (Tabla II del informe)",
        "! ---------------------------------------------------------------",
        "route inside 10.10.0.0 255.255.0.0 172.16.0.2",
        "!",
        "! ---------------------------------------------------------------",
        "! NAT: salida PAT de toda la red interna hacia el carrier 1",
        "! ---------------------------------------------------------------",
        "access-list NAT-OUT extended permit ip RED-INTERNA any",
        "nat (inside,outside) source dynamic NAT-OUT interface outside",
        "!",
        "! ---------------------------------------------------------------",
        "! Servicio publicado hacia afuera: solo el servidor de archivos",
        "! (Tabla X: medio y servicios de la planta)",
        "! ---------------------------------------------------------------",
        "access-list PUB-WEB extended permit tcp any host 10.10.99.11 eq www",
        "access-list PUB-WEB extended permit tcp any host 10.10.99.11 eq ftp",
        "static (inside,outside) tcp 10.10.99.11 80 203.0.113.3 80",
        "static (inside,outside) tcp 10.10.99.11 21 203.0.113.3 21",
        "!",
        "! ---------------------------------------------------------------",
        "! Servicio de inspeccion. Packet Tracer corre ASA 8.x; en un",
        "! firewall 9.x real esto se reemplaza por un policy-map de inspect.",
        "! ---------------------------------------------------------------",
        "fixup protocol dns maximum 512",
        "!",
        "! ---------------------------------------------------------------",
        "! Administracion desde VLAN 99 (inside): solo SSH con clave",
        "! ---------------------------------------------------------------",
        "ssh 10.10.99.0 255.255.255.0 management",
        "ssh timeout 30",
        "no http 0.0.0.0 0.0.0.0",
        "no http enable",
        "crypto key generate rsa modulus 2048",
        "logging host inside 10.10.99.11",
        "!",
        "write memory", "end", "copy running-config startup-config",
    ]
    return L


def isp_config(nombre: str, wan: str, wan_ip: str, lan: str, peer: str) -> list[str]:
    L = banner("%s - carrier modelado para poder testear el NAT del borde" % nombre,
               "no pertenece a la red de la planta: representa el servicio externo")
    L += [
        "enable secret " + SECRET,
        "service password-encryption",
        "hostname %s" % nombre,
        "no ip domain-lookup",
        "ip dhcp pool %s-LAN" % nombre,
        " network %s 255.255.255.0" % lan,
        " default-router %s.1" % lan,
        " dns-server 8.8.8.8",
        " exit",
        "!",
        "interface Fa0/0",
        " description WAN -> R1-EDGE (%s/29)" % wan,
        " ip address %s 255.255.255.248" % wan_ip,
        " no shutdown",
        "!",
        "interface Fa0/1",
        " description LAN de clientes del carrier",
        " ip address %s.1 255.255.255.0" % lan,
        " no shutdown",
        "!",
        "ip route 0.0.0.0 0.0.0.0 %s" % peer,
        "ip nat inside source list %s-ACL interface Fa0/0 overload" % nombre,
        "ip access-list extended %s-ACL" % nombre,
        " permit ip %s 0.0.0.0 any" % lan,
        " deny   ip any any",
        "!",
        "line vty 0 4",
        " password " + PASSWORD,
        " login",
        "!",
        "end",
        "! copy running-config startup-config",
    ]
    return L


# ================================================= 00_INVENTARIO_EQUIPOS.md
def gen_inventario() -> Path:
    L = ["# 00 \u2014 Inventario de equipos y gu\u00eda de armado en Packet Tracer", "",
         "Generado por `tools/generar_kit.py`. Las cantidades salen de la Tabla IV y la Tabla VII "
         "del informe. Los nombres de dispositivo son los que ten\u00e9s que poner en Packet "
         "Tracer (*Config \u2192 Global Settings \u2192 Display Name*).", "",
         "## 1. Equipos de red", "",
         "| # | Nombre en PT | Modelo en PT | Cant. | Ubicaci\u00f3n sugerida (x,y) | Archivo de config |",
         "|---|---|---|---|---|---|"]
    n = 0
    for eq in RED_BORDE:
        n += 1
        L.append("| %d | `%s` | %s | 1 | %s | `configs/%s.txt` |"
                 % (n, eq["dev"], eq["modelo"], eq["pos"], eq["dev"]))
    n += 1
    L.append("| %d | `SW-CORE-MDF` | Cisco 3560-24PS | 1 | (560, 220) | `configs/SW-CORE-MDF.txt` |"
             % n)
    for sw in SWITCHES:
        n += 1
        e = sw["edificio"]
        x, y = e["pos"]
        # el segundo banco va al costado, para que los iconos no se pisen en Packet Tracer
        pos = (x - 230, y) if sw["banco"] > 1 else (x, y)
        L.append("| %d | `%s` | Cisco 3560-24PS PoE+ | 1 | %s | `configs/%s.txt` |"
                 % (n, sw["nombre"], pos, sw["nombre"]))
    for eq in MDF_EQUIPOS:
        n += 1
        L.append("| %d | `%s` | %s | 1 | %s | \u2014 (se configuran por GUI) |"
                 % (n, eq["dev"], eq["modelo"], eq["pos"]))
    L += ["",
          "**Total de equipos de red: %d** \u2014 1 router de borde, 1 firewall, 1 switch core, "
          "%d switches de acceso, 2 carriers modelados, 2 servidores y 1 central IP emulada. "
          "A esto se le suman los 137 equipos finales de la secci\u00f3n 2."
          % (n, len(SWITCHES)), ""]

    L += ["## 2. Equipos finales", "",
          "| Tipo | Dispositivo en PT | Cant. | Nombre en PT | VLAN | Direccionamiento |",
          "|---|---|---|---|---|---|"]
    for t, dev, cant, nombre, vlan, modo in [
        ("PC", "PC-PT (*End Devices*)", 41, "`PC-ADM-01`, `PC-ACPIO-01`, \u2026", "V10 / V11 / V20",
         "por DHCP"),
        ("Tel\u00e9fono IP", "IP Phone 7960 (*End Devices*)", 39, "`TEL-ADM-01`, `TEL-PROD-01`, \u2026",
         "V40", "por DHCP + Call Agent"),
        ("C\u00e1mara IP", "PT-Camera (*End Devices*)", 33, "`CAM-ADM-01`, `CAM-PROD-01`, \u2026",
         "V30", "IP est\u00e1tica 10.10.30.11\u201343"),
        ("AP Wi-Fi", "AccessPoint-PT (*Wireless Devices*)", 14,
         "`AP-ADM-01`, `AP-PROD-01`, \u2026", "V50", "IP est\u00e1tica 10.10.50.11\u201324"),
        ("Impresora", "Printer-PT (*End Devices*)", 8, "`IMPR-ADM-01`, `IMPR-PROD-01`, \u2026",
         "V10 / V11 / V20", "IP est\u00e1tica"),
        ("Host de Internet", "PC-PT", 2, "`PC-ISP-A`, `PC-ISP-B`", "\u2014",
         "192.168.101.10 / 192.168.102.10"),
    ]:
        L.append("| %s | %s | %d | %s | %s | %s |" % (t, dev, cant, nombre, vlan, modo))
    L += ["", "**Total de equipos finales: 137** (135 activos + 2 de prueba de Internet).", ""]

    L += ["## 3. Orden de armado sugerido", "",
          "1. Arranc\u00e1 por el **MDF**: `R1-EDGE`, `ASA5505`, `SW-CORE-MDF`, `SW-ADM-A`, "
          "`SW-ADM-B`, los dos servidores y el Call Agent. Cable\u00e1 entre ellos con las filas "
          "`NF-*` de `01_CABLEADO.csv`.",
          "2. Sum\u00e1 los dos carriers (`ISP-A` e `ISP-B`) y sus PCs de prueba (filas `ISP-*`).",
          "3. Agreg\u00e1 los **7 IDF** con su enlace de fibra al core (filas `D-01` a `D-08`) y "
          "los troncales internos `NF-00B` (SW-ADM-A\u2194SW-ADM-B y SW-PROD-A\u2194SW-PROD-B).",
          "4. Reci\u00e9n entonces cable\u00e1 los 135 equipos finales, switch por switch y en el "
          "orden de `03_MAPA_PUERTOS.csv` (todas las PC de un switch, despu\u00e9s los "
          "tel\u00e9fonos, luego impresoras, c\u00e1maras y AP).",
          "5. Peg\u00e1 las configuraciones: primero `SW-CORE-MDF.txt`, despu\u00e9s los 10 "
          "switches de acceso, luego `R1-EDGE.txt` y `ASA5505.txt`, y por \u00faltimo los carriers.",
          "6. Configur\u00e1 por GUI los servidores, el Call Agent, los AP, las c\u00e1maras y los "
          "tel\u00e9fonos siguiendo `configs/ENDPOINTS.md` y `configs/CALL_AGENT.md`.",
          "7. Ejecut\u00e1 `04_PLAN_PRUEBAS.md` de punta a punta.", ""]

    L += ["## 4. Nota sobre Administraci\u00f3n y Producci\u00f3n (48 y 26 puertos)", "",
          "La Tabla VII del informe asigna un switch de **48 puertos** a Administraci\u00f3n "
          "(18 PC + 20 tel\u00e9fonos + 3 impresoras + 4 c\u00e1maras + 3 AP = 48 exactos) y "
          "otro de 48 a Producci\u00f3n (26 puertos usados). El modelo `Cisco 3560-24PS` de "
          "Packet Tracer tiene 24 puertos, as\u00ed que el kit implementa cada uno con **dos "
          "bancos de 24p** unidos por un troncal dentro del mismo rack:", "",
          "| Switch | Puertos | Contenido |",
          "|---|---|---|"]
    for e in EDIFICIOS:
        for sw in [x for x in SWITCHES if x["edificio"] is e]:
            if sw["bancos"] < 2:
                continue
            det = ", ".join("%d %s" % (sum(1 for f in sw["puertos"] if f["tipo"] == t), t)
                            for t in ("PC", "TEL", "IMPR", "CAM", "AP")
                            if any(f["tipo"] == t for f in sw["puertos"]))
            L.append("| `%s` | %d | %s |" % (sw["nombre"], len(sw["puertos"]), det))
    L += ["",
          "Si tu Packet Tracer tiene un modelo de 48p con PoE+ (por ejemplo `Cisco 3560-48PS`), "
          "pod\u00e9s reemplazar los dos bancos por un solo switch: los puertos `Fa0/1..Fa0/24` de "
          "un banco m\u00e1s los del otro pasan a ser `Fa0/1..Fa0/48`, y el troncal interno "
          "desaparece. El resto de la configuraci\u00f3n no cambia.", ""]
    return guardar("00_INVENTARIO.md", L)


# ================================================== 06_TABLA_PUERTOS (.md)
def _resumen_filas() -> tuple[list[list[str]], list[int]]:
    filas, tot = [], [0] * 6
    for e in EDIFICIOS:
        v = [e["pcs"], e["tels"], e["impr"], e["cams"], e["aps"]]
        n = e["_puertos_tot"]
        sws = ", ".join(s["nombre"] for s in SWITCHES if s["edificio"] is e)
        filas.append([acc(e["nombre"]), sws, str(n), e["rack"]] + list(map(str, v)))
        tot[0] += n
        for i in range(5):
            tot[i + 1] += v[i]
    return filas, tot


def tabla_resumen() -> list[str]:
    filas, tot = _resumen_filas()
    L = ["### Resumen por edificio (replica la Tabla VII del informe)", "",
         "| Edificio | Switch(es) | Puertos | Rack | PC | Tel | Impr. | Cam | AP |",
         "|---|---|---|---|---|---|---|---|---|"]
    for f in filas:
        L.append("| %s | %s | **%s** | %s | %s |" % (f[0], f[1], f[2], f[3], " | ".join(f[4:])))
    L.append("| **TOTAL** | 10 switches | **%d** | 1×42U + 1×18U + 6×12U | **%d** | **%d** | "
             "**%d** | **%d** | **%d** |" % tuple(tot))
    L += ["", "Chequeo: la suma de puertos por edificio (%d) coincide con el total de equipos de la "
              "Tabla IV (%d PCs + %d telefonos + %d impresoras + %d camaras + %d AP = %d)."
          % (tot[0], tot[1], tot[2], tot[3], tot[4], tot[5], tot[0]), ""]
    return L


def tabla_vlans() -> list[str]:
    L = ["### VLAN de la red (Tabla II del informe)", "",
         "| VLAN | Nombre | Subnet | Gateway (core) | DHCP | Observacion |",
         "|---|---|---|---|---|---|"]
    for v in [10, 11, 20, 30, 40, 50, 99]:
        n, red, pref, gw, dhcp = VLAN[v]
        L.append("| %d | %s | %s/%d | %s | %s | %s |"
                 % (v, acc(n), red, pref, gw, "sí (pool .100-.199)" if dhcp else "no (estáticos)",
                    OBS_VLAN[v]))
    return L + [""]


def tabla_trunks() -> list[str]:
    L = ["### Matriz de trunks (que VLAN viaja por cada uplink de backbone)", "",
         "| Switch | Puerto en el switch | Puerto en el core | Ducto | Longitud | VLANs permitidas |",
         "|---|---|---|---|---|---|"]
    for sw in SWITCHES:
        for (pi, pc, ducto, dist, red, clase) in uplinks_de(sw):
            if clase == "interno" and sw["banco"] > 1:
                continue
            largo = ("%d m" % dist) if clase == "backbone" else "in-rack"
            par = pc if clase != "backbone" else pc
            L.append("| `%s` | %s | %s | %s | %s | %s |"
                     % (sw["nombre"], pi, par, ducto or "in-rack", largo,
                        ", ".join(map(str, sw["edificio"]["trunks"]))))
    return L + ["", "Native VLAN %d en todos los enlaces, excluida de la lista de VLANs permitidas "
                    "de cada trunk." % NATIVE, ""]


def gen_tabla_puertos_md() -> Path:
    L = ["# Tabla de puertos y VLAN - AE1 Papel Misionero", "",
         "Generado por `tools/generar_kit.py` desde las Tablas II, IV y VII del informe. "
         "Cada equipo ocupa un puerto propio: %d equipos = %d puertos activos "
         "(137 tomas fisicas, 2 de voz instaladas y sin equipo)." % (TOTAL_PUERTOS, TOTAL_PUERTOS), ""]
    L += tabla_resumen() + tabla_vlans() + tabla_trunks()
    L += ["### Detalle de los %d puertos" % TOTAL_PUERTOS, ""]
    for sw in SWITCHES:
        L += ["#### %s - `%s` (%d puertos) - %s"
              % (acc(sw["edificio"]["nombre"]), sw["nombre"], len(sw["puertos"]),
                 sw["edificio"]["nombre_largo"] if sw["bancos"] > 1
                 else "trunk VLAN %s" % ", ".join(map(str, sw["edificio"]["trunks"]))), "",
              "| Puerto | VLAN | Tipo | Dispositivo PT | Puesto | Descripcion | Alim. | Modo IP |",
              "|---|---|---|---|---|---|---|---|"]
        for f in sw["puertos"]:
            L.append("| `%s` | %d (%s) | %s | `%s` | %s | %s | %s | %s |"
                     % (f["puerto"], f["vlan"], acc(vname(f["vlan"])), f["tipo"], f["nombre"],
                        f["posicion"] or "-", acc(f["desc"]),
                        f["alim"].replace("power inline ", ""), f["modo"]))
        L.append("")
    return guardar("06_TABLA_PUERTOS.md", L)


# ==================================================== 06_TABLA_PUERTOS.html
def gen_tabla_puertos_html() -> Path:
    def tabla(headers, filas, clase="", num=(), pesos=None):
        """num: columnas alineadas a la derecha y sin partirse.
        pesos: ancho relativo de cada columna, para que LibreOffice reparta bien."""
        def celda(v, i, tag="td"):
            cls = ' class="num"' if i in num else ""
            w = ""
            if pesos and tag == "th":
                w = ' style="width:%.1f%%"' % (100.0 * pesos[i] / sum(pesos))
            return "<%s%s%s>%s</%s>" % (tag, cls, w, v, tag)
        th = "".join(celda(x, i, "th") for i, x in enumerate(headers))
        tr = "".join("<tr>%s</tr>" % "".join(celda(c, i) for i, c in enumerate(f))
                     for f in filas)
        return ('<table class="%s"><thead><tr>%s</tr></thead><tbody>%s</tbody></table>'
                % (clase, th, tr))

    filas, tot = _resumen_filas()
    fh = [[f[0], f[1], "<b>%s</b>" % f[2], f[3]] + ["<b>%s</b>" % x for x in f[4:]] for f in filas]
    fh.append(["<b>TOTAL</b>", "<b>10 switches</b>", "<b>%d</b>" % tot[0],
               "1×42U + 1×18U + 6×12U"] + ["<b>%d</b>" % x for x in tot[1:]])

    L = [
        "<!DOCTYPE html><html lang='es'><head><meta charset='utf-8'>",
        "<title>Tabla de puertos y VLAN - AE1 Papel Misionero</title><style>",
        "@page { size: A4 landscape; margin: 13mm; }",
        "body { font-family: 'DejaVu Sans', Arial, sans-serif; font-size: 8.5pt; color: #16232e; }",
        "h1 { font-size: 17pt; margin: 0 0 2mm 0; }",
        "h2 { font-size: 12pt; margin: 7mm 0 2mm 0; border-bottom: 1.4pt solid #0b6ea8;",
        "     padding-bottom: 1mm; }",
        "h3 { font-size: 10pt; margin: 5mm 0 1.5mm 0; color: #0b4c72; }",
        "p.sub { margin: 0 0 4mm 0; color: #4a5b68; }",
        "p.nota { font-size: 7.6pt; color: #4a5b68; margin: 1mm 0 4mm 0; }",
        "table { border-collapse: collapse; width: 100%; margin-bottom: 3mm; }",
        "thead { display: table-header-group; }",
        "tr { page-break-inside: avoid; }",
        "th { background: #0b6ea8; color: #fff; font-size: 7.6pt; padding: 1.4mm 1.2mm;",
        "     text-align: left; }",
"th.num, td.num { text-align: right; white-space: nowrap; }",
"table td:first-child { white-space: nowrap; }",
        "td { border-bottom: 0.4pt solid #cfdae2; padding: 1.1mm 1.7mm; font-size: 7.6pt;",
        "     vertical-align: top; }",
        "tr:nth-child(even) td { background: #f4f8fb; }",
        "table.puertos td:nth-child(1), table.puertos td:nth-child(2),",
        "table.puertos td:nth-child(4) { white-space: nowrap; }",
        "</style></head><body>",
        "<h1>Tabla de puertos, VLANs y trunks &mdash; AE1 &laquo;Papel Misionero&raquo;</h1>",
        "<p class='sub'>Diseño de Red de Datos y Cableado Estructurado · "
        "Tecnicura / Ingenieria en Redes y Telecomunicaciones (UCP) · generado desde las "
        "Tablas II, IV, VI y VII del informe.</p>",
        "<h2>1. Resumen por edificio (Tabla VII del informe)</h2>",
        tabla(["Edificio", "Switch(es)", "Puertos", "Rack", "PC", "Tel", "Impr.", "Cam", "AP"], fh),
        "<p class='nota'>%d puertos activos = 41 PCs + 39 telefonos IP + 8 impresoras + 33 camaras "
        "IP + 14 AP Wi-Fi. En cada puesto de trabajo el PC ocupa un puerto de datos y el telefono "
        "IP un puerto de voz: son las 137 tomas fisicas (82 de voz/datos) del calculo de la "
        "Seccion III-A, de las cuales 2 quedan instaladas y sin equipo asignado (reserva de voz "
        "en Administracion).</p>" % TOTAL_PUERTOS,
        "<h2>2. VLAN de la red (Tabla II del informe)</h2>",
    ]
    fv = []
    for v in [10, 11, 20, 30, 40, 50, 99]:
        n, red, pref, gw, dhcp = VLAN[v]
        fv.append([str(v), acc(n), "%s/%d" % (red, pref), gw,
                   "sí (.100-.199)" if dhcp else "no (estáticos)", OBS_VLAN[v]])
    L.append(tabla(["VLAN", "Nombre", "Subnet", "Gateway (core)", "DHCP", "Observacion"], fv,
                   num=(0, 2, 3), pesos=[6, 18, 13, 15, 14, 34]))

    L.append("<h2>3. Matriz de trunks por uplink de backbone (Tablas I y VI)</h2>")
    ft = []
    for sw in SWITCHES:
        for (pi, pc, ducto, dist, red, clase) in uplinks_de(sw):
            if clase == "interno" and sw["banco"] > 1:
                continue
            ft.append([sw["nombre"], pi, pc,
                       ducto or "in-rack",
                       ("%d m" % dist) if clase == "backbone" else "in-rack",
                       ", ".join(map(str, sw["edificio"]["trunks"])),
                       "redundante" if red else ("interno" if clase == "interno"
                                                 else ("in-rack" if clase == "inrack"
                                                       else "principal"))])
    L.append(tabla(["Switch", "Puerto en el switch", "Puerto en el otro extremo", "Ducto",
                    "Longitud", "VLANs permitidas", "Tipo"], ft, num=(4,),
                   pesos=[14, 15, 17, 8, 9, 25, 12]))
    L.append("<p class='nota'>Native VLAN %d en todos los enlaces, excluida de la lista de VLANs "
             "permitidas. Medio fisico real del backbone: fibra optica monomodo OS2 de 12 hilos "
             "en ducto subterraneo HDPE (no cobre, por superar el limite de 100 m de la TIA-568).</p>"
             % NATIVE)

    L.append("<h2>4. Detalle de los %d puertos de acceso</h2>" % TOTAL_PUERTOS)
    for sw in SWITCHES:
        L.append("<h3>%s &mdash; %s (%d puertos) &mdash; trunk VLAN %s</h3>"
                 % (acc(sw["edificio"]["nombre"]), sw["nombre"], len(sw["puertos"]),
                    ", ".join(map(str, sw["edificio"]["trunks"]))))
        fp = [[f["puerto"], "%d %s" % (f["vlan"], acc(vname(f["vlan"]))), f["tipo"], f["nombre"],
               f["posicion"] or "-", acc(f["desc"]), f["alim"].replace("power inline ", ""),
               f["modo"], f["ip"].replace("DHCP ", "")] for f in sw["puertos"]]
        L.append(tabla(["Puerto", "VLAN", "Tipo", "Dispositivo PT", "Puesto", "Descripcion",
                        "Alim.", "Modo IP", "Direccion"], fp, "puertos",
                       pesos=[7, 13, 6, 13, 6, 21, 10, 12, 12]))
    return guardar("06_TABLA_PUERTOS.html", L)



# ==================================================== 06_TABLA_PUERTOS.pdf
def gen_tabla_puertos_pdf() -> Path:
    """Tabla de puertos en PDF apaisado, generada con el módulo propio pdf_min."""
    d = PDF("Tabla de puertos y VLAN - AE1 Papel Misionero")
    pie = ("AE1 \u00abPapel Misionero\u00bb \u00b7 Red de Datos y Cableado Estructurado "
           " \u00b7 UCP")
    d.nueva_pagina()
    d.pie(pie, 1, 1)

    d.titulo("Tabla de puertos, VLANs y trunks \u2014 AE1 \u00abPapel Misionero\u00bb", 18)
    d.bajada("AE1 \u00abPapel Misionero\u00bb - Diseño de Red de Datos y Cableado Estructurado - "
             "Tecnicatura / Ingeniería en Redes y Telecomunicaciones (UCP). "
             "Documento generado desde las Tablas II, IV, VI y VII del informe.",
             size=8.6, gap=9)

    # --- 1. resumen por edificio
    d.seccion("1. Resumen por edificio (Tabla VII del informe)")
    filas, tot = _resumen_filas()
    filas_pdf = [list(f) for f in filas]
    filas_pdf.append(["TOTAL", "10 switches", str(tot[0]), "1x42U + 1x18U + 6x12U"]
                     + [str(x) for x in tot[1:]])
    d.tabla(["Edificio", "Switch(es)", "Puertos", "Rack", "PC", "Tel", "Impr.",
             "Cam", "AP"], filas_pdf, [17, 20, 8, 20, 7, 7, 7, 7, 7], num=(2, 4, 5, 6, 7, 8))
    d.bajada("%d puertos activos = 41 PCs + 39 telefonos IP + 8 impresoras + 33 camaras IP + "
             "14 AP Wi-Fi. En cada puesto de trabajo el PC ocupa un puerto de datos y el "
             "telefono IP un puerto de voz: son las 137 tomas fisicas (82 de voz/datos) del "
             "calculo de la Seccion III-A, de las cuales 2 quedan instaladas y sin equipo "
             "asignado (reserva de voz en Administracion)." % TOTAL_PUERTOS, 7.6)

    # --- 2. VLAN
    d.seccion("2. VLAN de la red (Tabla II del informe)")
    fv = []
    for v in [10, 11, 20, 30, 40, 50, 99]:
        n, red, pref, gw, dhcp = VLAN[v]
        fv.append([str(v), acc(n), "%s/%d" % (red, pref), gw,
                   "sí (.100-.199)" if dhcp else "no (estáticos)", OBS_VLAN[v]])
    d.tabla(["VLAN", "Nombre", "Subnet", "Gateway (core)", "DHCP", "Observacion"], fv,
            [6, 18, 13, 15, 15, 33], num=(0, 2, 3))

    # --- 3. trunks
    d.seccion("3. Matriz de trunks por uplink de backbone (Tablas I y VI)")
    ft = []
    for sw in SWITCHES:
        for (pi, pc, ducto, dist, red, clase) in uplinks_de(sw):
            if clase == "interno" and sw["banco"] > 1:
                continue
            ft.append([sw["nombre"], pi, pc, ducto or "in-rack",
                       ("%d m" % dist) if clase == "backbone" else "in-rack",
                       ", ".join(map(str, sw["edificio"]["trunks"])),
                       "redundante" if red else ("interno" if clase == "interno"
                                                 else ("in-rack" if clase == "inrack"
                                                       else "principal"))])
    d.tabla(["Switch", "Puerto en el switch", "Puerto en el otro extremo", "Ducto", "Longitud",
             "VLANs permitidas", "Tipo"], ft, [14, 15, 17, 8, 9, 25, 12], num=(4,))
    d.bajada("Native VLAN %d en todos los enlaces, excluida de la lista de VLANs permitidas. "
             "Medio fisico real del backbone: fibra optica monomodo OS2 de 12 hilos en ducto "
             "subterraneo HDPE (no cobre, por superar el limite de 100 m de la TIA-568)." % NATIVE,
             7.6)

    # --- 4. detalle de los 135 puertos
    d.seccion("4. Detalle de los %d puertos de acceso" % TOTAL_PUERTOS)
    for sw in SWITCHES:
        d.sub("%s - %s (%d puertos) - trunk VLAN %s"
              % (acc(sw["edificio"]["nombre"]), sw["nombre"], len(sw["puertos"]),
                 ", ".join(map(str, sw["edificio"]["trunks"]))))
        fp = [[f["puerto"], "%d %s" % (f["vlan"], acc(vname(f["vlan"]))), f["tipo"], f["nombre"],
               f["posicion"] or "-", acc(f["desc"]), f["alim"].replace("power inline ", ""),
               f["modo"], f["ip"].replace("DHCP ", "")] for f in sw["puertos"]]
        d.tabla(["Puerto", "VLAN", "Tipo", "Dispositivo PT", "Puesto", "Descripcion",
                 "Alim.", "Modo IP", "Direccion"], fp,
                [7, 14, 6, 13, 6, 20, 10, 12, 12])
    d.bajada("Criterio de asignacion: dentro de cada switch los puertos se asignan por bloques "
             "en el orden PC, telefono IP, impresora, camara IP y AP Wi-Fi, y la numeracion "
             "vuelve a Fa0/1 en cada banco. El detalle puerto por puerto esta en "
             "03_MAPA_PUERTOS.csv.", 7.6)

    d.guardar(str(BASE / "06_TABLA_PUERTOS.pdf"))
    return BASE / "06_TABLA_PUERTOS.pdf"


# ============================================== 05_DIAGRAMA_TOPOLOGIA.svg
PAL = dict(fondo="#ffffff", tinta="#16232e", suave="#4a5b68",
           router="#fde8d0", borde_router="#c0703a",
           fire="#fbd9d9", borde_fire="#b0403f",
           switch="#d7ecf9", borde_switch="#0b6ea8",
           mdf="#f6fbfe", servidor="#e7e2f5", borde_serv="#6a4fa3",
           fibra="#c62828", cobre="#37474f", vlan="#0b6ea8")
MONO = "DejaVu Sans Mono, Courier New, monospace"
SANS = "DejaVu Sans, Verdana, sans-serif"


def svg_topologia() -> Path:
    """Diagrama logico de la topologia (MDF/IDF) con backbone, VLANs y redundancia."""
    S: list[str] = []
    add = S.append
    W, H = 1640, 1010
    MDF = (660, 120, 480, 480)      # x, y, ancho, alto
    COL = 1300                      # columna de IDF
    FAN = (1120, 240)               # punto de salida del backbone desde el core
    add('<?xml version="1.0" encoding="UTF-8"?>')
    add('<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d">'
        % (W, H, W, H))
    add('<g font-family="%s">' % SANS)
    add('<rect width="%d" height="%d" fill="%s"/>' % (W, H, PAL["fondo"]))

    def txt(x, y, s, size=11, fill=None, weight="normal", anchor="start", fam=MONO):
        add('<text x="%s" y="%s" font-size="%s" font-weight="%s" fill="%s" text-anchor="%s" '
            'font-family="%s">%s</text>'
            % (x, y, size, weight, fill or PAL["tinta"], anchor, fam, s))

    def linea(x1, y1, x2, y2, color, ancho=2.4, dash=""):
        d = ' stroke-dasharray="%s"' % dash if dash else ""
        add('<line x1="%d" y1="%d" x2="%d" y2="%d" stroke="%s" stroke-width="%.1f"%s/>'
            % (x1, y1, x2, y2, color, ancho, d))

    def etiqueta(x, y, s, color=None, size=10, anchor="middle", weight="normal"):
        """Rotulo con fondo blanco para que se lea sobre los enlaces."""
        color = color or PAL["suave"]
        w = 0.6 * size * len(s) + 8
        x0 = x - w / 2 if anchor == "middle" else (x - w if anchor == "end" else x)
        add('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="3" fill="#ffffff" '
            'fill-opacity="0.94"/>' % (x0, y - size - 1, w, size * 1.5))
        txt(x, y, s, size, color, weight, anchor)

    def wrap(t: str, ancho_px: float, size: float) -> list[str]:
        """Parte un texto en lineas que entran en ancho_px (fuente monoespaciada)."""
        cap = max(8, int(ancho_px / (0.6 * size)))
        palabras, lineas, cur = t.split(" "), [], ""
        for w_ in palabras:
            if len(w_) > cap:
                palabras = None
                break
            cand = w_ if not cur else cur + " " + w_
            if len(cand) <= cap:
                cur = cand
            else:
                lineas.append(cur)
                cur = w_
        if palabras is None:
            return [t[:cap] + "\u2026"]
        if cur:
            lineas.append(cur)
        return lineas

    def parrafo(x, y, t, ancho_px, size=10.5, color=None, lead=15):
        """Escribe un texto envuelto y devuelve la y siguiente."""
        for ln in wrap(t, ancho_px, size):
            txt(x, y, ln, size, color or PAL["suave"])
            y += lead
        return y

    def caja(x, y, w, h, titulo, lineas, fill, borde, ts=13.5):
        add('<rect x="%d" y="%d" width="%d" height="%d" rx="6" fill="%s" stroke="%s" '
            'stroke-width="2"/>' % (x, y, w, h, fill, borde))
        txt(x + w // 2, y + 21, titulo, ts, PAL["tinta"], "bold", "middle", SANS)
        yy = y + 38
        for t in lineas:                       # cada linea se ajusta al ancho de la caja
            for ln in wrap(t, w - 14, 10.5):
                txt(x + w // 2, yy, ln, 10.5, PAL["suave"], "normal", "middle")
                yy += 14
        return yy

    # ------------------------------------------------------------- titulos
    txt(40, 52, "Papel Misionero \u2014 Topolog\u00eda de la red de datos", 27, PAL["tinta"],
        "bold", fam=SANS)
    txt(40, 80, "Arquitectura jer\u00e1rquica de dos niveles MDF/IDF (TIA-568) \u00b7 1 Centro de "
                "C\u00f3mputo Principal + 8 edificios funcionales \u00b7 %d puertos activos "
                "\u00b7 8 enlaces de backbone" % TOTAL_PUERTOS, 15, PAL["suave"], fam=SANS)
    linea(40, 98, 1600, 98, PAL["borde_switch"], 2.5)

    # ------------------------------------------- borde: carrier / router / firewall
    caja(40, 152, 184, 60, "ISP / CARRIER A", ["203.0.113.1/29", "ruta 1 (principal)"],
         PAL["router"], PAL["borde_router"])
    caja(40, 240, 184, 60, "ISP / CARRIER B", ["198.51.100.1/29", "ruta 2 (separada)"],
         PAL["router"], PAL["borde_router"])
    caja(272, 196, 172, 60, "R1-EDGE", ["Cisco 2911", "NAT overload"],
         PAL["router"], PAL["borde_router"])
    caja(490, 196, 160, 60, "ASA5505", ["firewall perimetral", "inside / outside"],
         PAL["fire"], PAL["borde_fire"])
    linea(224, 182, 272, 218, PAL["cobre"])
    linea(224, 270, 272, 234, PAL["cobre"])
    linea(444, 226, 490, 226, PAL["cobre"])
    etiqueta(250, 190, "ISP-1", size=9.5)
    etiqueta(250, 280, "ISP-2", size=9.5)
    etiqueta(467, 216, "G0/0", size=9.5)

    # --------------------------------------------------------------- recuadro MDF
    add('<rect x="%d" y="%d" width="%d" height="%d" rx="10" fill="%s" stroke="%s" '
        'stroke-width="2" stroke-dasharray="9 5"/>' % (MDF[0], MDF[1], MDF[2], MDF[3],
                                                        PAL["mdf"], PAL["borde_switch"]))
    txt(678, 148, "MDF \u2014 Centro de C\u00f3mputo Principal (Administraci\u00f3n)", 15,
        PAL["borde_switch"], "bold", fam=SANS)
    txt(678, 166, "Rack de piso 42U \u00b7 ODF + patch panel 48p", 10.5, PAL["suave"])

    # core: al borde derecho del MDF, para dejar libre el corredor del backbone
    caja(900, 200, 220, 80, "SW-CORE-MDF",
         ["3560-24PS PoE+ L3", "ip routing + servidor DHCP",
          "gateway 10.10.99.1 \u00b7 raiz RSTP"],
         PAL["switch"], PAL["borde_switch"])
    linea(650, 240, 900, 240, PAL["cobre"], 3)
    etiqueta(775, 230, "Fa0/9  \u2192  ASA5505 inside", size=9.5)

    # servidores en columna izquierda, con bus de datos
    for j2, (dev, ip2, srv) in enumerate([("SRV-ARCHIVOS", DNS1, "FTP / HTTP + DNS"),
                                          ("SRV-CORREO", DNS2, "SMTP / POP3"),
                                          ("CALL-AGENT", CALL_AGENT, "central IP emulada")]):
        caja(680, 300 + j2 * 80, 170, 64, dev, [ip2, srv],
             PAL["servidor"], PAL["borde_serv"], 12.5)
    linea(960, 280, 960, 290, PAL["cobre"], 1.8)
    linea(960, 290, 860, 290, PAL["cobre"], 1.8)
    linea(860, 290, 860, 492, PAL["cobre"], 1.8)
    for j2 in range(3):
        linea(860, 332 + j2 * 80, 850, 332 + j2 * 80, PAL["cobre"], 1.8)

    # bancos del edificio de Administracion
    adm = [s for s in SWITCHES if s["edificio"]["clave"] == "ADM"]
    for k, sw in enumerate(adm):
        y0 = 300 + k * 80
        up = ("Gi0/1 \u2192 core Gi0/1 (in-rack)" if sw["banco"] == 1
              else "Gi0/1 \u2190 %s Gi0/2" % adm[0]["nombre"])
        caja(900, y0, 220, 64, sw["nombre"],
             ["3560-24PS PoE+ \u00b7 %d puertos" % len(sw["puertos"]), up],
             PAL["switch"], PAL["borde_switch"], 12.5)
    linea(1010, 280, 1010, 300, PAL["cobre"], 3)
    linea(1010, 364, 1010, 380, PAL["cobre"], 3)

    parrafo(678, 546, "VLAN 99: servidores, central IP y gesti\u00f3n de los 10 switches. "
            "Backbone en fibra monomodo OS2 de 12 hilos (en Packet Tracer se modela con "
            "cobre: ver README, nota 2).", MDF[2] - 36)

    # ------------------------------------------------------------ columna IDF
    y, filas_idf = 140, []
    for sw in SWITCHES:
        if sw["edificio"]["en_mdf"]:
            continue
        filas_idf.append((sw, y))
        y += 96
    for sw, yy in filas_idf:
        if sw["banco"] == 1:
            up = "  ".join("%s \u2192 %s" % (pi, pc)
                           for (pi, pc, _, _, _, cl) in sw["uplinks"] if cl == "backbone")
        else:
            up = "%s \u2190 %s" % sw["uplinks_internos"][0][:2]
        caja(COL, yy, 250, 84, sw["nombre"],
             ["3560-24PS PoE+ \u00b7 %d puertos" % len(sw["puertos"]), up,
              "trunk %s" % ", ".join(map(str, sw["edificio"]["trunks"])),
              "gesti\u00f3n %s" % sw["mgmt"]],
             PAL["switch"], PAL["borde_switch"], 13)
    for sw in SWITCHES:
        for (pi, pc, _, _, _, cl) in sw["uplinks_internos"]:
            if pc.split()[0] == sw["nombre"]:
                continue          # el banco receptor no vuelve a dibujar el mismo cable
            y1 = [yy for s, yy in filas_idf if s is sw]
            y2 = [yy for s, yy in filas_idf if s["nombre"] == pc.split()[0]]
            if y1 and y2:
                xb, xr = COL + 250, COL + 262      # por afuera de las cajas, no sobre el texto
                linea(xb, y1[0] + 66, xr, y1[0] + 66, PAL["cobre"], 3)
                linea(xr, y1[0] + 66, xr, y2[0] + 18, PAL["cobre"], 3)
                linea(xr, y2[0] + 18, xb, y2[0] + 18, PAL["cobre"], 3)

    # --------------------------------------------------- enlaces de backbone
    for sw, yy in filas_idf:
        for (pi, pc, ducto, dist, red, clase) in uplinks_de(sw):
            if clase != "backbone":
                continue
            y2 = yy + 42
            if red:
                # ruta redundante: borde este del predio y entrada por el lado opuesto
                add('<path d="M %d 220 L 1585 220 L 1585 %d L %d %d" fill="none" stroke="%s" '
                    'stroke-width="2.6" stroke-dasharray="9 5"/>' % (FAN[0], y2 - 20, COL + 250,
                                                                    y2 - 20, PAL["fibra"]))
                etiqueta(1568, y2 - 14, "D-06", PAL["fibra"], 9.5, "middle", "bold")
            else:
                linea(FAN[0], FAN[1], COL, y2, PAL["fibra"], 2.4)
                etiqueta((FAN[0] + COL) // 2 + 30, (FAN[1] + y2) // 2,
                         "%s \u00b7 %d m" % (ducto, dist), PAL["fibra"], 10.5, "middle", "bold")

    # ------------------------------------------------------------- leyenda VLAN
    add('<rect x="40" y="352" width="600" height="372" rx="10" fill="#fbfdfe" stroke="#cfdae2" '
        'stroke-width="1.6"/>')
    txt(62, 382, "Segmentaci\u00f3n l\u00f3gica \u2014 VLAN 802.1Q", 15, PAL["tinta"], "bold",
        fam=SANS)
    yv = parrafo(62, 402, "Siete VLANs trunkeadas entre el Core y cada IDF sobre la misma "
                "fibra, sin hilos adicionales por VLAN.", 560) + 18
    for v in [10, 11, 20, 30, 40, 50, 99]:
        n, red, pref, gw, dhcp = VLAN[v]
        add('<rect x="64" y="%d" width="26" height="16" rx="3" fill="%s"/>' % (yv - 12, PAL["vlan"]))
        txt(77, yv, str(v), 10, "#ffffff", "bold", "middle")
        txt(100, yv, "%-15s %s/%-2d  gw %-12s %s"
            % (n, red, pref, gw, "DHCP .100-.199" if dhcp else "IP est\u00e1ticas"), 11)
        yv += 22
    yv += 8
    linea(64, yv, 114, yv, PAL["fibra"], 2.8)
    txt(126, yv + 4, "backbone: fibra OS2 12 hilos en ducto subterr\u00e1neo (Tablas I y VI)", 11)
    yv += 24
    linea(64, yv, 114, yv, PAL["fibra"], 2.8, "9 5")
    txt(126, yv + 4, "ruta redundante a Guardias de Seguridad (RSTP, traza separada)", 11)
    yv += 24
    linea(64, yv, 114, yv, PAL["cobre"], 2.8)
    txt(126, yv + 4, "cableado horizontal: UTP Cat6A, 90 m + 10 m de patch cord (TIA-568)", 11)
    yv += 30
    txt(64, yv, "Dotaci\u00f3n: 41 PCs \u00b7 39 tel\u00e9fonos IP \u00b7 33 c\u00e1maras IP \u00b7 "
        "14 AP \u00b7 8 impresoras", 11, PAL["tinta"], "bold")
    parrafo(64, yv + 19, "PoE+ en tel\u00e9fonos, c\u00e1maras y AP; power inline never en "
            "los puertos de datos de PC e impresoras.", 556, 11)

    # ---------------------------------------------------------- nota redundancia
    add('<rect x="40" y="744" width="600" height="140" rx="10" fill="#fff7f5" stroke="%s" '
        'stroke-width="1.6"/>' % PAL["fibra"])
    txt(62, 772, "Redundancia f\u00edsica selectiva (Tabla I)", 14, PAL["fibra"], "bold",
        fam=SANS)
    yr = parrafo(62, 796, "\u00b7 Guardias de Seguridad: segundo enlace de fibra (D-06, 80 m) "
               "por traza separada, dibujado por el borde este del predio; RSTP lo bloquea y "
               "conmuta al cortarse el principal.", 560, 11, PAL["tinta"], 18)
    parrafo(62, yr + 6, "\u00b7 Centro de C\u00f3mputo: dos acometidas de ISP/carrier por rutas "
            "separadas. El resto de la red es estrella extendida: la falla de un edificio no "
            "afecta a los dem\u00e1s.", 560, 11, PAL["suave"], 18)

    # ------------------------------------------------------------------- pie
    txt(40, 966, "Fuente: Tablas I, II, IV, VI y VII de AE1_Redes_de_Datos.pdf \u00b7 "
                 "distancias del Plano General del Predio (Plano 01) \u00b7 modelable en "
                 "Cisco Packet Tracer 9", 10.5, PAL["suave"])
    add('</g>')
    add('</svg>')
    return guardar("05_DIAGRAMA_TOPOLOGIA.svg", S)


# ==================================================================== main
def main() -> int:
    salidas = [
        gen_cableado(),
        gen_mapa_puertos(),
        gen_inventario(),
        gen_tabla_puertos_md(),
        gen_tabla_puertos_html(),
        gen_tabla_puertos_pdf(),
        svg_topologia(),
        guardar_config("SW-CORE-MDF", core_config()),
        guardar_config("R1-EDGE", r1_config()),
        guardar_config("ASA5505", asa_config()),
        guardar("configs/ISP-A.txt",
                isp_config("ISP-A", "203.0.113.0", "203.0.113.1", "192.168.101", "203.0.113.2")),
        guardar("configs/ISP-B.txt",
                isp_config("ISP-B", "198.51.100.0", "198.51.100.1", "192.168.102", "198.51.100.2")),
    ]
    for sw in SWITCHES:
        salidas.append(guardar("configs/%s.txt" % sw["nombre"], acceso_config(sw)))

    tipos: dict[str, int] = {}
    for f in PUERTOS:
        tipos[f["tipo"]] = tipos.get(f["tipo"], 0) + 1

    print("Kit generado en %s" % BASE)
    print("  %d switches de acceso · %d puertos de acceso" % (len(SWITCHES), TOTAL_PUERTOS))
    print("  %s" % tipos)
    for sw in SWITCHES:
        print("  %-10s %-6s banco %d/%d  %2d puertos  uplinks %d  trunks %s"
              % (sw["nombre"], sw["edificio"]["clave"], sw["banco"], sw["bancos"],
                 len(sw["puertos"]), len(uplinks_de(sw)),
                 ",".join(map(str, sw["edificio"]["trunks"]))))
    print("  cables: %d" % len(modelo_cables()))
    print("  archivos escritos: %d" % len(salidas))

    assert TOTAL_PUERTOS == 135, "se esperaban 135 puertos, hay %d" % TOTAL_PUERTOS
    assert tipos == {"PC": 41, "TEL": 39, "IMPR": 8, "CAM": 33, "AP": 14}, tipos
    for sw in SWITCHES:
        assert len(sw["puertos"]) <= PUERTOS_POR_SWITCH, \
            "%s excede los %d puertos" % (sw["nombre"], PUERTOS_POR_SWITCH)
    svis = [sw["mgmt"] for sw in SWITCHES]
    assert len(set(svis)) == len(svis), "hay IPs de gestion repetidas: %s" % svis
    assert all(len(f) == 9 for f in _resumen_filas()[0]), "la tabla resumen debe tener 9 columnas"
    assert EDIF["ADM"]["_puertos_tot"] == 48
    assert EDIF["PROD"]["_puertos_tot"] == 26
    assert len(SWITCHES) == 10
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
