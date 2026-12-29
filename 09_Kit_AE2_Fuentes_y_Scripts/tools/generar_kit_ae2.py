#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
generar_kit_ae2.py
Genera el kit de topología y configuración para Cisco Packet Tracer de la
Actividad de Evaluación 2 — capa 2 e inter-VLAN sobre la red de AE1
"Diseño de Red de Datos y Cableado Estructurado, Planta Industrial Papel Misionero".

Es una extensión de AE1/packet_tracer/tools/generar_kit.py. Los cambios de AE2 son:

  1. Ruteo inter-VLAN mudado del switch core a un router con subinterfaces
     (router-on-a-stick, consigna 6): nuevo R1-INTERVLAN, el core queda L2 puro.
  2. Redundancia física ampliada (consigna 2): 4 enlaces de respaldo, no 1.
     Tres nuevos uplinks (SW-ADM-B, SW-PROD-B y SW-BASCU con el ducto D-09).
  3. Etiquetado completo de los 135 puestos de trabajo (consigna 3): nomenclatura
     de roseta/periscopio y de patchera, con el color de cada VLAN.

Los 135 puertos, los 8 edificios y las 7 VLANs son los de AE1: no se cambia la
dotación, se le agrega lo que la consigna pide. El resto de AE1 queda intacto.

Uso:
    python3 tools/generar_kit_ae2.py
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

# --------------------------------------------------------------- AE2
SUFIJO = "_AE2"                    # los documentos llevan sufijo para no pisar los de AE1
COSTO_ALT = 40000                  # costo del enlace de respaldo: > 20000 (default de 1 Gb)
                                   # para que el alternate se elija de forma determinista
MGMT_ROUTER = "10.10.99.1"         # gateway de la VLAN 99 = R1-INTERVLAN
MGMT_CORE = "10.10.99.2"           # SVI de gestion del core (deja de ser el gateway)
VLAN_TRUNK_ROUTER = [10, 11, 20, 30, 40, 50, 99]   # las 7 VLANs, sin la 999
VLAN_TRUNK_BD = [30, 40, 99]       # backbone que no lleva datos (dato del informe AE1)
# Etiquetas de los uplinks de respaldo que agrego los anillos del MDF (consigna 2)
ANILLO_NF = {"ADM": "NF-03", "PROD": "NF-04"}
TRONCAL_NF = {"ADM": "NF-00B1", "PROD": "NF-00B2"}   # cada cable tiene su propia etiqueta

# ------------------------------------------------- etiquetado (consigna 3)
PROYECTO = "PM"                    # Papel Misionero
TIPO_ETIQUETA = {                  # sufijo del tipo de servicio
    "PC": "D", "TEL": "V", "IMPR": "I", "CAM": "C", "AP": "W",
}
COLOR_VLAN = {                     # color de etiqueta por VLAN (convención del proyecto)
    10: "#1f4e9c", 11: "#2e9bd6", 20: "#1f7a3d", 30: "#111111",
    40: "#f2f2f2", 50: "#7a3fa0", 99: "#d9a400", 999: "#8a8a8a",
}
TEXTO_COLOR_VLAN = {40: "#000000", 30: "#ffffff"}   # texto claro sobre fondo oscuro y al reves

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
        # AE2: el banco B cierra el anillo con un segundo uplink al core (in-rack, consigna 2)
        uplinks_b2=[("Gi0/2", "Fa0/13", None, None, True)],
        pcs=18, tels=20, impr=3, cams=4, aps=3,
        impr_ips=["10.10.10.51", "10.10.10.52", "10.10.10.53"],
        rack="42U compartido con el Core", pos=(560, 300), pos_extra=(-64, 96),
        nota="48 puertos activos: se implementa con 2 switches de 24p (A y B) unidos por un "
             "troncal, porque Packet Tracer no tiene ning\u00fan switch de 48 puertos con PoE+.",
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
        # AE2: el banco B cierra el anillo con un segundo uplink al core (in-rack, consigna 2)
        uplinks_b2=[("Gi0/2", "Fa0/14", None, None, True)],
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
        uplinks=[("Gi0/1", "Fa0/8", "D-08", 165, False),
                 ("Gi0/2", "Fa0/15", "D-09", 165, True)],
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
    dict(dev="ISP-A", modelo="Router-PT", pos=(100, 240), pos_extra=(0, 0),
         desc="Carrier primario 203.0.113.0/29, ruta fisicamente separada"),
    dict(dev="ISP-B", modelo="Router-PT", pos=(100, 350), pos_extra=(0, 0),
         desc="Carrier secundario 198.51.100.0/29, ruta fisicamente separada"),
    dict(dev="R1-EDGE", modelo="Cisco 2911", pos=(260, 295), pos_extra=(0, 0),
         desc="Router de borde: 1 enlace al ASA + 2 acometidas de ISP. Sin cambios en AE2"),
    # AE2: este es el router de la consigna 6. Va entre el core y el firewall, y es
    # el gateway de las 7 VLANs por subinterfaces 802.1Q (router-on-a-stick).
    dict(dev="R1-INTERVLAN", modelo="Cisco 2911", pos=(260, 175), pos_extra=(0, 0),
         desc="Router de interconexion inter-VLAN: 7 subinterfaz dot1Q en Gi0/0, "
              "Gi0/1 al ASA y gateway + servidor DHCP de toda la planta"),
    dict(dev="ASA5505", modelo="Cisco ASA 5505", pos=(440, 175), pos_extra=(0, 0),
         desc="Firewall perimetral: inside hacia R1-INTERVLAN, outside hacia R1-EDGE"),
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
            elif e.get("uplinks_b2"):
                # AE2 (consigna 2): el banco 2 cierra el anillo con su propio uplink al
                # core, ademas del troncal interno que recibe del banco 1.
                sw["uplinks"] = [u + ("inrack" if u[2] is None else "backbone",)
                                 for u in e["uplinks_b2"]]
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
# ------------------------------------------- etiquetado (consigna 3)
# Codigo corto de edificio para las etiquetas. Es el que va impreso, asi que
# tiene que caber en un sticker de 25 mm y decir cual es la patchera de destino.
CODIGO_ETIQUETA = {
    "ADM": "ADM", "PROD": "PRD", "ACPIO": "ACO", "CALID": "CAL",
    "EMPAQ": "EMP", "GUARD": "GUA", "RECEP": "REC", "BASCU": "BAS",
}


def banco_etiqueta(sw: dict) -> str:
    """A o B para los edificios de dos bancos, 1 para los de un solo banco."""
    return "AB"[sw["banco"] - 1] if sw["bancos"] > 1 else "1"


def toma_etiqueta(f: dict) -> str:
    """Fa0/14 -> '014'. El numero de toma coincide con el numero de puerto."""
    return f["puerto"].split("/")[1].rjust(3, "0")


def campos_etiqueta(f: dict) -> dict:
    """Los 4 campos de la etiqueta de un puerto de acceso (consigna 3).

    La regla del proyecto es que el MISMO numero aparece en los tres puntos de la
    interconexion: toma (roseta o periscopio) = puerto de patchera = puerto de
    switch. Eso es lo que permite encontrar un extremo mirando el otro.
    """
    sw = SW[f["switch"]]
    ed = CODIGO_ETIQUETA[sw["edificio"]["clave"]]
    ba, to = banco_etiqueta(sw), toma_etiqueta(f)
    pre = "%s-%s-%s" % (PROYECTO, ed, ba)
    return {
        "roseta": "%s-%s-%s" % (pre, to, TIPO_ETIQUETA[f["tipo"]]),
        "periscopio": "%s-%s-%s" % (pre, to, TIPO_ETIQUETA[f["tipo"]]),
        "patchera": "PP-%s-%s" % (ed, ba),
        "puerto_patchera": to,
        "etiqueta_patchera": "%s-%s" % (pre, to),
        "prefijo": pre,
    }


# ======================================================= 05_ETIQUETAS.csv
COLOR_TIPO = {"PC": "Datos", "TEL": "Voz", "IMPR": "Impresora", "CAM": "CCTV", "AP": "Wi-Fi"}


def gen_etiquetas() -> Path:
    """Consigna 3: una fila por puesto, con la etiqueta de los dos extremos."""
    filas = []
    for f in PUERTOS:
        et = campos_etiqueta(f)
        sw = SW[f["switch"]]
        filas.append([
            et["roseta"], et["etiqueta_patchera"], et["patchera"], et["puerto_patchera"],
            f["switch"], f["puerto"], "%d" % f["vlan"], acc(vname(f["vlan"])),
            TIPO_ETIQUETA[f["tipo"]], "%s (%s)" % (f["tipo"], COLOR_TIPO[f["tipo"]]),
            COLOR_VLAN[f["vlan"]], f["nombre"], acc(f["edificio"]), sw["edificio"]["rack"],
            acc(f["desc"]), f["alim"].replace("power inline ", ""), f["modo"], f["ip"],
            f["nota"] or "-",
        ])
    return guardar_csv(
        "05_ETIQUETAS%s.csv" % SUFIJO,
        ["etiqueta_roseta_periscopio", "etiqueta_patchera", "patchera", "puerto_patchera",
         "switch", "puerto_switch", "vlan", "vlan_nombre", "sufijo_tipo", "servicio",
         "color_vlan", "nombre_dispositivo_pt", "edificio", "rack", "descripcion",
         "alimentacion", "modo_ip", "ip", "nota"], filas)


# ================================================== 06_MATRIZ_TRUNKS.csv
def gen_matriz_trunks() -> Path:
    """Consignas 2 y 5: por puerto de red, modo, VLANs permitidas y rol de STP."""
    filas = []
    vls = [10, 11, 20, 30, 40, 50, 99]

    # uplinks de los 10 switches de acceso (hacia el core y entre bancos)
    for sw in SWITCHES:
        for (pi, pc, ducto, dist, red, clase) in uplinks_de(sw):
            if clase == "interno" and sw["banco"] > 1:
                continue
            etiqueta_enlace = (ANILLO_NF[sw["edificio"]["clave"]] if (red and clase == "inrack")
                               else ((ducto + "-R") if (red and ducto) else (ducto or "in-rack")))
            filas.append([
                sw["nombre"], pi, "trunk",
                "SW-CORE-MDF " + pc if clase != "interno" else pc,
                NATIVE, ",".join(map(str, sw["edificio"]["trunks"])),
                "-", etiqueta_enlace, "%d m" % dist if dist else "in-rack",
                "alternate (cost %d)" % COSTO_ALT if red else "root port / designated",
            ])
    # trunk del core al router de inter-VLAN (consigna 6)
    filas.append([
        "SW-CORE-MDF", "Gi0/2", "trunk", "R1-INTERVLAN Gi0/0", NATIVE,
        ",".join(map(str, VLAN_TRUNK_ROUTER)), "-", "NF-01", "1 m",
        "designated (enlace sin loop)",
    ])
    # puertos de acceso
    for sw in SWITCHES:
        for f in sw["puertos"]:
            filas.append([
                sw["nombre"], f["puerto"], "access", f["nombre"], f["vlan"],
                "portfast + bpduguard", campos_etiqueta(f)["etiqueta_patchera"],
                "tomado horizontal", "90 m m\u00e1x", "edge (no genera BPDU)",
            ])
    # servidores en el core
    for eq in MDF_EQUIPOS:
        filas.append(["SW-CORE-MDF", eq["pto"], "access", eq["dev"], 99,
                      "portfast + bpduguard", "PM-MDF-1", "in-rack", "1 m",
                      "edge (no genera BPDU)"])
    return guardar_csv(
        "06_MATRIZ_TRUNKS%s.csv" % SUFIJO,
        ["equipo", "puerto", "modo", "otro_extremo", "vlan_nativa_o_asignada",
         "vlan_permitidas_o_seguridad", "etiqueta_patchera", "ducto_o_toma", "largo",
         "rol_spanning_tree"], filas)


# ============================================ 13_ETIQUETAS_IMPRIMIBLES.html
def gen_etiquetas_html() -> Path:
    """Hoja de etiquetas lista para imprimir: 24 por hoja A4 (3 x 8)."""
    css = """
    @page { size: A4; margin: 8mm; }
    body { font-family: Verdana, Geneva, sans-serif; margin: 0; }
    h1 { font-size: 15pt; margin: 0 0 2mm; }
    p.sub { font-size: 8.5pt; color: #55636e; margin: 0 0 4mm; }
    .hoja { page-break-after: always; }
    .hoja:last-child { page-break-after: auto; }
    .grid { display: grid; grid-template-columns: repeat(3, 1fr); gap: 2mm; }
    .et { border: 0.4mm solid #b9c4cc; border-left-width: 2.4mm; border-radius: 1.5mm;
          height: 24mm; padding: 1.6mm 2mm; box-sizing: border-box; overflow: hidden; }
    .et .cod { font-family: 'DejaVu Sans Mono', Consolas, monospace; font-size: 10.5pt;
               font-weight: bold; letter-spacing: -0.2pt; }
    .et .tipo { font-size: 7pt; font-weight: bold; float: right; }
    .et .pie { font-size: 6.4pt; color: #33424e; margin-top: 0.8mm;
               font-family: 'DejaVu Sans Mono', Consolas, monospace; }
    .et .vlan { font-size: 6.4pt; color: #33424e; }
    h2 { font-size: 9.5pt; margin: 5mm 0 1.5mm; }
    /* El pie va al final de cada hoja, en flujo normal: con position:fixed
       Chrome lo dibuja al principio de la hoja siguiente. No se llama .pie
       porque ése es el texto de cada sticker. */
    .pie-hoja { margin-top: 2.5mm; border-top: 0.3mm solid #cfdae2;
                padding-top: 0.8mm; font-size: 6.6pt; color: #55636e; }
    .pie-hoja .der { float: right; }
    """
    L = ["<!DOCTYPE html><html lang='es'><head><meta charset='utf-8'>",
         "<title>Hoja de etiquetas - Papel Misionero AE2</title>",
         "<style>%s</style></head><body>" % css,
         "<h1>Etiquetas de identificaci&oacute;n &mdash; Papel Misionero (AE2, consigna 3)</h1>",
         "<p class='sub'><b>Ingeniería en Sistemas &middot; Universidad de la Cuenca del "
         "Plata &middot; Integrante: Lucio Amarilla</b><br>Un sticker por extremo. Lado "
         "terminal: se pega en la roseta o en el "
         "periscopio. Lado rack: se pega en el puerto de la patchera, encima del cable de "
         "parcheo. El n&uacute;mero es el mismo en los tres puntos de la interconexi&oacute;n. "
         "Tama&ntilde;o sugerido: 25 &times; 18 mm en papel adhesivo blanco.</p>"]
    hojas = [PUERTOS[i:i + 24] for i in range(0, len(PUERTOS), 24)]
    for hi, hoja in enumerate(hojas, start=1):
        L.append("<div class='hoja'><h2>Hoja %d de %d &mdash; %d etiquetas</h2><div class='grid'>"
                 % (hi, len(hojas), len(hoja)))
        for f in hoja:
            et = campos_etiqueta(f)
            sw = SW[f["switch"]]
            L.append(
                "<div class='et' style='border-left-color:%s'>"
                "<span class='tipo' style='color:%s'>%s / VLAN %d</span>"
                "<div class='cod'>%s</div>"
                "<div class='pie'>%s &rarr; %s &middot; %s %s &middot; %s</div>"
                "<div class='vlan'>%s</div></div>"
                % (COLOR_VLAN[f["vlan"]], COLOR_VLAN[f["vlan"]] if f["vlan"] not in (40,) else "#444",
                   TIPO_ETIQUETA[f["tipo"]], f["vlan"], et["etiqueta_patchera"],
                   et["etiqueta_patchera"], et["patchera"], f["switch"], f["puerto"],
                   f["nombre"], acc(vname(f["vlan"]))))
        L.append("</div>")
        L.append("<div class='pie-hoja'>Ingeniería en Sistemas &middot; Universidad de la "
                 "Cuenca del Plata &middot; Integrante: Lucio Amarilla"
                 "<span class='der'>Hoja %d de %d</span></div>" % (hi, len(hojas)))
        L.append("</div>")
    L.append("</body></html>")
    return guardar("13_ETIQUETAS_IMPRIMIBLES.html", L)


# ============================================================ 01_CABLEADO_AE2.csv
def modelo_cables() -> list[list[str]]:
    cab: list[list[str]] = []

    def add(etq, o, op, d, dp, medio_real, dist, obs):
        cab.append([etq, o, op, d, dp, "cobre", medio_real, dist, obs])

    for sw in SWITCHES:
        for (pi, pc, ducto, dist, red, clase) in uplinks_de(sw):
            if clase == "interno" and sw["banco"] > 1:
                continue          # el mismo cable ya lo lista el banco que lo origina
            if clase == "interno":
                etq, dr, mr = TRONCAL_NF[sw["edificio"]["clave"]], "in-rack", "cobre UTP Cat6A"
                obs = ("Troncal interno entre los dos bancos de %s (%d + %d puertos)"
                       % (sw["edificio"]["nombre"],
                          len(SW[sw["nombre"]]["puertos"]),
                          len([s for s in SWITCHES if s["edificio"] is sw["edificio"]
                               and s["banco"] == 2][0]["puertos"])))
            elif clase == "inrack" and sw["banco"] > 1:
                # AE2: uplink de respaldo del anillo, dentro del rack 42U del MDF.
                # No suma metraje de campo, asi que no altera las Tablas I y VI de AE1.
                etq, dr, mr = ANILLO_NF[sw["edificio"]["clave"]], "in-rack", "cobre UTP Cat6A"
                obs = ("Segundo uplink de respaldo de %s al core: cierra el anillo del MDF "
                       "(consigna 2). Es in-rack, no suma metraje de fibra de campo"
                       % sw["edificio"]["nombre"])
            elif clase == "inrack":
                etq, dr, mr = "NF-00", "in-rack", "cobre UTP Cat6A"
                obs = ("El MDF esta dentro del edificio de Administracion: enlace interno de rack, "
                       "no forma parte del metraje de fibra de campo (Tabla I)")
            else:
                etq = (ducto + "-R") if red else ducto
                dr, mr = "%d m" % dist, "fibra OS2 12 hilos"
                if red:
                    obs = ("Enlace de respaldo por traza fisicamente separada del ducto %s "
                           "(Tablas I y VI): lo mantiene RSTP en alternate y conmuta al cortarse "
                           "el principal (consigna 2)" % ducto)
                else:
                    obs = "Ducto subterraneo HDPE, zanja 0,40 x 0,80 m (Tabla VI)"
            add(etq, sw["nombre"], pi,
                "SW-CORE-MDF" if clase != "interno" else pc.split()[0],
                pc if clase != "interno" else pc.split()[-1],
                mr, dr, obs)
    # AE2 (consigna 6): el core deja de estar conectado al firewall. En su lugar el
    # router de interconexion sube al core por trunk y baja al firewall por el /30 interno.
    add("NF-01", "SW-CORE-MDF", "Gi0/2", "R1-INTERVLAN", "Gi0/0", "cobre UTP Cat6A", "1 m",
        "Trunk de las 7 VLANs hacia el router de interconexion inter-VLAN "
        "(router-on-a-stick, consigna 6). Sustituye al enlace Fa0/9 de AE1")
    add("NF-01B", "R1-INTERVLAN", "Gi0/1", "ASA5505", "Gig0/1 (inside)", "cobre UTP Cat6A",
        "1 m", "Enlace interior del rack 42U: 172.16.0.0/30 entre el router y el firewall")
    add("NF-02", "ASA5505", "Gig0/0 (outside)", "R1-EDGE", "Gi0/0", "cobre UTP Cat6A",
        "2 m", "Igual que AE1: el firewall sigue con su enlace al router de borde")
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
        "01_CABLEADO%s.csv" % SUFIJO,
        ["etiqueta", "origen", "puerto_origen", "destino", "puerto_destino",
         "medio_en_packet_tracer", "medio_real_instalado", "distancia", "observacion"],
        modelo_cables())


# ===================================================== 03_MAPA_PUERTOS_AE2.csv
def gen_mapa_puertos() -> Path:
    filas = []
    for f in PUERTOS:
        et = campos_etiqueta(f)
        filas.append([f["edificio"], f["switch"], f["puerto"],
                      "VLAN %d (%s)" % (f["vlan"], vname(f["vlan"])), f["tipo"], f["nombre"],
                      f["desc"], et["roseta"], et["patchera"], et["puerto_patchera"],
                      f["posicion"] or "-", f["alim"], f["modo"], f["ip"], f["nota"] or "-"])
    return guardar_csv(
        "03_MAPA_PUERTOS%s.csv" % SUFIJO,
        ["edificio", "switch", "puerto", "vlan", "tipo", "nombre_dispositivo_pt",
         "descripcion", "etiqueta_roseta_periscopio", "patchera", "puerto_patchera",
         "puesto", "alimentacion", "modo_ip", "ip", "nota"], filas)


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
    L = banner("SW-CORE-MDF - Switch Core L2 del MDF (Centro de Computo)",
               "24p + uplinks · L2 PURO · raiz RSTP · trunk al router inter-VLAN")
    L += [
        "! ---------------------------------------------------------------",
        "! Pegar este archivo ENTERO en la CLI, sin tipear nada antes: la",
        "! linea siguiente entra en modo configuracion y todo lo de abajo",
        "! es valido. El 'end' del final vuelve al modo exec.",
        "! ---------------------------------------------------------------",
        "configure terminal",
        "!",
        "enable secret " + SECRET,
        "service password-encryption",
        "hostname SW-CORE-MDF",
        "no ip domain-lookup",
        "username %s privilege 15 secret %s" % (USER, USER_SECRET),
        "banner motd ^",
        "  SW-CORE-MDF  -  Centro de Computo Principal  -  Papel Misionero",
        "  Switch Core L2 (AE2). Gestion: %s   Habilitacion: %s / %s"
        % (MGMT_CORE, USER, PASSWORD),
        "^",
        "!",
        "! ---------------------------------------------------------------",
        "! VLANs (Tabla II del informe AE1, sin cambios)",
        "! ---------------------------------------------------------------",
    ]
    for v in [10, 11, 20, 30, 40, 50, 99, NATIVE]:
        L += ["vlan %d" % v, " name %s" % vname(v).upper(), "!"]
    L += [
        "! ---------------------------------------------------------------",
        "! AE2 - EL CORE YA NO RUTEA ENTRE VLANs (consigna 6)",
        "!",
        "! En AE1 el gateway de las 7 VLANs era este switch, con una SVI por",
        "! VLAN e 'ip routing'. En AE2 esa funcion pasa al router R1-INTERVLAN,",
        "! que entra por Gi0/2 con 7 subinterfaz 802.1Q. Este switch queda como",
        "! L2 puro: solo conmutacion, VLANs y Spanning Tree.",
        "!",
        "! La unica IP de capa 3 que queda en el core es la de gestion (VLAN 99),",
        "! que ahora es %s porque el .1 lo quedo el router." % MGMT_CORE,
        "! ---------------------------------------------------------------",
        "no ip routing",
        "!",
        "! ---------------------------------------------------------------",
        "! Backbone: uplinks a los IDF y a los bancos del MDF (Tablas I, V y VI)",
        "!",
        "! ADVERTENCIA PACKET TRACER: si tu modelo de core no expone 8 puertos",
        "! de uplink, renombra en bloque las interfaces Fa0/1 .. Fa0/15 con el",
        "! prefijo real que muestre el equipo antes de pegar este archivo.",
        "! ---------------------------------------------------------------",
    ]
    for sw in SWITCHES:
        e = sw["edificio"]
        for (pi, pc, ducto, dist, red, clase) in sw["uplinks"]:
            if clase == "inrack" and sw["banco"] == 1:
                desc = "UPLINK IN-RACK -> %s (mismo rack 42U del MDF)" % sw["nombre"]
            elif clase == "inrack":
                desc = ("ENLACE IN-RACK -> %s %s - RESPALDO del anillo del MDF"
                        % (sw["nombre"], pi))
            elif red:
                desc = "BACKBONE %s -> %s (%d m) - ENLACE DE RESPALDO" % (ducto, e["switch"], dist)
            else:
                desc = ("BACKBONE %s -> %s (%d m) - fibra OS2 12 hilos en ducto HDPE"
                        % (ducto, e["switch"], dist))
            L += trunk_block(pc, desc, e["trunks"])
            if red:
                L += ["! Enlace de respaldo (consigna 2): RSTP lo mantiene en alternate",
                      "! (bloqueado) y conmuta solo si se corta el principal. El costo",
                      "! 40000 es mayor que el default de 1 Gb (20000) para que el",
                      "! alternate se elija siempre, sin depender del desempate.",
                      " spanning-tree cost %d" % COSTO_ALT,
                      "!"]
    L += [
        "! ---------------------------------------------------------------",
        "! Trunk de las 7 VLANs hacia el router de interconexion (consigna 6).",
        "! Tiene que ir por Gi0/2, que en AE1 estaba libre.",
        "!",
        "! ADVERTENCIA PACKET TRACER: si tu core no expone Gi0/2, mové el uplink",
        "! de SW-ADM-A (Gi0/1 del core) a un Fa0/x libre y poné el router ahi.",
        "! ---------------------------------------------------------------",
    ]
    L += trunk_block("Gi0/2", "NF-01 -> R1-INTERVLAN Gi0/0 (router-on-a-stick: 7 subinterfaz dot1Q)",
                    VLAN_TRUNK_ROUTER)
    L += [
        "! ---------------------------------------------------------------",
        "! Servidores y central IP en el rack (VLAN 99)",
        "!",
        "! Fa0/9 queda LIBRE: en AE2 el firewall ya no cuelga del core, lo",
        "! atiende R1-INTERVLAN. Se reserva para un eventual segundo trunk al",
        "! router o para ampliar el rack.",
        "! ---------------------------------------------------------------",
    ]
    for eq in MDF_EQUIPOS:
        L += [
            "interface " + eq["pto"],
            " description " + eq["desc"],
            " switchport mode access",
            " switchport access vlan 99",
            " spanning-tree portfast",
            " spanning-tree bpduguard enable",
            " no shutdown",
            "!",
        ]
    L += [
        "! ---------------------------------------------------------------",
        "! Unica interfaz de capa 3 del core: la de gestion (consigna 3 y 7)",
        "!",
        "! El gateway ya no es el .1: el .1 es la subinterfaz Gi0/0.99 del",
        "! router. Por eso el core necesita 'ip default-gateway' para que lo",
        "! alcancen por SSH desde la VLAN 99 y para responderle al router.",
        "! ---------------------------------------------------------------",
        "interface Vlan99",
        " description SVI VLAN 99 - GESTION (unica IP de capa 3 del core)",
        " ip address %s 255.255.255.0" % MGMT_CORE,
        " no shutdown",
        "!",
        "ip default-gateway " + MGMT_ROUTER,
        "!",
        "! ---------------------------------------------------------------",
        "! Spanning Tree: el core es la raiz de la red (consigna 2)",
        "!",
        "! Con prioridad 4096 en todas las VLANs, los uplinks de los IDF son",
        "! root port y los enlaces de respaldo quedan en alternate.",
        "! ---------------------------------------------------------------",
        "spanning-tree mode rapid-pvst",
        "spanning-tree vlan 10-99 priority 4096",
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
        "! ---------------------------------------------------------------",
        "! Pegar este archivo ENTERO en la CLI, sin tipear nada antes: la",
        "! linea siguiente entra en modo configuracion y todo lo de abajo",
        "! es valido. El 'end' del final vuelve al modo exec.",
        "! ---------------------------------------------------------------",
        "configure terminal",
        "!",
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
        elif clase == "inrack" and sw["banco"] > 1:
            desc = ("UPLINK IN-RACK -> SW-CORE-MDF Fa0/%s - ENLACE DE RESPALDO del anillo"
                    % pc.split("/")[1])
        elif clase == "inrack":
            desc = "UPLINK IN-RACK -> SW-CORE-MDF (MDF en el mismo rack)"
        elif red:
            desc = "BACKBONE %s -> SW-CORE-MDF (%d m) - ENLACE DE RESPALDO" % (ducto, dist)
        else:
            desc = "BACKBONE %s -> SW-CORE-MDF (%d m) - fibra OS2 12 hilos" % (ducto, dist)
        L += trunk_block(pi, desc, e["trunks"])
        if red:
            L += [
                "! Enlace de respaldo del par (consigna 2): RSTP lo mantiene",
                "! bloqueado en alternate y conmuta solo si se corta el principal.",
                "! El costo 40000 supera el default de 1 Gb (20000) para que la",
                "! eleccion del alternate sea siempre la misma.",
                " spanning-tree cost %d" % COSTO_ALT,
                "!",
            ]
    L += [
        "! ---------------------------------------------------------------",
        "! SVI de gestion en VLAN 99",
        "!",
        "! En AE1 este switch no necesitaba default-gateway porque el core",
        "! ruteaba entre VLANs. En AE2 el gateway es el router, asi que sin",
        "! esta linea el switch no responde al ping de control ni acepta SSH.",
        "! ---------------------------------------------------------------",
        "interface Vlan99",
        " description SVI Gestion - %s" % sw["mgmt"],
        " ip address %s 255.255.255.0" % sw["mgmt"],
        " no shutdown",
        "!",
        "ip default-gateway " + MGMT_ROUTER,
        "!",
        "! ---------------------------------------------------------------",
        "! Puertos de acceso: %d puertos = %d equipos" % (len(sw["puertos"]), len(sw["puertos"])),
        "! Orden: PCs, telefonos IP, impresoras, camaras IP y AP Wi-Fi.",
        "! La description arranca con la etiqueta de la roseta/periscopio",
        "! (consigna 3), para que el puerto se identifique mirando la patchera.",
        "! ---------------------------------------------------------------",
    ]
    for f in sw["puertos"]:
        L += [
            "interface " + f["puerto"],
            " description [%s] %s - %s" % (campos_etiqueta(f)["roseta"], f["desc"], f["nombre"]),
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


def router_intervlan_config() -> list[str]:
    """R1-INTERVLAN: el router de la consigna 6 (router-on-a-stick)."""
    L = banner("R1-INTERVLAN - Router de interconexion inter-VLAN (consigna 6)",
               "Cisco 2911 · 7 subinterfaz 802.1Q · gateway + DHCP de la planta")
    L += [
        "! ---------------------------------------------------------------",
        "! Pegar este archivo ENTERO en la CLI, sin tipear nada antes: la",
        "! linea siguiente entra en modo configuracion y todo lo de abajo",
        "! es valido. El 'end' del final vuelve al modo exec.",
        "! ---------------------------------------------------------------",
        "configure terminal",
        "!",
        "enable secret " + SECRET,
        "service password-encryption",
        "hostname R1-INTERVLAN",
        "no ip domain-lookup",
        "username %s privilege 15 secret %s" % (USER, USER_SECRET),
        "banner motd ^",
        "  R1-INTERVLAN  -  Router de interconexion inter-VLAN  -  Papel Misionero",
        "  Gateway de las 7 VLANs. Gestion: %s   Habilitacion: %s / %s"
        % (MGMT_ROUTER, USER, PASSWORD),
        "^",
        "!",
        "! ADVERTENCIA PACKET TRACER: si tu modelo rotula los puertos",
        "! 'GigabitEthernet0/0', 'Gig0/0' es lo mismo. Si tenes una subinterfaz",
        "! fisica ocupada, ajusta el nombre antes de pegar el archivo.",
        "!",
        "ip routing",
        "!",
        "! ---------------------------------------------------------------",
        "! Interfaz fisica hacia el core: TRUNK, sin direccion IP",
        "!",
        "! El ruteo entre VLANs se hace con subinterfaz logicas sobre este",
        "! mismo cable (router-on-a-stick). La interfaz fisica no lleva IP.",
        "! El core Gi0/2 tiene que permitir las 7 VLANs en el trunk.",
        "! ---------------------------------------------------------------",
        "interface Gi0/0",
        " description NF-01 -> SW-CORE-MDF Gi0/2 - trunk 802.1Q (cobre UTP Cat6A)",
        " no ip address",
        " no shutdown",
        "!",
        "! ---------------------------------------------------------------",
        "! Una subinterfaz por VLAN (dot1Q = numero de VLAN)",
        "!",
        "! El numero de la subinterfaz .XX coincide con el ID de la VLAN, y la",
        "! direccion es la que en AE1 tenia la SVI del core: los equipos finales",
        "! no cambian de gateway ni de IP en AE2.",
        "! ---------------------------------------------------------------",
    ]
    for v in VLAN_TRUNK_ROUTER:
        n, red, pref, gw, dhcp = VLAN[v]
        L += [
            "interface Gi0/0.%d" % v,
            " description VLAN %d - %s - gateway de la VLAN" % (v, n.upper()),
            " encapsulation dot1Q %d" % v,
            " ip address %s %s" % (gw, m(pref)),
            " no shutdown",
            "!",
        ]
    L += [
        "! ---------------------------------------------------------------",
        "! Enlace al firewall perimetral (dentro del rack 42U del MDF)",
        "!",
        "! En AE1 el firewall estaba conectado al core; en AE2 cuelga de este",
        "! router, que pasa a ser el borde interno de la planta.",
        "! Gi0/2 queda libre como reserva de expansion.",
        "! ---------------------------------------------------------------",
        "interface Gi0/1",
        " description NF-01B -> ASA5505 Gig0/1 (inside) - 172.16.0.0/30",
        " ip address 172.16.0.1 255.255.255.252",
        " no shutdown",
        "!",
        "! ---------------------------------------------------------------",
        "! Tabla de rutas: el default sale por el firewall hacia el borde",
        "!",
        "! Las 7 VLANs son redes directamente conectadas a las subinterfaz, y",
        "! el unico destino que falta es Internet. No hace falta ninguna ruta",
        "! estatica: esa es la ventaja de mover el gateway aca.",
        "! ---------------------------------------------------------------",
        "ip route 0.0.0.0 0.0.0.0 172.16.1.1",
        "!",
        "! ---------------------------------------------------------------",
        "! Servidor DHCP de la planta (en AE1 lo era el core)",
        "!",
        "! El servidor esta en la VLAN 99 y los pedidos llegan por la",
        "! subinterfaz Gi0/0.99, que ya esta en esa VLAN: por eso NO hace",
        "! falta 'ip helper-address'. Si algun dia el DHCP se moviera a una",
        "! sola maquina de la VLAN 99, se agrega en cada subinterfaz:",
        "!   ip helper-address 10.10.99.13",
        "!",
        "! Las camaras (V30), los AP (V50) y las impresoras llevan IP",
        "! estatica: en Packet Tracer no todos los clientes DHCP de camara y",
        "! AP son confiables.",
        "! ---------------------------------------------------------------",
    ]
    for v in [10, 11, 20, 40]:
        L += [
            "ip dhcp excluded-address %s.1 %s.59" % (prefijo(VLAN[v][1]), prefijo(VLAN[v][1])),
            "ip dhcp pool V%d" % v,
            " network %s %s" % (VLAN[v][1], m(VLAN[v][2])),
            " default-router %s" % VLAN[v][3],
            " dns-server %s %s" % (DNS1, DNS2),
            " domain-name %s" % DOMAIN,
            " range %s.100 %s.199" % (prefijo(VLAN[v][1]), prefijo(VLAN[v][1])),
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


def r1_config() -> list[str]:
    L = banner("R1-EDGE - Router de borde del Centro de Computo",
               "2911 · 2 acometidas de ISP por rutas separadas · NAT overload")
    L += [
        "! ---------------------------------------------------------------",
        "! Pegar este archivo ENTERO en la CLI, sin tipear nada antes: la",
        "! linea siguiente entra en modo configuracion y todo lo de abajo",
        "! es valido. El 'end' del final vuelve al modo exec.",
        "! ---------------------------------------------------------------",
        "configure terminal",
        "!",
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
               "inside 172.16.0.2/30 · outside 172.16.1.1/30 · NAT + servicios publicados")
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
        "! AE2: el inside paso a mirar a R1-INTERVLAN, no al core.",
        "! outside y sus NAT quedan igual que en AE1.",
        "!",
        "! Interfaces: outside hacia R1-EDGE, inside hacia R1-INTERVLAN.",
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
        " ip address 172.16.0.2 255.255.255.252",
        " no shutdown",
        "exit", "!",
        "interface Management0/0",
        " management-only",
        " no shutdown",
        "exit", "!",
        "! ---------------------------------------------------------------",
        "! La red interna vive detras de R1-INTERVLAN, que es el que hace",
        "! el ruteo entre VLANs (consigna 6). El salto siguiente es .1.",
        "! ---------------------------------------------------------------",
        "route inside 10.10.0.0 255.255.0.0 172.16.0.1",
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
        "! ---------------------------------------------------------------",
        "! Pegar este archivo ENTERO en la CLI, sin tipear nada antes: la",
        "! linea siguiente entra en modo configuracion y todo lo de abajo",
        "! es valido. El 'end' del final vuelve al modo exec.",
        "! ---------------------------------------------------------------",
        "configure terminal",
        "!",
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
         "Generado por `tools/generar_kit_ae2.py`. Las cantidades salen de la Tabla IV y la Tabla VII "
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
          "**Total de equipos de red: %d** — 1 router de interconexión inter-VLAN (nuevo en AE2), "
          "1 router de borde, 1 firewall, 1 switch core, "
          "%d switches de acceso, 2 carriers modelados, 2 servidores y 1 central IP emulada. "
          "A esto se le suman los 137 equipos finales de la sección 2."
          % (n, len(SWITCHES)), "",
          "> Lo único que AE2 agrega al inventario es el `R1-INTERVLAN`. Todo lo demás son los "
          "> mismos equipos de AE1, con los mismos modelos y las mismas IPs.", ""]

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
          "1. Arranc\u00e1 por el **MDF**: `R1-INTERVLAN`, `R1-EDGE`, `ASA5505`, `SW-CORE-MDF`, "
          "`SW-ADM-A`, `SW-ADM-B`, `SW-PROD-A`, `SW-PROD-B`, los dos servidores y el Call "
          "Agent. Cable\u00e1 entre ellos con las filas `NF-*` de `01_CABLEADO_AE2.csv`. "
          "**El `R1-INTERVLAN` va primero**: es el que le da vida a las 7 VLANs.",
          "2. Sum\u00e1 los dos carriers (`ISP-A` e `ISP-B`) y sus PCs de prueba (filas `ISP-*`).",
          "3. Agreg\u00e1 los **8 IDF** con su enlace de fibra al core (filas `D-01` a `D-08`) y "
          "los troncales internos `NF-00B` (SW-ADM-A\u2194SW-ADM-B y SW-PROD-A\u2194SW-PROD-B).",
          "4. Agreg\u00e1 los **3 uplinks de respaldo** de la consigna 2: `NF-03` (SW-ADM-B Gi0/2 "
          "\u2192 core Fa0/13), `NF-04` (SW-PROD-B Gi0/2 \u2192 core Fa0/14) y `D-09-R` "
          "(SW-BASCU Gi0/2 \u2192 core Fa0/15). Con esto la red queda con 4 enlaces "
          "redundantes y dos anillos.",
          "5. Reci\u00e9n entonces cable\u00e1 los 135 equipos finales, switch por switch y en el "
          "orden de `03_MAPA_PUERTOS_AE2.csv` (todas las PC de un switch, despu\u00e9s los "
          "tel\u00e9fonos, luego impresoras, c\u00e1maras y AP).",
          "6. Peg\u00e1 las configuraciones en este orden: `R1-INTERVLAN.txt` \u2192 "
          "`SW-CORE-MDF.txt` \u2192 los 10 switches de acceso \u2192 `ASA5505.txt` \u2192 "
          "`R1-EDGE.txt` \u2192 los carriers. El `R1-EDGE` y los carriers no cambian "
          "respecto de AE1.",
          "7. Configur\u00e1 por GUI los servidores, el Call Agent, los AP, las c\u00e1maras y los "
          "tel\u00e9fonos siguiendo `configs/ENDPOINTS.md` y `configs/CALL_AGENT.md`.",
          "8. Etiquet\u00e1: imprim\u00ed `13_ETIQUETAS_IMPRIMIBLES.html` y aplic\u00e1 las "
          "etiquetas seg\u00fan `04_ETIQUETADO.md` (consigna 3).",
          "9. Ejecut\u00e1 `08_PLAN_PRUEBAS_AE2.md` de punta a punta.", ""]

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
          "**Packet Tracer no tiene ning\u00fan switch de 48 puertos.** El cat\u00e1logo oficial "
          "de PT 9.0.0 ofrece `2960-24TT`, `2950-24`, `2950T-24`, `3560-24PS`, `3650-24PS`, "
          "`Switch-PT`, `IE2000`, `IE-3400` e `IE-9320`, y el de 48 no est\u00e1 entre ellos. "
          "As\u00ed que los dos bancos no son un rodeo: son la \u00fanica forma de representar "
          "el switch de 48 puertos del proyecto dentro de la herramienta.",
          "",
          "Lo que s\u00ed cambia con los dos bancos es el uplink del banco B, que hace falta para "
          "cerrar el anillo 1 (cable `NF-03`). Y ese enlace se justifica por la consigna 2, no "
          "por la limitaci\u00f3n de la herramienta: es redundancia de equipo dentro del rack del "
          "MDF, y tiene su justificaci\u00f3n propia en `07_STP_RSTP.md`.", ""]
    return guardar("00_INVENTARIO%s.md" % SUFIJO, L)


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
         "El gateway de cada VLAN es la subinterfaz `Gi0/0.<id>` del `R1-INTERVLAN` (consigna 6). "
         "Es la misma direccion que en AE1 tenia la SVI del core, asi que ningun equipo final "
         "cambio de IP ni de gateway.", "",
         "| VLAN | Nombre | Subnet | Gateway (R1-INTERVLAN) | DHCP | Observacion |",
         "|---|---|---|---|---|---|"]
    for v in [10, 11, 20, 30, 40, 50, 99]:
        n, red, pref, gw, dhcp = VLAN[v]
        L.append("| %d | %s | %s/%d | %s | %s | %s |"
                 % (v, acc(n), red, pref, gw, "sí (pool .100-.199)" if dhcp else "no (estáticos)",
                    OBS_VLAN[v]))
    return L + [""]


def tabla_trunks() -> list[str]:
    L = ["### Matriz de trunks (que VLAN viaja por cada uplink de backbone)", "",
         "Consignas 2 y 5. La columna de rol es la que RSTP tiene que dar en `show spanning-tree`.",
         "",
         "| Switch | Puerto | Extremo remoto | Ducto | Longitud | VLANs permitidas | Rol RSTP |",
         "|---|---|---|---|---|---|---|"]
    for sw in SWITCHES:
        for (pi, pc, ducto, dist, red, clase) in uplinks_de(sw):
            if clase == "interno" and sw["banco"] > 1:
                continue
            largo = ("%d m" % dist) if clase == "backbone" else "in-rack"
            etq = ANILLO_NF[sw["edificio"]["clave"]] if (red and clase == "inrack") else (
                (ducto + "-R") if (red and ducto) else (ducto or "in-rack"))
            rol = ("**alternate (bloqueado)**, cost %d" % COSTO_ALT) if red else "root port"
            L.append("| `%s` | %s | %s | %s | %s | %s | %s |"
                     % (sw["nombre"], pi, pc if clase == "interno" else "core " + pc, etq, largo,
                        ", ".join(map(str, sw["edificio"]["trunks"])), rol))
    L.append("| `SW-CORE-MDF` | `Gi0/2` | `R1-INTERVLAN Gi0/0` | NF-01 | 1 m | %s | "
             "designated (enlace \u00fanico, no hay loop) |"
             % ", ".join(map(str, VLAN_TRUNK_ROUTER)))
    return L + ["", "Native VLAN %d en todos los enlaces, excluida de la lista de VLANs permitidas "
                    "de cada trunk. La \u00faltima fila es la de la consigna 6: por ese trunk "
                    "suben las 7 VLANs al router." % NATIVE, ""]


def gen_tabla_puertos_md() -> Path:
    L = ["# Tabla de puertos y VLAN - AE2 Papel Misionero", "",
         "Generado por `tools/generar_kit_ae2.py` desde las Tablas II, IV y VII del informe. "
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
    return guardar("06_TABLA_PUERTOS%s.md" % SUFIJO, L)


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
        "<title>Tabla de puertos y VLAN - AE2 Papel Misionero</title><style>",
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
        "<h1>Tabla de puertos, VLANs y trunks &mdash; AE2 &laquo;Papel Misionero&raquo;</h1>",
        "<p class='sub'>Diseño de Red de Datos y Cableado Estructurado · "
        "Ingeniería en Sistemas · Universidad de la Cuenca del Plata · generado desde las "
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
    return guardar("06_TABLA_PUERTOS%s.html" % SUFIJO, L)



# ==================================================== 06_TABLA_PUERTOS.pdf
def gen_tabla_puertos_pdf() -> Path:
    """Tabla de puertos en PDF apaisado, generada con el módulo propio pdf_min."""
    d = PDF("Tabla de puertos y VLAN - AE2 Papel Misionero")
    pie = ("AE2 \u00abPapel Misionero\u00bb \u00b7 Red de Datos y Cableado Estructurado "
           " \u00b7 UCP")
    d.nueva_pagina()
    d.pie(pie, 1, 1)

    d.titulo("Tabla de puertos, VLANs y trunks \u2014 AE2 \u00abPapel Misionero\u00bb", 18)
    d.bajada("AE2 \u00abPapel Misionero\u00bb - Diseño de Red de Datos y Cableado Estructurado - "
             "Ingeniería en Sistemas - Universidad de la Cuenca del Plata (UCP). "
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

    d.guardar(str(BASE / ("06_TABLA_PUERTOS%s.pdf" % SUFIJO)))
    return BASE / ("06_TABLA_PUERTOS%s.pdf" % SUFIJO)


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
    MDF = (660, 120, 480, 500)      # x, y, ancho, alto
    COL = 1300                      # columna de IDF
    FAN = (1120, 240)               # punto de salida del backbone desde el core
    FAN_Y = 296                     # borde inferior del core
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
                "\u00b7 AE2: router de inter-VLAN y 4 enlaces redundantes con RSTP"
                % TOTAL_PUERTOS, 15, PAL["suave"], fam=SANS)
    linea(40, 98, 1600, 98, PAL["borde_switch"], 2.5)

    # ------------------------------------------- borde: carrier / router / firewall
    caja(40, 152, 176, 60, "ISP / CARRIER A", ["203.0.113.1/29", "ruta 1 (principal)"],
         PAL["router"], PAL["borde_router"])
    caja(40, 244, 176, 60, "ISP / CARRIER B", ["198.51.100.1/29", "ruta 2 (separada)"],
         PAL["router"], PAL["borde_router"])
    caja(256, 196, 176, 60, "R1-EDGE", ["Cisco 2911", "NAT overload"],
         PAL["router"], PAL["borde_router"])
    caja(462, 196, 158, 60, "ASA5505", ["firewall perimetral", "inside / outside"],
         PAL["fire"], PAL["borde_fire"])
    linea(216, 182, 256, 218, PAL["cobre"])
    linea(216, 274, 256, 234, PAL["cobre"])
    linea(432, 226, 462, 226, PAL["cobre"])
    etiqueta(236, 190, "ISP-1", size=9.5)
    etiqueta(236, 284, "ISP-2", size=9.5)
    etiqueta(447, 216, "G0/0", size=9.5)

    # --------------------------------------------------------------- recuadro MDF
    add('<rect x="%d" y="%d" width="%d" height="%d" rx="10" fill="%s" stroke="%s" '
        'stroke-width="2" stroke-dasharray="9 5"/>' % (MDF[0], MDF[1], MDF[2], MDF[3],
                                                        PAL["mdf"], PAL["borde_switch"]))
    txt(678, 148, "MDF \u2014 Centro de C\u00f3mputo Principal (Administraci\u00f3n)", 15,
        PAL["borde_switch"], "bold", fam=SANS)
    txt(678, 166, "Rack de piso 42U \u00b7 ODF + patch panel 48p", 10.5, PAL["suave"])

    # router de interconexion inter-VLAN (consigna 6): dentro del rack 42U
    caja(668, 186, 220, 84, "R1-INTERVLAN",
         ["Cisco 2911 \u00b7 router-on-a-stick", "7 subinterfaz dot1Q en Gi0/0",
          "gateway + DHCP de las 7 VLANs"],
         PAL["router"], PAL["borde_router"], 12.5)
    linea(620, 226, 668, 226, PAL["cobre"], 3)
    etiqueta(644, 216, "G0/1", size=9.5)
    linea(888, 231, 900, 240, PAL["cobre"], 3.4)
    parrafo(668, 288, "Trunk Gi0/2 con las 7 VLANs: es el enlace de la consigna 6.", 220, 10)

    # core: al borde derecho del MDF, para dejar libre el corredor del backbone
    caja(900, 200, 220, 96, "SW-CORE-MDF",
         ["3560-24PS PoE+ \u00b7 L2 PURO", "sin ip routing (consigna 6)",
          "raiz RSTP de la red", "gestion %s" % MGMT_CORE],
         PAL["switch"], PAL["borde_switch"], 12.5)

    # servidores en columna izquierda, con bus de datos
    for j2, (dev, ip2, srv) in enumerate([("SRV-ARCHIVOS", DNS1, "FTP / HTTP + DNS"),
                                          ("SRV-CORREO", DNS2, "SMTP / POP3"),
                                          ("CALL-AGENT", CALL_AGENT, "central IP emulada")]):
        caja(680, 320 + j2 * 80, 170, 64, dev, [ip2, srv],
             PAL["servidor"], PAL["borde_serv"], 12.5)
    linea(960, 296, 960, 306, PAL["cobre"], 1.8)
    linea(960, 306, 860, 306, PAL["cobre"], 1.8)
    linea(860, 306, 860, 512, PAL["cobre"], 1.8)
    for j2 in range(3):
        linea(860, 352 + j2 * 80, 850, 352 + j2 * 80, PAL["cobre"], 1.8)

    # bancos del edificio de Administracion
    adm = [s for s in SWITCHES if s["edificio"]["clave"] == "ADM"]
    for k, sw in enumerate(adm):
        y0 = 300 + k * 84
        if sw["banco"] == 1:
            up = "Gi0/1 \u2192 core Gi0/1 (in-rack) \u00b7 Gi0/2 \u2192 %s" % adm[1]["nombre"]
        else:
            up = "Gi0/1 \u2190 %s Gi0/2 \u00b7 Gi0/2 \u2192 core (respaldo)" % adm[0]["nombre"]
        caja(900, y0, 220, 76, sw["nombre"],
             ["3560-24PS PoE+ \u00b7 %d puertos" % len(sw["puertos"]), up],
             PAL["switch"], PAL["borde_switch"], 12.5)
    linea(1010, 296, 1010, 300, PAL["cobre"], 3)
    linea(1010, 376, 1010, 384, PAL["cobre"], 3)
    # AE2 (consigna 2): el banco B cierra el anillo del MDF con un uplink propio
    linea(1130, 296, 1130, 422, PAL["cobre"], 2.2, "7 5")
    linea(1130, 422, 1120, 422, PAL["cobre"], 2.2, "7 5")

    parrafo(678, 566, "VLAN 99: servidores, central IP y gesti\u00f3n de los 10 switches. "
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
            up = "  ".join("%s \u2192 %s%s" % (pi, pc, " (respaldo)" if red else "")
                           for (pi, pc, _, _, red, cl) in sw["uplinks"] if cl == "backbone")
        else:
            up = "%s \u2190 %s \u00b7 %s \u2192 core (respaldo)" % (
                sw["uplinks_internos"][0][:2] + (sw["uplinks"][0][0],))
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
            if clase == "interno":
                continue          # el troncal entre bancos ya se dibuja aparte
            y2 = yy + 42
            if red:
                # enlace de respaldo: borde este del predio y entrada por el lado opuesto
                fibra = ducto is not None
                add('<path d="M %d 220 L 1585 220 L 1585 %d L %d %d" fill="none" stroke="%s" '
                    'stroke-width="2.6" stroke-dasharray="9 5"/>'
                    % (FAN[0], y2 - 20, COL + 250, y2 - 20,
                       PAL["fibra"] if fibra else PAL["cobre"]))
                etiqueta(1580, y2 - 12,
                         ("%s-R" % ducto) if fibra else ANILLO_NF[sw["edificio"]["clave"]],
                         PAL["fibra"] if fibra else PAL["cobre"], 9.5, "middle", "bold")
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
    linea(64, yv, 114, yv, PAL["cobre"], 2.8, "9 5")
    txt(126, yv + 4, "enlace de respaldo: RSTP lo bloquea y conmuta si se corta el principal", 11)
    yv += 24
    linea(64, yv, 114, yv, PAL["cobre"], 2.8)
    txt(126, yv + 4, "cableado horizontal: UTP Cat6A, 90 m + 10 m de patch cord (TIA-568)", 11)
    yv += 30
    txt(64, yv, "Dotaci\u00f3n: 41 PCs \u00b7 39 tel\u00e9fonos IP \u00b7 33 c\u00e1maras IP \u00b7 "
        "14 AP \u00b7 8 impresoras", 11, PAL["tinta"], "bold")
    parrafo(64, yv + 19, "PoE+ en tel\u00e9fonos, c\u00e1maras y AP; power inline never en "
            "los puertos de datos de PC e impresoras.", 556, 11)

    # ---------------------------------------------------------- nota redundancia
    add('<rect x="40" y="734" width="600" height="186" rx="10" fill="#fff7f5" stroke="%s" '
        'stroke-width="1.6"/>' % PAL["fibra"])
    txt(62, 760, "Redundancia f\u00edsica y l\u00f3gica (consigna 2)", 14, PAL["fibra"], "bold",
        fam=SANS)
    yr = parrafo(62, 782, "\u00b7 4 enlaces de respaldo, todos en alternate con "
               "spanning-tree cost 40000 y conmutaci\u00f3n por RSTP:", 560, 11, PAL["tinta"], 17)
    for t in ["D-06  Guardias de Seguridad \u2014 fibra, 80 m, traza separada (de AE1)",
              "D-09  B\u00e1sculas \u2014 fibra, 165 m, traza separada (nuevo de AE2)",
              "NF-03  SW-ADM-B \u2194 core \u2014 anillo 1, in-rack (nuevo de AE2)",
              "NF-04  SW-PROD-B \u2194 core \u2014 anillo 2, in-rack (nuevo de AE2)"]:
        yr = parrafo(62, yr, t, 560, 10.5, PAL["suave"], 15)
    parrafo(62, yr + 4, "Los enlaces punteados entran por el borde este del predio: es la traza "
            "f\u00edsicamente separada que garantiza que no se rompan juntos.", 560, 10.5,
            PAL["suave"], 15)

    # ------------------------------------------------------------------- pie
    txt(40, 962, "Fuente: Tablas I, II, IV, VI y VII de AE1_Redes_de_Datos.pdf \u00b7 "
                 "distancias del Plano General del Predio (Plano 01) \u00b7 ducto D-09 agregado "
                 "en AE2 \u00b7 modelable en Cisco Packet Tracer 9", 10.5, PAL["suave"])
    # identificación del trabajo: carrera, institución y quién lo entrega
    txt(40, 990, "Ingeniería en Sistemas \u00b7 Universidad de la Cuenca del Plata \u00b7 "
                 "Diseño de Red de Datos y Cableado Estructurado \u00b7 "
                 "Integrante: Lucio Amarilla", 11, PAL["suave"])
    linea(40, 976, 1600, 976, PAL["borde_switch"], 1.5)
    add('</g>')
    add('</svg>')
    return guardar("12_DIAGRAMA_TOPOLOGIA%s.svg" % SUFIJO, S)


# ==================================================== 00_TUTORIAL_MAESTRO.md
# El tutorial maestro: un solo documento para armar toda la topologia, de cero
# a prueba, sin tener que abrir los demas. Las 16 configuraciones van
# embebidas tal cual (se leen del disco), asi que el tutorial no puede quedar
# desincronizado con los archivos.
CONFIGS_MAESTRO = ["R1-INTERVLAN", "SW-CORE-MDF", "SW-ADM-A", "SW-ADM-B", "SW-ACPIO",
                   "SW-PROD-A", "SW-PROD-B", "SW-CALID", "SW-EMPAQ", "SW-RECEP",
                   "SW-GUARD", "SW-BASCU", "ASA5505", "R1-EDGE", "ISP-A", "ISP-B"]

CABLE_PT = {"cobre": "cobre directo (Copper Straight-Through)"}

# Las 24 conexiones de red del proyecto, en el orden en que conviene cablearlas.
CABLES_RED = [
    # 9 del MDF (rack 42U)
    "NF-00", "NF-00B1", "NF-00B2", "NF-01", "NF-01B", "NF-02",
    "NF-SRV-ARCHIVOS", "NF-SRV-CORREO", "NF-CALL-AGENT",
    # 9 del backbone de campo
    "D-01", "D-02", "D-03", "D-04", "D-05", "D-06-R", "D-07", "D-08", "D-09-R",
    # 2 uplinks de respaldo que cierran los anillos
    "NF-03", "NF-04",
    # 4 de los carriers
    "ISP-1", "ISP-2", "ISP-1T", "ISP-2T",
]
# Minutos estimados de cada paso, en el mismo orden en que se escriben los titulos.
# Se usan para la portada y para verificar que los titulos no queden desfasados.
TIEMPOS_MIN = [("Paso 0", 10), ("Paso 1", 30), ("Paso 2", 25), ("Paso 3", 60), ("Paso 4", 25),
               ("Paso 5", 25), ("Paso 6", 50), ("Paso 7", 20), ("Paso 8", 45), ("Paso 9", 45),
               ("Paso 10", 20), ("Paso 11", 40), ("Paso 12", 15)]

GRUPOS_RED = [
    ("MDF", ["NF-00", "NF-00B1", "NF-00B2", "NF-01", "NF-01B", "NF-02",
             "NF-SRV-ARCHIVOS", "NF-SRV-CORREO", "NF-CALL-AGENT"]),
    ("backbone de campo", ["D-01", "D-02", "D-03", "D-04", "D-05", "D-06-R",
                           "D-07", "D-08", "D-09-R"]),
    ("uplinks de respaldo in-rack", ["NF-03", "NF-04"]),
    ("carriers", ["ISP-1", "ISP-2", "ISP-1T", "ISP-2T"]),
]


def cfg_maestro(nombre: str) -> list[str]:
    """El archivo de configuracion tal cual, para pegar, indentado en un bloque."""
    ruta = BASE / "configs" / ("%s.txt" % nombre)
    L = ["```"]
    L += [("  " + l).rstrip() for l in ruta.read_text(encoding="utf-8").splitlines()]
    L += ["```", ""]
    return L


def gen_tutorial_maestro() -> Path:
    L: list[str] = []
    add = L.append

    # ------------------------------------------------------------- encabezado
    add("# 00 — Tutorial maestro: la topología AE2 completa, de cero a prueba")
    add("")
    add("**Este documento alcanza por sí solo.** Tiene los 19 equipos de red, las 159 conexiones,")
    add("las 16 configuraciones de CLI completas, las 6 consignas resueltas y todos los comandos")
    add("de verificación con la salida esperada. No necesitás abrir ningún otro archivo para")
    add("armar la topología: sólo tenés que copiar y pegar los bloques de configuración.")
    add("")
    add("Generado por `tools/generar_kit_ae2.py`. Los textos son fijos, pero **todas las")
    add("tablas y las 16 configuraciones se leen del mismo modelo de datos que el resto del")
    add("kit**, así que este tutorial no puede quedar viejo: si el modelo cambia, cambia con él.")
    add("")
    add("| | |")
    add("|---|---|")
    add("| Versión de Packet Tracer | 9.0.0 (o superior, siguiendo `14_ADAPTADOR_PT9.md`) |")
    total_min = sum(m for _, m in TIEMPOS_MIN)
    add("| Tiempo total estimado | **%d h %02d** de trabajo, en %d pasos |"
        % (total_min // 60, total_min % 60, len(TIEMPOS_MIN)))
    add("| Verificación obligatoria | después de cada paso. Si un paso no da lo esperado, **no avances** |")
    add("| Credenciales | `enable` = `PapelMisionero2026` · SSH `netadmin` / `N3t4dm1n` |")
    add("| Al terminar | guardá como `PapelMisionero_AE2.pkt` |")
    add("")
    add("---")
    add("")

    # ------------------------------------------------------------ cómo usarlo
    add("## Cómo usar este documento")
    add("")
    add("1. **Tené Packet Tracer abierto a un lado** y este documento en el otro. Son dos")
    add("   ventanas y nada más.")
    add("2. Los 13 pasos están en orden. **Cada uno termina con una verificación** escrita en")
    add("   negrita: es el punto donde tenés que mirar la pantalla antes de seguir.")
    add("3. Los bloques de configuración se copian enteros. El archivo ya empieza con")
    add("   `configure terminal` y termina con `end`, así que **no hay que tipear nada antes de")
    add("   pegar**: abrí la CLI, pegá, y esperá.")
    add("4. Si al pegar una configuración larga PT se come caracteres, **no sigas**: recargá")
    add("   el equipo y pegá de nuevo en bloques más chicos, cortando siempre en una línea `!`,")
    add("   que es donde PT no parte comandos.")
    add("5. Al final de cada verificación, anotá la hora. Los tiempos de convergencia de la")
    add("   consigna 2 se miden contra reloj, y sin anotarlos no hay evidencia.")
    add("")

    # ================================================================ PASO 0
    add("---")
    add("")
    add("## Paso 0 — Preparación (10 min)")
    add("")
    add("**0.1 — Versión y modelos.** *Help → About*. Debe decir `9.0.0`.")
    add("")
    add("Si tu versión es otra, andá a `14_ADAPTADOR_PT9.md` y seguí el paso 3 de ese documento:")
    add("es un `show ip interface brief` en un switch y un router de prueba, dos minutos, y te")
    add("decide si hay que adaptar algo. **Con los modelos de este tutorial no hay que adaptar")
    add("nada.**")
    add("")
    add("**0.2 — Archivo de trabajo.** *File → New*, nombre `PapelMisionero_AE2.pkt`.")
    add("")
    add("**0.3 — Ventana de Packet Tracer.** Packet Tracer no permite ver el catálogo de la")
    add("terminal CLI y la de Physical Workspace al mismo tiempo en pantallas chicas. Si tenés")
    add("una sola pantalla, hacé el *File → Save As* seguido de cada equipo: el respaldo de")
    add("archivo es de segundos y te salva si PT se cae a mitad de camino.")
    add("")
    add("**0.4 — Ocultar lo que no usás.** *Options → Preferences* → deseleccioná *Show* →")
    add("*Network Device Labels* y *End Device Labels*. Con la pantalla llena de 137 equipos,")
    add("las etiquetas por defecto tapan los puertos y terminás haciendo zoom permanente.")
    add("Sacarlas ahora te ahorra veinte minutos después.")
    add("")
    add("**0.5 — Anotá esto en un papel**, te va a servir todo el día:")
    add("")
    add("| Dato | Valor |")
    add("|---|---|")
    add("| `enable` (todos los equipos) | `PapelMisionero2026` |")
    add("| usuario SSH | `netadmin` / `N3t4dm1n` |")
    add("| gateway de las 7 VLANs | `10.10.10.1` … `10.10.99.1` (los tiene el router) |")
    add("| IP de gestión del core | `10.10.99.2` |")
    add("| red de los carriers | `203.0.113.0/29` y `198.51.100.0/29` |")
    add("")

    # ================================================================ PASO 1
    add("---")
    add("")
    add("## Paso 1 — Los 19 equipos de red (30 min)")
    add("")
    add("Arrastrá de la paleta, en este orden, y renombrá con *Display Name*. El nombre tiene")
    add("que ser exacto, porque los comandos de verificación y las descripciones de los puertos")
    add("lo usan para cruzarlos.")
    add("")
    add("| # | Nombre | Modelo en PT | Menú | Posición sugerida |")
    add("|---|---|---|---|---|")
    n = 0
    posiciones = {
        "ISP-A": "(80, 120)", "ISP-B": "(80, 220)", "R1-EDGE": "(240, 170)",
        "R1-INTERVLAN": "(240, 330)", "ASA5505": "(420, 330)", "SW-CORE-MDF": "(700, 100)",
        "SW-ADM-A": "(700, 230)", "SW-ADM-B": "(700, 330)", "SW-PROD-A": "(1050, 100)",
        "SW-PROD-B": "(1050, 200)", "SW-ACPIO": "(1400, 40)", "SW-CALID": "(1400, 150)",
        "SW-EMPAQ": "(1400, 260)", "SW-GUARD": "(1400, 370)", "SW-RECEP": "(1400, 480)",
        "SW-BASCU": "(1400, 590)", "SRV-ARCHIVOS": "(880, 450)", "SRV-CORREO": "(880, 520)",
        "CALL-AGENT": "(880, 590)",
    }
    for eq in RED_BORDE:
        n += 1
        menu = "Network Devices → Routers" if eq["modelo"] == "Router-PT" else (
            "Network Devices → Routers" if "2911" in eq["modelo"] else "Security → Firewalls")
        add("| %d | `%s` | %s | %s | %s |" % (n, eq["dev"], eq["modelo"], menu,
                                             posiciones.get(eq["dev"], "-")))
    n += 1
    add("| %d | `SW-CORE-MDF` | Cisco 3560-24PS | Network Devices → Switches | %s |"
        % (n, posiciones["SW-CORE-MDF"]))
    for sw in SWITCHES:
        n += 1
        add("| %d | `%s` | Cisco 3560-24PS | Network Devices → Switches | %s |"
            % (n, sw["nombre"], posiciones.get(sw["nombre"], "-")))
    for eq in MDF_EQUIPOS:
        n += 1
        add("| %d | `%s` | %s | End Devices | %s |"
            % (n, eq["dev"], eq["modelo"], posiciones.get(eq["dev"], "-")))
    add("")
    add("**Verificación:** el panel de la izquierda tiene que mostrar 19 equipos de red, y ninguno")
    add("con el nombre por defecto (`Router`, `Switch-PT`, `PC`, `Server`, `ASA`). Si ves un")
    add("`Switch-PT` o un `2960-24TT` donde debía ir un `3560-24PS`, cambialo ahora: el")
    add("`2960-24TT` no tiene PoE y los 33 teléfonos, 33 cámaras y 14 AP se quedan sin")
    add("alimentación.")
    add("")

    # ================================================================ PASO 2
    add("---")
    add("")
    add("## Paso 2 — Cablear la red: 24 conexiones (25 min)")
    add("")
    add("Todas con **cobre directo** (en la paleta de conexiones: *Copper Straight-Through*).")
    add("Los cables `D-*` son fibra en la instalación real y se modelan en cobre por la")
    add("limitación de PT; la `description` de cada interfaz declara el medio real.")
    add("")
    add("Cizá en este orden: primero el MDF, después el backbone de campo, después los uplinks")
    add("de respaldo y por último los carriers. Es el orden en que cada grupo se puede verificar")
    add("por separado, sin tener que volver atrás.")
    add("")
    # Las 24 conexiones de red, agrupadas en 9 + 9 + 2 + 4 = 24. Se agrupan por etiqueta
    # y no por filtro, para que ningun cable quede fuera de la tabla.
    cables_red = [c for c in modelo_cables() if c[0] in CABLES_RED]
    ETIQUETAS_RED = set(CABLES_RED)
    cables_red.sort(key=lambda c: CABLES_RED.index(c[0]))
    def tabla_red(etiquetas: list[str], con_ducto: bool) -> list[str]:
        por_etq = {c[0]: c for c in cables_red}
        filas = []
        for i, etq in enumerate(etiquetas, start=1):
            c = por_etq[etq]
            nombre_ducto = etq[:-2] if etq.endswith("-R") else etq
            ducto = ("%s · %s" % (nombre_ducto, c[7])) if con_ducto and c[7] != "-" else c[7]
            filas.append("| %d | `%s` | `%s` | %s | `%s` | %s | %s |"
                         % (i, etq, c[1], c[2], c[3], c[4], ducto))
        return filas

    def tabla_red_paso(titulo: str, intro: list[str], etiquetas: list[str],
                       con_ducto: bool = False) -> None:
        add(titulo)
        add("")
        for l in intro:
            add(l)
        add("")
        add("| # | Cable | Desde | Puerto | Hasta | Puerto | Ducto / medio |")
        add("|---|---|---|---|---|---|---|")
        for f in tabla_red(etiquetas, con_ducto):
            add(f)
        add("")

    tabla_red_paso(
        "### 2.1 — El MDF: 9 conexiones (las primeras, y las que hay que hacer primero)",
        ["Son las 9 conexiones dentro del rack 42U. Van todas con **cobre directo**. Los tres",
         "servidores y el Call Agent también cuelgan del core, en access de la VLAN 99."],
        GRUPOS_RED[0][1])
    add("**Ojo con `NF-01`.** Va del `Gi0/2` del **core** al `Gi0/0` del **router**. No va al")
    add("firewall, y no es el `Fa0/9` de AE1: ese puerto queda libre y reservado. El firewall se")
    add("conecta al router con `NF-01B`, y su `Gig0/0` (outside) sigue yendo al `R1-EDGE` con")
    add("`NF-02`, igual que en AE1.")
    add("")
    add("**Verificación:** en el core, `show cdp neighbors` tiene que mostrar 5 vecinos:")
    add("`SW-ADM-A`, `R1-INTERVLAN`, `SRV-ARCHIVOS`, `SRV-CORREO`, `CALL-AGENT`. Si no aparece")
    add("`R1-INTERVLAN`, el cable del router está mal.")
    add("")
    tabla_red_paso(
        "### 2.2 — El backbone de campo: 9 ductos de fibra",
        ["Los 9 enlaces que salen del core hacia los edificios. Se cablean con **cobre directo**",
         "porque Packet Tracer no tiene módulos de fibra para el 3560-24PS, pero el medio real es",
         "fibra óptica y queda declarado en la `description` de las dos interfaces de cada",
         "enlace. Para verlos en fibra de verdad: `14_ADAPTADOR_PT9.md` §6."],
        GRUPOS_RED[1][1], con_ducto=True)
    add("`D-06-R` y `D-09-R` son los **dos enlaces de respaldo de campo**: el de Guardias, que")
    add("venía de AE1, y el de Básculas, que es nuevo en AE2. Son los que cierran el par con `D-05`")
    add("y `D-08` respectivamente, y RSTP los deja bloqueados.")
    add("")
    tabla_red_paso(
        "### 2.3 — Los 2 uplinks de respaldo que cierran los anillos",
        ["Estas dos conexiones son las que hacen que Administración y Producción tengan",
         "**redundancia de equipo**: si el banco A del switch se apaga, el banco B sigue",
         "conectado al core por su propio cable. Son enlaces in-rack, a menos de un metro del",
         "core, así que no suman ni un metro de fibra de campo ni un ítem de la planilla de",
         "materiales."],
        GRUPOS_RED[2][1])
    add("Si te olvidás de alguno, la red funciona igual pero no hay anillo, y el paso 11 te lo")
    add("avisa: van a aparecer 3 alternate en vez de 4.")
    add("")
    tabla_red_paso(
        "### 2.4 — Los 2 carriers y sus 2 hosts de prueba",
        ["La salida a Internet tiene doble acometida por rutas separadas, y en AE2 no cambia."],
        GRUPOS_RED[3][1])
    add("**Verificación del backbone:** en el core, `show cdp neighbors` tiene que dar **13")
    add("vecinos de red**: los 12 uplinks de switch más el `R1-INTERVLAN`. Con los 3 servidores")
    add("son 16 en total.")
    add("")
    add("`SW-GUARD` y `SW-BASCU` tienen que aparecer **dos veces** cada uno, en puertos")
    add("distintos: son los pares redundantes. Si no aparecen duplicados, falta un cable de")
    add("respaldo.")
    add("")

    # ================================================================ PASO 3
    add("---")
    add("")
    add("## Paso 3 — Cablear los 135 equipos finales (60 min)")
    add("")
    add("Es la parte más mecánica, y por eso conviene un orden fijo. El detalle puerto por puerto")
    add("está en el **Anexo A.2**; acá va el procedimiento y un ejemplo completo para que el patrón")
    add("quede claro.")
    add("")
    add("**Reglas de cableado:**")
    add("")
    add("- Un equipo por puerto. No hay dos equipos en un mismo puerto del switch.")
    add("- **Patch de red:** `FastEthernet0` para PC, teléfonos 7960, impresoras y cámaras.")
    add("  Para el `AccessPoint-PT` es `Port0`.")
    add("- **Orden dentro de cada switch:** primero todas las PC, después los teléfonos, luego")
    add("  impresoras, cámaras y por último los AP. Es el orden con que están numerados los")
    add("  puertos, y por eso los números de etiqueta salen correlativos.")
    add("- **Nombre en Packet Tracer:** el `Display Name` tiene que ser el del Anexo A.2, sin")
    add("  diferencias. En la defensa se cruzan con la tabla de puertos.")
    add("")
    add("**Ejemplo: `SW-ADM-A`, los primeros 6 puertos.**")
    add("")
    add("| Puerto | VLAN | Tipo | Nombre del equipo | Patch de red |")
    add("|---|---|---|---|---|")
    ejemplo = [f for f in SW["SW-ADM-A"]["puertos"]][:6]
    for f in ejemplo:
        add("| `%s` | %d (%s) | %s | `%s` | FastEthernet0 |"
            % (f["puerto"], f["vlan"], vname(f["vlan"]), f["tipo"], f["nombre"]))
    add("")
    add("`SW-ADM-A` tiene 18 PC (puertos 1 a 18) y después 6 teléfonos (puertos 19 a 24).")
    add("`SW-ADM-B` sigue igual: 14 teléfonos, 3 impresoras, 4 cámaras y 3 AP.")
    add("")
    add("**Reparto por edificio**, para saber cuánto cablear antes de empezar:")
    add("")
    add("| Switch | Puertos | PC | Tel | Impr | Cam | AP | Patchera |")
    add("|---|---|---|---|---|---|---|---|")
    for sw in SWITCHES:
        c = {t: sum(1 for f in sw["puertos"] if f["tipo"] == t)
             for t in ("PC", "TEL", "IMPR", "CAM", "AP")}
        add("| `%s` | %d | %d | %d | %d | %d | %d | `%s` |"
            % (sw["nombre"], len(sw["puertos"]), c["PC"], c["TEL"], c["IMPR"], c["CAM"],
               c["AP"], campos_etiqueta(sw["puertos"][0])["patchera"]))
    tot = {t: sum(1 for f in PUERTOS if f["tipo"] == t) for t in ("PC", "TEL", "IMPR", "CAM", "AP")}
    add("| **TOTAL** | **%d** | **%d** | **%d** | **%d** | **%d** | **%d** | 10 patcheras |"
        % (TOTAL_PUERTOS, tot["PC"], tot["TEL"], tot["IMPR"], tot["CAM"], tot["AP"]))
    add("")
    add("**Verificación:** en cada switch, `show interfaces status` tiene que mostrar los")
    add("%d puertos con equipo conectado. Y el total entre los 10 switches tiene que dar"
        % TOTAL_PUERTOS)
    add("%d. Es el número que más cuesta creer de entrada, así que contálo: son 41 PC, 39"
        % TOTAL_PUERTOS)
    add("teléfonos, 8 impresoras, 33 cámaras y 14 AP.")
    add("")

    # ================================================================ PASO 4
    add("---")
    add("")
    add("## Paso 4 — El router de interconexión (consigna 6) (25 min)")
    add("")
    add("**Este es el equipo que hace la consigna 6, y el que hay que configurar primero.** Si lo")
    add("configurás más tarde, ningún paso intermedio funciona: sin él, ninguna VLAN tiene")
    add("gateway y no hay ruteo inter-VLAN que probar.")
    add("")
    add("Clic derecho en `R1-INTERVLAN` → **CLI** → pegá el bloque entero:")
    add("")
    L += cfg_maestro("R1-INTERVLAN")
    add("Después de pegar, escribí a mano:")
    add("")
    add("```")
    add("copy running-config startup-config")
    add("```")
    add("y dos veces Enter (una para confirmar el destino, otra para confirmar el nombre).")
    add("")
    add("### Qué hace este bloque, en 4 puntos")
    add("")
    add("1. **`Gi0/0` queda sin IP y en trunk.** Es la interfaz física hacia el core, y su trabajo")
    add("   es sólo transportar el 802.1Q. Las IPs viven en las subinterfaz.")
    add("2. **7 subinterfaz, una por VLAN.** El número de la subinterfaz es el número de la VLAN")
    add("   (`encapsulation dot1Q 10` en `Gi0/0.10`), y la dirección es la que en AE1 tenía la SVI")
    add("   del core. Por eso los 135 equipos finales no cambian ni una IP.")
    add("3. **4 pools de DHCP** (`V10`, `V11`, `V20`, `V40`), con `option 129` en el de la VLAN")
    add("   40, que es lo que hace que los teléfonos se registren solos contra la central.")
    add("4. **`Gi0/1` hacia el firewall** (172.16.0.0/30) y **una sola ruta por defecto** hacia el")
    add("   172.16.1.1. No hay ninguna ruta estática a las VLANs: son redes directamente")
    add("   conectadas a las subinterfaz. Ese es el beneficio de haber movido el gateway acá.")
    add("")
    add("**Verificación 1 — las interfaces:**")
    add("")
    add("```")
    add("   R1-INTERVLAN# show ip interface brief")
    add("```")
    add("")
    add("`Gi0/0` tiene que salir **`unassigned`**. Si tiene dirección, el diseño está mal: la física")
    add("que sube al core no lleva IP. Y las 7 subinterfaz tienen que estar `up/up`.")
    add("")
    add("**Verificación 2 — los gateways:**")
    add("")
    add("```")
    add("   R1-INTERVLAN# ping 10.10.10.1")
    add("   R1-INTERVLAN# ping 10.10.11.1")
    add("   R1-INTERVLAN# ping 10.10.20.1")
    add("   R1-INTERVLAN# ping 10.10.30.1")
    add("   R1-INTERVLAN# ping 10.10.40.1")
    add("   R1-INTERVLAN# ping 10.10.50.1")
    add("   R1-INTERVLAN# ping 10.10.99.1")
    add("```")
    add("")
    add("Los 7 tienen que responder. **Si alguno queda `down` en vez de `up/up`, no es problema del")
    add("router**: es que el `SW-CORE-MDF` todavía no tiene cargada esa VLAN en el trunk `Gi0/2`,")
    add("y eso se arregla en el paso 5. Anotá cuáles fallan y seguí.")
    add("")
    add("**Verificación 3 — las rutas:**")
    add("")
    add("```")
    add("   R1-INTERVLAN# show ip route")
    add("```")
    add("")
    add("9 rutas `C` (las 7 VLANs y los dos `/30`) y un `S*` con `0.0.0.0/0 → 172.16.1.1`.")
    add("**Si aparece alguna ruta estática hacia una VLAN, hay un error de configuración.**")
    add("")

    # ================================================================ PASO 5
    add("---")
    add("")
    add("## Paso 5 — El switch core, como conmutador de capa 2 puro (25 min)")
    add("")
    add("Clic derecho en `SW-CORE-MDF` → **CLI** → pegá el bloque entero:")
    add("")
    L += cfg_maestro("SW-CORE-MDF")
    add("**Qué cambió respecto de AE1, y es lo que hay que comprobar después de pegar:**")
    add("")
    add("| | Tiene que estar | No tiene que estar |")
    add("|---|---|---|")
    add("| Ruteo | `no ip routing` | `ip routing` |")
    add("| SVI de datos | — | `interface Vlan10` … `interface Vlan50` |")
    add("| SVI de gestión | `Vlan99` con `10.10.99.2` | `10.10.99.1` (esa quedó en el router) |")
    add("| Default-gateway | `ip default-gateway 10.10.99.1` | — |")
    add("| DHCP | — | `ip dhcp pool ...` (lo sirve el router) |")
    add("| Rutas estáticas | — | `ip route ...` |")
    add("| Trunk al router | `Gi0/2` con las 7 VLANs | — |")
    add("| Enlace al firewall | — | `Fa0/9` con el ASA (ahora va el router) |")
    add("")
    add("**Verificación 1 — el core tiene que ser L2:**")
    add("")
    add("```")
    add("   SW-CORE-MDF# show ip interface brief")
    add("```")
    add("")
    add("**Una sola línea de IP**: `Vlan99  10.10.99.2  up  up`. Si aparece `Vlan10`, `Vlan11` o")
    add("cualquier otra, quedó configuración de AE1.")
    add("")
    add("**Verificación 2 — el trunk del router:**")
    add("")
    add("```")
    add("   SW-CORE-MDF# show interfaces trunk")
    add("```")
    add("")
    add("La línea de `Gi0/2` tiene que decir `10,11,20,30,40,50,99`. **Es el único trunk de toda")
    add("la red que lleva las 7 VLANs**, y es el que hace funcionar la consigna 6. Si le falta")
    add("una, esa VLAN no tiene gateway y en el paso 4 va a seguir dando `down`.")
    add("")
    add("**Verificación 3 — el core es la raíz del spanning tree:**")
    add("")
    add("```")
    add("   SW-CORE-MDF# show spanning-tree vlan 10 | include This bridge")
    add("   This bridge is the root")
    add("```")
    add("")
    add("**Verificación 4 — el camino completo, que es la prueba de la consigna 6:**")
    add("")
    add("Ahora que el trunk está cargado, volvé al router y las 7 subinterfaz tienen que haber")
    add("subido a `up/up`. Después:")
    add("")
    add("```")
    add("   SW-CORE-MDF# ping 10.10.99.1")
    add("```")
    add("")
    add("Si no responde, al core le falta el `ip default-gateway 10.10.99.1`. **Es el error número")
    add("uno de AE2** y el más frecuente: el switch tiene su IP de gestión puesta y `up/up`, y sin")
    add(" embargo no contesta, porque sin default-gateway no sabe salir de su propia VLAN.")
    add("")

    # ================================================================ PASO 6
    add("---")
    add("")
    add("## Paso 6 — El switch piloto, y después los otros 9 (50 min)")
    add("")
    add("**Configurá uno solo primero y verificá en detalle antes de tocar los otros nueve.** Si")
    add("el piloto tiene un error, nueve configuraciones quedan con el mismo error y es más")
    add("difícil de encontrar. Por eso el piloto es `SW-ACPIO`, que es el IDF más completo.")
    add("")
    add("### 6.1 — `SW-ACPIO` (15 puertos, 5 tipos de equipo distintos)")
    add("")
    add("Clic derecho → **CLI** → pegá el bloque entero:")
    add("")
    L += cfg_maestro("SW-ACPIO")
    add("**Verificación del piloto, en detalle. Las cinco cosas tienen que dar bien:**")
    add("")
    add("```")
    add("   SW-ACPIO# show vlan brief")
    add("   SW-ACPIO# show interfaces trunk")
    add("   SW-ACPIO# show interfaces description")
    add("   SW-ACPIO# ping 10.10.99.1")
    add("   SW-ACPIO# ping 10.10.11.1")
    add("```")
    add("")
    add("| Comando | Lo que tiene que dar |")
    add("|---|---|")
    add("| `show vlan brief` | las VLANs 11, 30, 40, 50, 99 y 999. **Ni la 10 ni la 20**: son de Administración y de Producción |")
    add("| `show interfaces trunk` | un solo trunk, el `Gi0/1`, con `11,30,40,50,99`. **Sin la 999** en la lista |")
    add("| `show interfaces description` | cada puerto arranca con la etiqueta de la roseta entre corchetes: `[PM-ACO-1-001-D]` |")
    add("| `ping 10.10.99.1` | responde: el default-gateway está bien |")
    add("| `ping 10.10.11.1` | responde: el router tiene la subinterfaz de la VLAN 11 viva |")
    add("")
    add("### 6.2 — Los otros 9 switches")
    add("")
    add("Mismo procedimiento: **CLI → pegar el bloque entero.** El orden de pegado va del edificio")
    add("con más puertos al que menos, así los errores aparecen temprano:")
    add("")
    add("| # | Archivo a pegar | Puertos | Gestión | VLANs del edificio | Uplinks |")
    add("|---|---|---|---|---|---|")
    orden = ["SW-ADM-A", "SW-ADM-B", "SW-PROD-A", "SW-PROD-B", "SW-CALID",
             "SW-EMPAQ", "SW-RECEP", "SW-GUARD", "SW-BASCU"]
    for i, nombre in enumerate(orden, start=1):
        sw = SW[nombre]
        ups = []
        for (pi, pc, dc, di, red, cl) in uplinks_de(sw):
            ups.append("%s%s" % (pi, " (respaldo)" if red else ""))
        add("| %d | `%s.txt` | %d | `%s` | %s | %s |"
            % (i, nombre, len(sw["puertos"]), sw["mgmt"],
               ", ".join(map(str, sw["edificio"]["trunks"])), " + ".join(ups)))
    add("")
    add("Los cuatro que llevan uplink de respaldo son `SW-ADM-B`, `SW-PROD-B`, `SW-GUARD` y")
    add("`SW-BASCU`. Después de pegarlos, comprobá que su `Gi0/2` tiene `spanning-tree cost 40000`:")
    add("")
    add("```")
    add("   SW-BASCU# show running-config interface Gi0/2 | include cost")
    add("   spanning-tree cost 40000")
    add("```")
    add("")
    add("Ese 40000 es lo que hace que RSTP bloquee **siempre** ese enlace y no el otro. Con el")
    add("default de 1 Gb (20000) en los dos, la elección dependería del ID de bridge, que no es")
    add("predecible a simple vista. Con costos distintos, es determinista y se puede defender.")
    add("")
    add("**Verificación de los 10:**")
    add("")
    add("```")
    add("   SW-CORE-MDF# show spanning-tree inconsistentports")
    add("   SW-CORE-MDF# show spanning-tree | include Altn")
    add("   SW-ACPIO# show cdp neighbors")
    add("```")
    add("")
    add("| Comando | Esperado |")
    add("|---|---|")
    add("| `show spanning-tree inconsistentports` | **sin salida.** Cualquier línea es un error grave: el switch está descartando BPDU |")
    add("| `show spanning-tree \\| include Altn` | **exactamente 4** puertos en `Altn Blk`. Ni 3 ni 5 |")
    add("| `show cdp neighbors` en un switch de acceso | sólo `SW-CORE-MDF`: los switches no se ven entre sí, se ven a través del core |")
    add("")

    # ================================================================ PASO 7
    add("---")
    add("")
    add("## Paso 7 — Firewall, router de borde y carriers (20 min)")
    add("")
    add("### 7.1 — El `ASA5505`")
    add("")
    add("**Este archivo es distinto a los demás: ya empieza con `enable` y `configure terminal`,**")
    add("así que también se pega entero desde la CLI sin tipear nada antes. Terminá con")
    add("`write memory` en vez del `copy`, porque el ASA no acepta el `copy run start`.")
    add("")
    L += cfg_maestro("ASA5505")
    add("**Lo único que hay que mirar** es la numeración del `/30` con el router, porque se")
    add("invirtió respecto de AE1:")
    add("")
    add("| | Quién es el `.1` | Quién es el `.2` |")
    add("|---|---|---|")
    add("| **AE1** | `ASA5505 Gig0/1` (inside) | `SW-CORE-MDF Fa0/9` |")
    add("| **AE2** | **`R1-INTERVLAN Gi0/1`** | **`ASA5505 Gig0/1` (inside)** |")
    add("")
    add("Si lo dejás como en AE1, los dos tienen `172.16.0.1` en el mismo enlace y no sale nada.")
    add("")
    add("### 7.2 — El `R1-EDGE` y los dos carriers")
    add("")
    add("Estos tres archivos **no cambian respecto de AE1**: se pegan y listo.")
    add("")
    L += cfg_maestro("R1-EDGE")
    L += cfg_maestro("ISP-A")
    L += cfg_maestro("ISP-B")
    add("**Verificación — el camino completo de borde, sin necesidad de equipos finales:**")
    add("")
    add("```")
    add("   R1-INTERVLAN# ping 172.16.0.2      ! el firewall")
    add("   R1-INTERVLAN# ping 172.16.1.1      ! el outside del firewall")
    add("   R1-INTERVLAN# ping 203.0.113.1     ! el carrier A")
    add("   R1-INTERVLAN# ping 192.168.101.10  ! el host de Internet")
    add("```")
    add("")
    add("Los cuatro tienen que responder. El último es la prueba de que toda la cadena de borde")
    add("sirve: router → firewall → router de borde → carrier → host.")
    add("")

    # ================================================================ PASO 8
    add("---")
    add("")
    add("## Paso 8 — Configurar los 135 equipos finales (45 min)")
    add("")
    add("### 8.1 — Las 41 PC")
    add("")
    add("*Desktop → IP Configuration → **DHCP***. No toques nada más: el router manda la IP, el")
    add("gateway, el DNS y el nombre de dominio.")
    add("")
    add("**Esperado:** una IP de `10.10.10.x` (Administración), `10.10.11.x` (los 6 IDF) o")
    add("`10.10.20.x` (Producción), con máscara /24 y gateway el `.1` de esa VLAN.")
    add("")
    add("En el router, `show ip dhcp binding` tiene que mostrar una línea por equipo que pidió")
    add("dirección, y `show ip dhcp pool` tiene que dar los 4 pools (`V10`, `V11`, `V20`, `V40`).")
    add("El rango es `.100` a `.199` en los cuatro.")
    add("")
    add("**La prueba de que el DHCP lo sirve el router y no el core:** en el `SW-CORE-MDF`, el")
    add("comando `show ip dhcp binding` tiene que dar error de sintaxis, porque ese switch ya no")
    add("tiene ningún pool. Si aparece uno, quedó configuración de AE1.")
    add("")
    add("### 8.2 — Las 33 cámaras, los 14 AP y las 8 impresoras")
    add("")
    add("Todos con **IP estática**, según la columna de la etiqueta de cada equipo. Nunca por DHCP.")
    add("")
    add("| Tipo | Rango de IP | Gateway | DNS |")
    add("|---|---|---|---|")
    add("| Cámaras (VLAN 30) | `10.10.30.11` – `10.10.30.43` | `10.10.30.1` | `10.10.99.11` |")
    add("| AP (VLAN 50) | `10.10.50.11` – `10.10.50.24` | `10.10.50.1` | `10.10.99.11` |")
    add("| Impresoras | `10.10.10.51-.53` (ADM), `10.10.11.31/.41/.51/.61`, `10.10.20.51` | el de su VLAN | `10.10.99.11` |")
    add("")
    add("**El AP además necesita dos cosas que no son la IP:** un **SSID** (por ejemplo")
    add("`PapelMisionero`) y un **canal** (1). Sin SSID no se asocia ningún cliente, y la VLAN 50")
    add("queda como una VLAN con IPs pero sin LAN wirelessly real.")
    add("")
    add("*Por qué IP estática y no DHCP:* los clientes DHCP de cámara y de AP de Packet Tracer no")
    add("son confiables, y en producción una cámara tiene que conservar la misma IP para que el")
    add("grabador y el sistema de gestión la encuentren siempre en el mismo lugar. Esa es la")
    add("respuesta para la defensa.")
    add("")
    add("### 8.3 — Los 39 teléfonos IP")
    add("")
    add("Configurá la IP por DHCP (VLAN 40) y el **tipo de servidor TFTP o Call Agent en")
    add("`10.10.99.10`**, que es la central. Con la `option 129` que manda el pool del router, el")
    add("teléfono se registra solo contra la central: no hay que tocar la planilla de extensiones")
    add("a mano.")
    add("")
    add("**Si tu Packet Tracer no trae Call Agent**, configurá la extensión a mano en cada")
    add("teléfono y aceptá que sólo se pruebe el alcance de la VLAN 40 y la alimentación PoE: ping")
    add("del teléfono al gateway, y el consumo en `show power inline`. La planilla de extensiones")
    add("queda igual de válida para el informe.")
    add("")
    add("### 8.4 — Los dos servidores y el Call Agent")
    add("")
    add("| Equipo | Servicio | IP | Gateway | DNS |")
    add("|---|---|---|---|---|")
    add("| `SRV-ARCHIVOS` | FTP, HTTP y **DNS** | `10.10.99.11` | `10.10.99.1` | — |")
    add("| `SRV-CORREO` | SMTP y POP3 | `10.10.99.12` | `10.10.99.1` | `10.10.99.11` |")
    add("| `CALL-AGENT` | central IP emulada | `10.10.99.10` | `10.10.99.1` | `10.10.99.11` |")
    add("")
    add("**Verificación final de los 135 puertos:**")
    add("")
    add("```")
    add("   show interfaces description | include PM-")
    add("```")
    add("")
    add("En los 10 switches juntos tiene que dar **exactamente %d líneas**, una por puesto, y"
        % TOTAL_PUERTOS)
    add("cada una empieza con la etiqueta de la roseta entre corchetes. Si da menos, faltan")
    add("descripciones, y son los puertos que se cablearon sin pegar la configuración del switch.")
    add("")

    # ================================================================ PASO 9
    add("---")
    add("")
    add("## Paso 9 — El etiquetado (consigna 3) (45 min)")
    add("")
    add("Esta es la consigna 3, y no es un detalle menor: es lo que hace que la red sea")
    add("mantenible por alguien que no seas vos.")
    add("")
    add("**La regla, y es todo el sistema:** el mismo código en los tres puntos de cada")
    add("interconexión.")
    add("")
    add("```")
    add("  LADO TERMINAL                          LADO RACK")
    add(" ┌───────────────────┐  patch cord  ┌──────────────┐  patch cord  ┌───────────┐")
    add(" │  ROSETA /         │ ═══════════► │  PATCHERA    │ ═══════════► │  SWITCH   │")
    add(" │  PERISCOPIO       │             │  PP-xxx-y    │              │  SW-xxx   │")
    add(" │  PM-GUA-1-001-D   │             │ PM-GUA-1-001 │              │ Fa0/1     │")
    add(" └───────────────────┘             └──────────────┘              └───────────┘")
    add("```")
    add("")
    add("| | Formato | Ejemplo |")
    add("|---|---|---|")
    add("| Edificios | `ADM` `PRD` `ACO` `CAL` `EMP` `GUA` `REC` `BAS` | `GUA` = Guardias de Seguridad |")
    add("| Servicio | `D` datos · `V` voz · `I` impresora · `C` CCTV · `W` Wi-Fi | `PM-GUA-1-003-V` |")
    add("| Banco | `A` o `B` (Administración y Producción) · `1` (los IDF) | `PM-ADM-B-022-W` |")
    add("| Toma | 3 dígitos = número de puerto del switch | `014` = `Fa0/14` |")
    add("")
    add("**Colores por VLAN**, que no reemplazan al código pero hacen detectar un patcheo mal")
    add("hecho antes de probarlo:")
    add("")
    add("| VLAN | Color | VLAN | Color | VLAN | Color |")
    add("|---|---|---|---|---|---|")
    add("| 10 Datos/Adm | azul | 40 VoIP | blanco | 30 CCTV | negro |")
    add("| 11 Datos generales | celeste | 50 Wi-Fi | violeta | 99 Gestión | amarillo |")
    add("| 20 Producción | verde | | | | |")
    add("")
    add("**Procedimiento, en este orden:**")
    add("")
    add("1. **Imprimí las etiquetas.** Abrí `13_ETIQUETAS_IMPRIMIBLES.html` en el navegador y")
    add("   Ctrl+P: A4, escala 100 %, márgenes ninguno. Son 6 hojas de 24 etiquetas. Papel")
    add("   adhesivo **blanco mate** de 25 × 18 mm: el brillante reflects la luz del fluorescente")
    add("   del IDF y a la semana el código no se lee.")
    add("2. **Rotulá las 135 tomas del lado terminal**, antes de cablear. Un sticker por jack:")
    add("   el de datos en la roseta, el de voz en el periscopio.")
    add("3. **Rotulá los 135 puertos de las 10 patcheras**, en orden correlativo, **antes de")
    add("   patchear**. Patcheado de abajo hacia arriba, que es como se trabaja con el panel")
    add("   apoyado en la bandeja.")
    add("4. **En Packet Tracer** no hay stickers, pero la identificación está: la `description` de")
    add("   cada puerto lleva la etiqueta (`[PM-GUA-1-001-D] Puesto 1 - datos - PC-GUARD-01`), y el")
    add("   comando del punto 8.4 la devuelve. Opcionalmente agregá una anotación (la chincheta")
    add("   con ícono de nota) sobre cada dispositivo con el código de su patchera, para que en la")
    add("   presentación se vea la identificación en pantalla.")
    add("")
    add("**Verificación:** elegí 5 puertos al azar y seguí la cadena completa. Los cuatro puntos")
    add("tienen que decir lo mismo:")
    add("")
    add("| Punto | Ejemplo con `PM-GUA-1-001-D` |")
    add("|---|---|")
    add("| terminal | sticker en la roseta del puesto 1 |")
    add("| patchera | `PP-GUA-1` puerto `001`, con `SW-GUARD Fa0/1 · VLAN 11` debajo |")
    add("| switch | `show interfaces description` → `[PM-GUA-1-001-D]` |")
    add("| planilla | fila de `05_ETIQUETAS_AE2.csv` |")
    add("")
    add("El **número de la toma tiene que ser el mismo en los cuatro**. Y anotá las 2 tomas de")
    add("voz de Administración sin equipo (`SW-ADM-A Fa0/23` y `Fa0/24`): se rotulan")
    add("`PM-ADM-A-023-V` y `PM-ADM-A-024-V` con la leyenda «libre». Una toma sin identificar es")
    add("una toma que se va a usar sin documentar.")
    add("")

    # ================================================================ PASO 10
    add("---")
    add("")
    add("## Paso 10 — Las 6 consignas, una por una (20 min)")
    add("")
    add("Los seis comandos que demuestran las seis consignas, en orden. Este es el bloque que")
    add("después va a la defensa.")
    add("")
    add("```")
    add("! CONSIGNA 1 — la topología completa, los 19 equipos y las 159 conexiones")
    add("SW-CORE-MDF# show cdp neighbors")
    add("")
    add("! CONSIGNA 2 — los 4 enlaces de respaldo bloqueados por RSTP")
    add("SW-CORE-MDF# show spanning-tree | include Altn")
    add("SW-CORE-MDF# show spanning-tree inconsistentports")
    add("SW-GUARD#    show spanning-tree vlan 11")
    add("")
    add("! CONSIGNA 3 — las 135 etiquetas, en los 3 puntos")
    add("SW-*.#       show interfaces description | include PM-")
    add("")
    add("! CONSIGNA 4 — las 7 VLANs en los 11 switches")
    add("SW-*.#       show vlan brief")
    add("")
    add("! CONSIGNA 5 — cada puerto en modo correcto")
    add("SW-*.#       show running-config | include switchport mode")
    add("")
    add("! CONSIGNA 6 — el router con 7 subinterfaz es el gateway")
    add("R1-INTERVLAN# show ip interface brief")
    add("R1-INTERVLAN# show ip route")
    add("SW-CORE-MDF#  show ip interface brief")
    add("```")
    add("")
    add("| Consigna | Lo que demuestra | Dónde está el detalle |")
    add("|---|---|---|")
    add("| **1** | 19 equipos de red, 137 finales, 159 cables | paso 2 y 3 de acá |")
    add("| **2** | 4 enlaces de respaldo, RSTP, 2 anillos | paso 11 de acá |")
    add("| **3** | 135 etiquetas en roseta, patchera y switch | paso 9 de acá |")
    add("| **4** | 7 VLANs + la 999, declaradas donde corresponde | `06_TABLA_PUERTOS_AE2.md` |")
    add("| **5** | 138 accesos y 15 troncales, uno por uno | `06_MATRIZ_TRUNKS_AE2.csv` |")
    add("| **6** | router con 7 subinterfaz `dot1Q`, core L2 puro | `02_PLAN_DATOS_AE2.md` §2 |")
    add("")

    # ================================================================ PASO 11
    add("---")
    add("")
    add("## Paso 11 — La redundancia medida (consigna 2) (40 min)")
    add("")
    add("### 11.1 — Los 4 alternate, antes de tocar nada")
    add("")
    add("```")
    add("   SW-GUARD#   show spanning-tree vlan 11")
    add("   SW-BASCU#   show spanning-tree vlan 11")
    add("   SW-ADM-B#   show spanning-tree vlan 10")
    add("   SW-PROD-B#  show spanning-tree vlan 20")
    add("```")
    add("")
    add("| Switch | Puerto bloqueado | Extremo del core | Traza |")
    add("|---|---|---|---|")
    for sw, vlan in (("SW-GUARD", 11), ("SW-BASCU", 11), ("SW-ADM-B", 10), ("SW-PROD-B", 20)):
        s = SW[sw]
        up = [u for u in uplinks_de(s) if u[4]][0]
        traza = ("fibra, traza separada" if up[2] else "in-rack, anillo del MDF")
        add("| `%s` | `%s` (cost 40000) | `Fa0/%s` | %s |"
            % (sw, up[0], up[1].split("/")[1], traza))
    add("")
    add("Que haya **4 y no 5** es lo importante. Un quinto alternate significa que un enlace que")
    add("debía estar en servicio está bloqueado, y se está perdiendo capacidad.")
    add("")
    add("### 11.2 — La prueba de corte, una por enlace")
    add("")
    add("**Preparación:** en el switch del edificio, un ping continuo a un equipo de **otro")
    add("edificio**, para que el corte del uplink se note. Si el destino fuera local, el corte no")
    add("se vería y la prueba no probaría nada.")
    add("")
    add("```")
    add("   SW-GUARD# ping 10.10.11.101 repeat 200")
    add("   ! 10.10.11.101 = PC-BASCU-01, VLAN 11, otro edificio")
    add("```")
    add("")
    add("En Packet Tracer se corta el cable con clic derecho sobre el cable → **Delete**, y se")
    add("repone con un cable nuevo en los mismos puertos.")
    add("")
    add("| # | Se corta | A dónde cae el tráfico | Ping | `show spanning-tree` después |")
    add("|---|---|---|---|---|")
    add("| 1 | `D-05` (core `Fa0/5`) | por `D-06`, vía `Gi0/2` | se corta y vuelve, 2 a 6 s | `Gi0/2` pasa a `Root/Desg/Fwd` |")
    add("| 2 | `D-08` (core `Fa0/8`) | por `D-09`, vía `Gi0/2` | se corta y vuelve, 2 a 6 s | `Gi0/2` pasa a `Root/Desg/Fwd` |")
    add("| 3 | `Fa0/13` (respaldo) | no cambia | **no se corta** | todo igual |")
    add("| 4 | `Gi0/1` de `SW-ADM-A` | por `NF-03`, vía `SW-ADM-B` | se corta y vuelve, 2 a 6 s | `SW-ADM-B Gi0/2` pasa a `Root/Desg/Fwd` |")
    add("")
    add("El caso **3** es el que más cuesta explicar y el más importante: cortar un enlace de")
    add("respaldo no corta el servicio, porque ese enlace no estaba transportando tráfico. Un")
    add("diseño bien hecho hace que la mitad de los enlaces sea invisible en operación normal.")
    add("")
    add("El caso **4** demuestra el anillo: con el `SW-ADM-A` desconectado, los 24 puestos de")
    add("Administración siguen funcionando y llegan al core por el banco B. Con la topología de")
    add("AE1 eso no pasaba.")
    add("")
    add("**Después de cada prueba, reconectá el enlace y verificá que vuelve a bloquearse solo.**")
    add("Si el otro queda transmitiendo, hay un problema de costos.")
    add("")
    add("### 11.3 — La medición de STP contra RSTP")
    add("")
    add("La consigna pide los dos protocolos. En producción corre RSTP; el modo clásico se usa")
    add("para **medir** la diferencia, que es lo que se defiende.")
    add("")
    add("**Prueba A — RSTP (802.1w), el estado normal:**")
    add("")
    add("1. En `SW-GUARD` y `SW-CORE-MDF`: `spanning-tree mode rapid-pvst`")
    add("2. Confirmá que `Gi0/2` está en `Altn Blk`")
    add("3. **Cortá el `D-05`**, anotando la hora y el segundo")
    add("4. Anotá cuánto tardó el ping en volver → **esperado 2 a 6 s**")
    add("5. Reconectá el `D-05` y anotá cuánto tardó en volver a bloquearse")
    add("6. `show spanning-tree vlan 11 detail` → el alternate **no** envía BPDU")
    add("")
    add("**Prueba B — STP (802.1D), el modo clásico:**")
    add("")
    add("1. En los mismos dos equipos: `spanning-tree mode pvst`")
    add("2. **Cronometrá la estabilización inicial**: esta vez la red tarda, y ese número")
    add("   también sirve para la tabla")
    add("3. Repetí los puntos 3 a 5 de la prueba A → **esperado 30 a 50 s**")
    add("4. `show spanning-tree vlan 11 detail` → el alternate **sí** sigue enviando BPDU")
    add("5. Volvé a `spanning-tree mode rapid-pvst` en los dos equipos")
    add("")
    add("**La tabla que hay que entregar, con los números medidos:**")
    add("")
    add("| Medición | RSTP (802.1w) | STP (802.1D) | Diferencia |")
    add("|---|---|---|---|")
    add("| Convergencia al cortar `D-05` | ____ s | ____ s | ____ s |")
    add("| Bloqueo al reconectar `D-05` | ____ s | ____ s | ____ s |")
    add("| Estabilización al cambiar de modo | ____ s | ____ s | ____ s |")
    add("| Paquetes perdidos en el corte | ____ | ____ | ____ |")
    add("| El alternate envía BPDU | no | sí | — |")
    add("")
    add("La diferencia de 30 s contra 3 s **se ve, no se explica**: dejá la terminal con el ping")
    add("corriendo durante el corte, y el hueco en el log se ve solo.")
    add("")

    # ================================================================ PASO 12
    add("---")
    add("")
    add("## Paso 12 — Guardar y documentar (15 min)")
    add("")
    add("1. **File → Save As** → `PapelMisionero_AE2.pkt`.")
    add("2. Creá una carpeta `capturas/` y nombrá cada captura con el paso del tutorial. Tomá por")
    add("   lo menos 8: los 6 comandos del paso 10, la tabla de tiempos del 11.3, y el corte de")
    add("   enlace del 11.2.")
    add("3. Como anexos al informe: la hoja de etiquetas impresa, la tabla de puertos")
    add("   (`06_TABLA_PUERTOS_AE2.pdf`), el diagrama (`12_DIAGRAMA_TOPOLOGIA_AE2.png`) y esta")
    add("   tabla de tiempos.")
    add("4. **Verificá que la planilla de materiales de AE1 tenga el delta del ducto D-09**")
    add("   (fiber +179 m, ducto Ø32 +165 m, +2 SFP+), que está en `11_DELTA_SGTE_D09.md`.")
    add("")
    add("### Control final, antes de entregar")
    add("")
    add("| # | Prueba | Esperado |")
    add("|---|---|---|")
    add("| 1 | `show cdp neighbors` en el core | 16 vecinos (12 uplinks + router + 3 servidores) |")
    add("| 2 | `show ip interface brief` en el core | **sólo** `Vlan99 10.10.99.2` |")
    add("| 3 | `show ip interface brief` en el router | `Gi0/0` unassigned + 7 subinterfaz `up/up` |")
    add("| 4 | `show interfaces trunk` en el core `Gi0/2` | las 7 VLANs |")
    add("| 5 | `show ip dhcp binding` en el router | una entrada por equipo |")
    add("| 6 | `show ip dhcp binding` en el core | error: no tiene pools |")
    add("| 7 | `show interfaces description \\| include PM-` | %d líneas |" % TOTAL_PUERTOS)
    add("| 8 | `show spanning-tree \\| include Altn` | 4 puertos |")
    add("| 9 | `show spanning-tree inconsistentports` | sin salida |")
    add("| 10 | `show spanning-tree` en el core | `This bridge is the root` |")
    add("| 11 | `show spanning-tree mode` en los 11 | `rapid-pvst` |")
    add("| 12 | corte de `D-05` y de `D-08` | el ping se recupera en 2 a 6 s |")
    add("| 13 | desconectar el `SW-ADM-A` | Administración sigue funcionando |")
    add("| 14 | `ping 10.10.10.1` … `10.10.99.1` | los 7 gateways responden |")
    add("| 15 | `ping 192.168.101.10` desde una PC | responde |")
    add("| 16 | `ssh netadmin@10.10.99.2` | entra al core |")
    add("")
    add("Los 16 tienen que pasar. Si alguno falla, el Apéndice D dice qué mirar.")
    add("")

    # ============================================== APENDICE A: los 159 cables
    add("---")
    add("")
    add("## Apéndice A — Las %d conexiones, una por una" % len(modelo_cables()))
    add("")
    add("Lista de trabajo del cableado. `Cobre` significa *Copper Straight-Through* en la paleta.")
    add("Orden: red primero (A.1), después equipos finales (A.2).")
    add("")
    add("### A.1 — Red: %d conexiones" % len(cables_red))
    add("")
    add("| # | Etiqueta | Desde | Puerto | Hasta | Puerto | Ducto / medio | Grupo |")
    add("|---|---|---|---|---|---|---|---|")
    por_etq = {c[0]: c for c in cables_red}
    i = 0
    for grupo, etiquetas in GRUPOS_RED:
        for etq in etiquetas:
            i += 1
            c = por_etq[etq]
            nombre_ducto = etq[:-2] if etq.endswith("-R") else etq
            ducto = ("%s · %s" % (nombre_ducto, c[7])) if c[7] not in ("-", "in-rack") else c[7]
            add("| %d | `%s` | `%s` | %s | `%s` | %s | %s | %s |"
                % (i, etq, c[1], c[2], c[3], c[4], ducto, grupo))
    add("")
    add("Las 9 primeras son las del MDF, las 9 siguientes el backbone de campo, las 2 que siguen")
    add("los uplinks de respaldo que cierran los anillos, y las 4 últimas los carriers. Todas")
    add("con cobre directo en Packet Tracer.")
    add("")
    add("### A.2 — Equipos finales: %d conexiones" % len(PUERTOS))
    add("")
    add("Ordená por switch y, dentro del switch, seguí las filas de arriba hacia abajo.")
    add("")
    for sw in SWITCHES:
        add("**`%s`** — %d puertos, patchera `%s`"
            % (sw["nombre"], len(sw["puertos"]),
               campos_etiqueta(sw["puertos"][0])["patchera"]))
        add("")
        add("| Puerto | Etiqueta de la roseta | Patchera | Toma | Equipo | Tipo | VLAN | Patch de red |")
        add("|---|---|---|---|---|---|---|---|")
        for f in sw["puertos"]:
            et = campos_etiqueta(f)
            patch = "Port0" if f["tipo"] == "AP" else "FastEthernet0"
            add("| `%s` | `%s` | `%s` | %s | `%s` | %s | %d | %s |"
                % (f["puerto"], et["roseta"], et["patchera"], et["puerto_patchera"],
                   f["nombre"], f["tipo"], f["vlan"], patch))
        add("")

    # ============================================== APENDICE B: configs inline
    add("---")
    add("")
    add("## Apéndice B — Los 16 archivos de configuración, completos")
    add("")
    add("Todos se pegan **enteros** en la CLI del equipo correspondiente, sin tipear nada antes:")
    add("cada archivo empieza con `configure terminal` (o con `enable` + `configure terminal` en el")
    add("ASA) y termina con `end`. Después del pegado, escribí")
    add("`copy running-config startup-config` y dos veces Enter, salvo en el ASA, donde es")
    add("`write memory`.")
    add("")
    add("Si PT se come caracteres al pegar un bloque largo, cortá en las líneas `!` y pegá por")
    add("bloques: cada bloque es independiente y no se parte ningún comando.")
    add("")
    add("| Archivo | Equipo | En qué paso se pega |")
    add("|---|---|---|")
    orden_cfg = {
        "R1-INTERVLAN": "**4** (primero de todos)", "SW-CORE-MDF": "**5**",
        "SW-ACPIO": "**6.1** (el piloto)", "SW-ADM-A": "6.2", "SW-ADM-B": "6.2",
        "SW-PROD-A": "6.2", "SW-PROD-B": "6.2", "SW-CALID": "6.2", "SW-EMPAQ": "6.2",
        "SW-RECEP": "6.2", "SW-GUARD": "6.2", "SW-BASCU": "6.2",
        "ASA5505": "7.1", "R1-EDGE": "7.2", "ISP-A": "7.2", "ISP-B": "7.2",
    }
    for nombre in CONFIGS_MAESTRO:
        add("| `configs/%s.txt` | `%s` | %s |" % (nombre, nombre, orden_cfg.get(nombre, "-")))
    add("")
    for nombre in CONFIGS_MAESTRO:
        add("### `%s`" % nombre)
        add("")
        L += cfg_maestro(nombre)

    # ============================================== APENDICE C: troubleshooting
    add("---")
    add("")
    add("## Apéndice C — Diagnóstico rápido")
    add("")
    add("Buscate la fila por el síntoma, no por la causa.")
    add("")
    add("| Síntoma | Causa | Qué hacer |")
    add("|---|---|---|")
    add("| Al pegar la config, `Invalid input` en `enable secret` | estás en modo exec | volvé a la CLI y pegá de nuevo: el archivo ya trae `configure terminal` |")
    add("| Al pegar, `Invalid input` en `vlan 10` | lo mismo | idem |")
    add("| PT se come caracteres del bloque | pegado masivo demasiado rápido | cortá en las líneas `!` y pegá por bloques |")
    add("| Las subinterfaz del router quedan `down` | el core no tiene esa VLAN en el trunk `Gi0/2` | `SW-CORE-MDF# show interfaces trunk` |")
    add("| El switch tiene la IP `up/up` pero no responde al ping | falta `ip default-gateway 10.10.99.1` | agregarlo (**error nº 1 de AE2**) |")
    add("| Dos gateways para la misma VLAN | quedó `ip routing` en el core | `no ip routing` y borrar las SVI de datos |")
    add("| Una VLAN anda y otra no, y las dos están en el trunk | falta la subinterfaz en el router | `show running-config \\| include Gi0/0.` |")
    add("| Dos equipos tienen la misma VLAN configurada mal | puerto en el switch equivocado | `show mac address-table` y comparar con el Anexo A.2 |")
    add("| No sale a Internet | el `/30` con el firewall quedó invertido | router `.1` = 172.16.0.1, firewall `.2` = 172.16.0.2 |")
    add("| Hay **5** alternate en vez de 4 | un enlace que debía estar activo quedó bloqueado | `show spanning-tree` y revisar los costos 40000 |")
    add("| Hay **3** alternate en vez de 4 | falta un uplink de respaldo físico | revisar los cables `NF-03`, `NF-04`, `D-09-R`, `D-06-R` |")
    add("| `inconsistentports` devuelve algo | dos switches conectados dos veces, o un cable al switch equivocado | `show cdp neighbors` en los dos extremos |")
    add("| Una VLAN anda en un edificio y en otro no | el patch cord está en la toma equivocada | comparar `description` con el Anexo A.2 |")
    add("| El teléfono no se registra en la central | falta la `option 129` en el pool de la VLAN 40 | `show running-config \\| include option 129` |")
    add("| Un puerto de acceso no enciende | falta `no shutdown`, o el equipo no tiene energía (PoE) | `show interfaces status` y `show power inline` |")
    add("| Un AP no toma PoE | el puerto está en `power inline never` | debe estar en `auto` |")
    add("| El AP no se asocia a ningún cliente | falta el SSID o el canal | *Config → WLAN* en el AP: SSID `PapelMisionero`, canal 1 |")
    add("| Una cámara no toma la IP fija | se la configuraste por DHCP | `Desktop → IP Configuration → Static` |")
    add("| El ping entre dos VLANs funciona pero entre dos edificios no | falta un trunk con esa VLAN | `show interfaces trunk` en los dos extremos |")
    add("")

    add("---")
    add("")
    add("## Para cerrar")
    add("")
    add("Si llegaste hasta acá y los 16 chequeos del paso 12 dan bien, la topología cumple las")
    add("seis consignas. El resumen para la defensa, si te lo piden:")
    add("")
    add("> AE2 reutiliza la topología física y la segmentación de AE1 — 11 switches, 135 puestos,")
    add("> 7 VLANs, 8 edificios — y agrega tres cosas. **Primera:** mueve el ruteo entre VLANs desde")
    add("> el switch core a un router nuevo, el `R1-INTERVLAN`, que entra al core con un solo")
    add("> trunk y crea una subinterfaz 802.1Q por VLAN; el core queda como conmutador de capa 2")
    add("> puro y los 135 equipos finales no cambian ni una dirección. **Segunda:** amplía la")
    add("> tolerancia a fallos de un enlace de respaldo a cuatro — dos anillos dentro del rack del")
    add("> MDF y un segundo ducto de fibra para Básculas por traza separada —, y configura RSTP")
    add("> con la raíz en el core y costos 40000 en los enlaces de respaldo, que quedan")
    add("> bloqueados y conmutan solos si se corta el principal. **Tercera:** implementa el")
    add("> etiquetado con una nomenclatura que repite el mismo código en los tres puntos de cada")
    add("> interconexión: la roseta o el periscopio, el puerto de la patchera y la descripción del")
    add("> puerto del switch, con un color por VLAN.")
    add("")
    # los minutos del titulo de cada paso tienen que coincidir con TIEMPOS_MIN
    import re as _re
    for nombre, minutos in TIEMPOS_MIN:
        enc = _re.search(r"^## %s .*\((\d+) min\)" % _re.escape(nombre), "\n".join(L), _re.M)
        assert enc, "el tutorial no tiene el titulo de %s" % nombre
        assert int(enc.group(1)) == minutos, \
            "%s dice %s min en el titulo y TIEMPOS_MIN dice %d" % (nombre, enc.group(1), minutos)
    return guardar("00_TUTORIAL_MAESTRO%s.md" % SUFIJO, L)


# ==================================================================== main
def main() -> int:
    salidas = [
        gen_cableado(),
        gen_mapa_puertos(),
        gen_etiquetas(),
        gen_matriz_trunks(),
        gen_etiquetas_html(),
        gen_inventario(),
        gen_tabla_puertos_md(),
        gen_tabla_puertos_html(),
        gen_tabla_puertos_pdf(),
        svg_topologia(),
        guardar_config("R1-INTERVLAN", router_intervlan_config()),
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
    # el tutorial maestro embebe las configs leidas del disco: va al final
    salidas.append(gen_tutorial_maestro())

    tipos: dict[str, int] = {}
    for f in PUERTOS:
        tipos[f["tipo"]] = tipos.get(f["tipo"], 0) + 1

    red = [f for f in modelo_cables() if f[0].startswith(("D-", "NF-", "ISP-"))]
    print("Kit AE2 generado en %s" % BASE)
    print("  %d switches de acceso · %d puertos de acceso" % (len(SWITCHES), TOTAL_PUERTOS))
    print("  %s" % tipos)
    for sw in SWITCHES:
        print("  %-10s %-6s banco %d/%d  %2d puertos  uplinks %d  trunks %s"
              % (sw["nombre"], sw["edificio"]["clave"], sw["banco"], sw["bancos"],
                 len(sw["puertos"]), len(uplinks_de(sw)),
                 ",".join(map(str, sw["edificio"]["trunks"]))))
    print("  cables: %d (%d de red y %d de equipo final)"
          % (len(modelo_cables()), len(red), len(modelo_cables()) - len(red)))
    print("  etiquetas: %d puestos + %d patcheras"
          % (TOTAL_PUERTOS, len({campos_etiqueta(f)["patchera"] for f in PUERTOS})))
    print("  archivos escritos: %d" % len(salidas))

    # ---------------------------------------------------------- chequeos AE1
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

    # ---------------------------------------------------------- chequeos AE2
    # consigna 6: el router tiene una subinterfaz dot1Q por cada VLAN, y el core
    # tiene que permitir esas mismas VLANs en el trunk Gi0/2.
    r1 = router_intervlan_config()
    for v in VLAN_TRUNK_ROUTER:
        assert "interface Gi0/0.%d" % v in r1, "falta la subinterfaz de la VLAN %d" % v
        assert " encapsulation dot1Q %d" % v in r1, "falta dot1Q %d" % v
        assert " ip address %s %s" % (VLAN[v][3], m(VLAN[v][2])) in r1, \
            "el gateway de la VLAN %d no coincide con la tabla" % v
    core = core_config()
    assert "no ip routing" in core, "el core tiene que quedar como L2 puro"
    assert "ip routing" not in core, "el core no puede tener 'ip routing' activo"
    assert not any(l.startswith(" interface Vlan1") or l.startswith(" interface Vlan2")
                   or l.startswith(" interface Vlan3") or l.startswith(" interface Vlan4")
                   or l.startswith(" interface Vlan5") for l in core), \
        "el core no puede tener SVI de datos: el gateway es el router"
    assert " ip address %s 255.255.255.0" % MGMT_CORE in core
    assert "ip default-gateway " + MGMT_ROUTER in core, "el core necesita default-gateway"
    trunk_router = " switchport trunk allowed vlan %s" % ",".join(map(str, VLAN_TRUNK_ROUTER))
    assert trunk_router in core, "el trunk Gi0/2 tiene que llevar las 7 VLANs"
    # consigna 2: los 4 enlaces de respaldo tienen que quedar como alternate
    resp = [(sw["nombre"], pi) for sw in SWITCHES
            for (pi, pc, dc, di, red, cl) in uplinks_de(sw) if red]
    # (switch, puerto propio) -> puerto equivalente en el core, solo para los
    # uplinks que llegan al core (los troncales internos entre bancos no cuentan)
    extremo_core = {(sw2["nombre"], pi): pc for sw2 in SWITCHES
                    for (pi, pc, _, _, _, _cl) in sw2["uplinks"]}

    assert len(resp) == 4, "se esperaban 4 enlaces de respaldo, hay %d: %s" % (len(resp), resp)
    def bloque(cfg: list[str], iface: str) -> list[str]:
        """Las lineas del bloque 'interface <iface>' hasta la siguiente interfaz."""
        ini = cfg.index("interface " + iface)
        fin = len(cfg)
        for i in range(ini + 1, len(cfg)):
            if cfg[i].startswith("interface "):
                fin = i
                break
        return [l.strip() for l in cfg[ini:fin]]

    for nombre, iface in resp:
        acceso = acceso_config(SW[nombre])
        assert "spanning-tree cost %d" % COSTO_ALT in bloque(acceso, iface), \
            "%s %s no tiene el costo de respaldo" % (nombre, iface)
        assert "spanning-tree cost %d" % COSTO_ALT in bloque(core, extremo_core[(nombre, iface)]), \
            "el extremo del core de %s %s no tiene el costo de respaldo" % (nombre, iface)
    # ningun puerto de uplink duplicado en el core
    puertos_core = [pc for sw in SWITCHES for (_, pc, _, _, _, cl) in sw["uplinks"]]
    assert "Gi0/2" not in puertos_core, "Gi0/2 del core es para el router de inter-VLAN"
    assert len(set(puertos_core)) == len(puertos_core), \
        "hay dos uplinks en el mismo puerto del core: %s" % puertos_core
    # los puertos de acceso de un mismo switch no pueden pisar los de uplink
    for sw in SWITCHES:
        usados = {f["puerto"] for f in sw["puertos"]}
        for (pi, _, _, _, _, _) in uplinks_de(sw):
            assert pi not in usados, "%s usa %s para acceso y para uplink" % (sw["nombre"], pi)
    # consigna 3: una etiqueta por puerto, unica y con su patchera
    ets = [campos_etiqueta(f)["roseta"] for f in PUERTOS]
    assert len(set(ets)) == len(ets), "hay etiquetas de roseta repetidas"
    for f in PUERTOS:
        et = campos_etiqueta(f)
        assert et["puerto_patchera"] == f["puerto"].split("/")[1].rjust(3, "0"), \
            "el numero de toma tiene que coincidir con el puerto del switch"
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
