---
title: "Manual de Operación y Mantenimiento"
subtitle: "Red de Datos y Cableado Estructurado — Proyecto «Papel Misionero»"
author: "Lucio Amarilla"
date: "7 de octubre de 2026"
---

| Dato | Valor |
|---|---|
| Versión | 1.0 — Aprobado |
| Dirigido a | Operadores de la sala de comunicaciones y personal de soporte |
| Requisito previo | Conocimiento básico de Cisco IOS (modo `>` y `#`) |
| Fuente de comandos | Las 16 configuraciones de `04_Configuraciones/` de esta entrega |

Aclaración de alcance: los procedimientos se ejercitan en Cisco Packet Tracer, pero la configuración final se aplica sobre los dispositivos físicos definidos al inicio del proyecto.

```{=openxml}
<w:p><w:r><w:br w:type="page"/></w:r></w:p>
```

[[INDICE]]

# Glosario y convenciones

## Glosario

| Término | Significado |
|---|---|
| VLAN | Red virtual dentro del switch; agrupa equipos por función (oficina, cámaras, voz…) |
| Trunk | Enlace que transporta varias VLANs a la vez, identificadas con etiquetas 802.1Q |
| Gateway | Puerta de enlace: la dirección por donde un equipo sale de su red |
| RSTP / Rapid-PVST | Protocolo que bloquea caminos redundantes y desbloquea en segundos si hay un corte |
| Raíz (root) | Switch de referencia del árbol RSTP: en esta red es `SW-CORE-MDF` |
| Puerto alternate | Enlace de respaldo, bloqueado hasta que hace falta |
| NAT / PAT | Traducción de direcciones privadas a públicas al salir a Internet |
| DHCP | Servicio automático de direcciones; en esta red lo sirve `R1-INTERVLAN` |
| SVI | Interfaz virtual de gestión de un switch (VLAN 99) |
| IDF | Gabinete de piso con el switch de acceso del área |
| MDF | Sala principal (rack 42U) con core, routers y firewall |

## Convenciones de este manual

- Los pasos son **numerados y en orden**: no se saltea ninguno.
- Los comandos se escriben **exactamente** como están, sin reinterpretarlos.
- Toda instrucción está redactada sobre la versión de configuración de esta entrega (acceso `no login`, sin credenciales).
- Los recuadros destacados significan: **Advertencia** = paso crítico; **Nota** = aclaración; **Tip** = buena práctica.

::: {custom-style="Advertencia" .advertencia}
**⚠ Advertencia.** Antes de aplicar cualquier cambio de configuración, capturá la configuración vigente con `show running-config` y guardala: es tu única vuelta atrás.
:::

::: {custom-style="Nota" .nota}
**Nota.** Las cámaras (VLAN 30), los AP (VLAN 50) y los equipos de gestión (VLAN 99) no usan DHCP: son direcciones fijas.
:::

::: {custom-style="Tip" .tip}
**Tip.** Buena práctica que ahorra tiempo o previene errores comunes. Cada procedimiento indica dónde aplica.
:::

# Procedimientos de operación diaria

## Chequeo matutino de estado (10 minutos)

1. Entrá a la consola del `SW-CORE-MDF` y verificá que todos los enlaces estén arriba:

   ```text
   SW-CORE-MDF# show ip interface brief
   ```

   **Criterio:** los puertos de backbone `Fa0/1-8`, los respaldos `Fa0/13-15` y los `Gi0/1-2` en `up/up`. Cualquier `down` va a ticket.

2. Verificá que ninguna VLAN se haya caído:

   ```text
   SW-CORE-MDF# show vlan brief
   ```

   **Criterio:** existen las VLANs 10, 11, 20, 30, 40, 50 y 99, con sus puertos asignados.

3. Verificá el estado RSTP desde el core:

   ```text
   SW-CORE-MDF# show spanning-tree
   ```

   **Criterio:** el core es la raíz (`This bridge is the root`) y los cuatro enlaces de respaldo (`Fa0/6`, `Fa0/13`, `Fa0/14`, `Fa0/15`) aparecen `Desg FWD` con costo 40000.

4. Revisá que no haya puertos inconsistentes (el error silencioso más caro):

   ```text
   SW-CORE-MDF# show spanning-tree inconsistentports
   ```

   **Criterio:** sin salida. Una sola línea es anomalía → pasá al procedimiento de troubleshooting del core (sección de soporte).

5. Verificá el DHCP en `R1-INTERVLAN`:

   ```text
   R1-INTERVLAN# show ip dhcp binding
   ```

   **Criterio:** aparecen las direcciones asignadas a PC y teléfonos, todas dentro del rango `.100–.199`.

6. Verificá la salida a Internet desde `R1-EDGE`:

   ```text
   R1-EDGE# ping 203.0.113.1
   R1-EDGE# show ip nat translations
   ```

   **Criterio:** el ping responde y las traducciones PAT de la planta aparecen listadas.

::: {custom-style="Tip" .tip}
**Tip.** Guardá la salida de los 6 pasos en la bitácora (anexo de tickets). Con dos semanas de registros, un desvío se detecta de un vistazo.
:::

## Capturas de referencia de la interfaz de Packet Tracer

::: {custom-style="Placeholder" .placeholder}
**📸 [PLACEHOLDER CAPTURA 1]** — CLI del `SW-CORE-MDF` en tiempo real con el resultado de `show spanning-tree`. Enmarcar en rojo la línea `This bridge is the root` y el bloque de puertos `Fa0/6`, `Fa0/13`, `Fa0/14`, `Fa0/15` con costo 40000.
:::


::: {custom-style="Placeholder" .placeholder}
**📸 [PLACEHOLDER CAPTURA 2]** — Panel de VLANs (`show vlan brief`) del `SW-CORE-MDF`, resaltando con recuadro rojo la VLAN 99 con la SVI `10.10.99.2`.
:::


::: {custom-style="Placeholder" .placeholder}
**📸 [PLACEHOLDER CAPTURA 3]** — Salida de `show ip dhcp binding` en `R1-INTERVLAN`, con flecha sobre una asignación dentro del rango `.100–.199`.
:::


::: {custom-style="Placeholder" .placeholder}
**📸 [PLACEHOLDER CAPTURA 4]** — Tabla `show ip nat translations` de `R1-EDGE`, recuadrando en rojo las dos entradas estáticas del servidor `10.10.99.11` (puertos 80 y 21).
:::


## Respaldo semanal de configuraciones

1. Conectate a cada uno de los 16 equipos y ejecutá:

   ```text
   show running-config
   ```

2. Copiá la salida completa a un archivo de texto nombrado `AAAA-MM-DD_HOSTNAME.txt` (ejemplo: `2026-10-12_R1-EDGE.txt`).
3. Guardá los 16 archivos en la carpeta de respaldos del operador.
4. Registrá la fecha y la cantidad de archivos en la bitácora.

::: {custom-style="Advertencia" .advertencia}
**⚠ Advertencia.** El respaldo es de la **configuración en ejecución** (`running-config`), no del archivo de arranque. Si un equipo se reinicia sin `copy running-config startup-config`, el arranque queda viejo y el respaldo semanal es lo que te salva.
:::

## Verificación de etiquetado (mensual)

1. En cualquier switch de acceso, ejecutá:

   ```text
   show interfaces description | include PM-
   ```

2. **Criterio:** una línea por puerto de terminales del equipo (por ejemplo, `SW-GUARD` devuelve 7). Si falta una, el puerto quedó sin `description`: reponeala desde `05_Anexos/Etiquetas_Datos.csv`.

# Procedimientos de soporte y troubleshooting por equipo

## `SW-CORE-MDF` (switch core)

**Síntoma: no hay tráfico entre edificios.**

1. Verificá los enlaces físicos:

   ```text
   SW-CORE-MDF# show interfaces status
   ```

2. Localizá el puerto caído; si es un backbone `Fa0/1-8`, revisá el módulo de fibra en la sala y en el IDF remoto.
3. Si el enlace caído es uno de respaldo: **no hagas nada** — RSTP ya conmutó. Confirmalo:

   ```text
   SW-CORE-MDF# show spanning-tree vlan 11
   ```

4. Documentá el evento en ticket (equipo, puerto, hora, enlace de respaldo activo).

**Síntoma: dos máquinas de la misma VLAN no se ven, aunque tengan IP correcta.**

1. Corré el diagnóstico de puertos bloqueados:

   ```text
   SW-CORE-MDF# show spanning-tree inconsistentports
   ```

2. Si devuelve líneas: hay BPDU filtradas o un switch ajeno enchufado en un puerto de acceso. Localizá el puerto señalado.
3. Restaurá: desconectá el equipo ajeno y, si el puerto quedó `err-disabled`, reabilitalo:

   ```text
   configure terminal
   interface <puerto>
    shutdown
    no shutdown
   end
   copy running-config startup-config
   ```

::: {custom-style="Placeholder" .placeholder}
**📸 [PLACEHOLDER CAPTURA 5]** — Salida de `show spanning-tree inconsistentports` **sin líneas** (estado normal), con un recuadro verde o leyenda «OK» sobre la zona vacía.
:::


## `R1-INTERVLAN` (gateway inter-VLAN y DHCP)

**Síntoma: una VLAN no llega a las otras.**

1. Verificá que la subinterfaz esté arriba y con la IP correcta:

   ```text
   R1-INTERVLAN# show ip interface brief
   ```

   **Criterio:** `Gi0/0.10`, `.11`, `.20`, `.30`, `.40`, `.50`, `.99` en `up/up`.

2. Verificá la encapsulación (el número de subinterfaz debe coincidir con la VLAN):

   ```text
   R1-INTERVLAN# show run interface GigabitEthernet0/0.11
   ```

   **Criterio:** `encapsulation dot1Q 11` e `ip address 10.10.11.1 255.255.255.0`.

3. Verificá la ruta por defecto hacia el firewall:

   ```text
   R1-INTERVLAN# show ip route 0.0.0.0
   ```

   **Criterio:** `via 172.16.0.2`.

**Síntoma: un equipo no recibe dirección DHCP.**

1. Mirá las asignaciones y los pools:

   ```text
   R1-INTERVLAN# show ip dhcp binding
   R1-INTERVLAN# show ip dhcp pool
   ```

2. **Criterio:** el pool de la VLAN muestra actividad y las asignaciones caen en `.100–.199`.
3. Si el pool está vacío, verificá que el cliente esté en un puerto de la VLAN correcta (`show vlan brief` en su switch) y que ese puerto esté `up`.

::: {custom-style="Nota" .nota}
**Nota.** Si algún día el DHCP se muda a `SRV-ARCHIVOS` (10.10.99.11), hay que agregar `ip helper-address 10.10.99.11` en las 7 subinterfaz del router. Con el servidor actual (en el propio router) no hace falta relay.
:::

## `R1-EDGE` (salida a Internet y publicación)

**Síntoma: la planta no sale a Internet.**

1. Verificá qué ruta por defecto está activa:

   ```text
   R1-EDGE# show ip route 0.0.0.0
   ```

   **Criterio:** una vía por `203.0.113.1` (carrier A) o por `198.51.100.1` (carrier B).

2. Verificá las traducciones NAT:

   ```text
   R1-EDGE# show ip nat translations
   R1-EDGE# show ip nat statistics
   ```

   **Criterio:** traducciones de `10.10.x.x` hacia la IP del carrier activo, y las dos interfaces de overload (`Gi0/1` y `Gi0/2`) en las estadísticas.

3. Si no hay traducciones, confirmá la ACL:

   ```text
   R1-EDGE# show access-lists RED-LOCAL
   ```

4. Si la ruta apunta al carrier caído, esperá 30 segundos: la ruta de respaldo (distancia administrativa 20) se activa sola. Si no lo hace, probá ambos carriers:

   ```text
   ping 203.0.113.1
   ping 198.51.100.1
   ```

**Síntoma: el servidor de archivos no responde por Internet (web/FTP).**

1. Confirmá la publicación activa:

   ```text
   R1-EDGE# show ip nat translations | include 10.10.99.11
   ```

   **Criterio:** las dos entradas estáticas (puertos 80 y 21 hacia `203.0.113.3`).
2. Probá desde la propia planta al `10.10.99.11`: si funciona dentro y no fuera, el problema es del carrier o del firewall, no del servidor.

## `ASA-MDF` (firewall perimetral)

**Síntoma: el servidor de archivos dejó de publicarse.**

1. Mirá los contadores de la ACL perimetral:

   ```text
   ASA-MDF# show access-lists FW-OUT-IN
   ```

   **Criterio:** los permisos `www` y `ftp` hacia `10.10.99.11` acumulan *matches*.
2. Si los contadores no avanzan, el tráfico no llega: volvé al procedimiento de `R1-EDGE` (paso 1: ruta y NAT).
3. Si los contadores avanzan pero el servicio no responde, revisá el servidor (`SRV-ARCHIVOS`, 10.10.99.11) desde la VLAN 99.

**Síntoma: desde el firewall no hay ruta a la planta.**

```text
ASA-MDF# show ip route 10.10.0.0
```

**Criterio:** `10.10.0.0/16 [1/0] via 172.16.0.1` (hacia `R1-INTERVLAN`).

## Switches de acceso (`SW-ADM-A` … `SW-BASCU`)

**Síntoma: un puerto de PC queda `err-disabled`.**

1. Identificá el puerto y su causa:

   ```text
   SW-ADM-A# show spanning-tree inconsistentports
   SW-ADM-A# show interfaces status err-disabled
   ```

2. Causa típica: `bpduguard` detectó un switch enchufado en un puerto de acceso. Desenchufá el equipo ajeno.
3. Reabilitalo:

   ```text
   configure terminal
   interface <puerto>
    shutdown
    no shutdown
   end
   copy running-config startup-config
   ```

**Síntoma: el switch no responde al ping de gestión.**

1. Verificá su SVI y su puerta de enlace:

   ```text
   SW-ADM-A# show ip interface brief
   SW-ADM-A# show run | include default-gateway
   ```

   **Criterio:** `Vlan99` con su IP (`.21` en adelante) e `ip default-gateway 10.10.99.1`.

::: {custom-style="Advertencia" .advertencia}
**⚠ Advertencia.** Si falta `ip default-gateway 10.10.99.1`, el switch tiene IP pero no responde a nada fuera de su VLAN. Es el error más común al mover configuraciones entre equipos.
:::

# Capturas de operación en Packet Tracer

::: {custom-style="Placeholder" .placeholder}
**📸 [PLACEHOLDER CAPTURA 6]** — Topología completa en la vista de trabajo de Packet Tracer, con la simulación detenida. Anotar con recuadro rojo los 4 enlaces de respaldo.
:::


::: {custom-style="Placeholder" .placeholder}
**📸 [PLACEHOLDER CAPTURA 7]** — Prueba de corte de enlace: panel de simulación con el PDU ICMP en tránsito después de desconectar `D-05` (usar la herramienta de simulación de PT). Flecha roja sobre el enlace `D-06` ya activo.
:::


::: {custom-style="Placeholder" .placeholder}
**📸 [PLACEHOLDER CAPTURA 8]** — CLI de un switch de acceso con `show interfaces description | include PM-` mostrando las etiquetas `PM-…` de sus puertos.
:::


::: {custom-style="Placeholder" .placeholder}
**📸 [PLACEHOLDER CAPTURA 9]** — Tabla `show ip route` de `R1-EDGE` con recuadro sobre las dos rutas por defecto (AD 1 y AD 20).
:::


# Plan de mantenimiento preventivo

| Tarea | Frecuencia | Herramienta | Responsable |
|---|---|---|---|
| Chequeo matutino de estado (6 pasos) | diaria | CLI, bitácora | Operador de turno |
| Respaldo de las 16 configuraciones | semanal | `show running-config` → archivo | Operador de turno |
| Verificación de etiquetado | mensual | `show interfaces description` | Soporte técnico |
| Limpieza de racks y revisión de LEDs | mensual | inspección física | Mantenimiento |
| Prueba de failover (corte simulado de un enlace de respaldo) | trimestral | simulación / desconección controlada | Soporte técnico |
| Prueba de failover de carrier (bajar carrier A) | semestral | coordinación con carrier | Jefe de redes |
| Revisión de discos/servidores y actualizaciones | semestral | GUI de los servidores | Soporte TI |
| Auditoría completa con checklist de aceptación | anual | `05_Anexos/Checklist_Verificacion.pdf` | Jefe de redes |

# Procedimientos de recuperación ante fallos

## Backup de configuraciones

1. **Semanales:** seguir el procedimiento de respaldo (16 archivos por fecha).
2. **Antes de cualquier cambio mayor:** exportar las 16 configuraciones y archivarlas con el motivo del cambio.
3. En Packet Tracer: guardar el archivo de trabajo del proyecto (`.pkt`) tras cada ventana de cambios.

## Restauración de una configuración

1. Conectate por consola al equipo afectado.
2. Entrá al modo de configuración y pegá el contenido del respaldo correspondiente, **de una sola vez**:

   ```text
   enable
   configure terminal
   ! pegar aquí el contenido completo del archivo de respaldo
   end
   copy running-config startup-config
   ```

3. Verificá con `show running-config` que el hostname y los enlaces clave coincidan con el respaldo.
4. Registre la restauración en ticket (qué archivo, de qué fecha, qué equipo).

::: {custom-style="Advertencia" .advertencia}
**⚠ Advertencia.** Un respaldo viejo restaura direcciones viejas. Verificá la fecha del archivo antes de pegarlo: si tiene más de una semana, compará al menos IP de gestión, SVIs y rutas con el informe As-Built antes de aplicarlo.
:::

## Recuperación con RSTP (corte de enlace)

1. Si se corta un enlace principal, **no intervengas**: RSTP reconverge en 2 a 6 segundos.
2. Confirmá el camino activo:

   ```text
   show spanning-tree vlan <vlan>
   ```

3. Al reparar el enlace, no lo reconectes a ciegas: esperá a que el chequeo matutino confirme que el respaldo volvió a estado `Altn BLK` (bloqueado).
4. Abrí ticket indicando el enlace, la hora del corte y la duración de la degradación (si la hubo).

## Recuperación de salida a Internet (falla de carrier)

1. Confirmá en `R1-EDGE` con `show ip route 0.0.0.0` qué carrier está activo.
2. Si es el respaldo, la red funciona con el otro carrier: documentá el evento; no hace falta acción.
3. Al restablecerse el principal, la ruta AD 1 recupera el camino solo; verificá con el mismo comando.

# Anexo A — Plantilla de tickets

| Campo | Contenido |
|---|---|
| N.° de ticket | TICK-AAAA-NNN |
| Fecha y hora | |
| Reportado por | |
| Equipo afectado | (hostname de los 16 o equipo final) |
| Síntoma observado | (en lenguaje del usuario) |
| Diagnóstico técnico | (comando usado y salida relevante) |
| Acción tomada | |
| Configuración modificada | (sí/no — adjuntar respaldo previo) |
| Resultado de verificación | (qué comando confirma la solución) |
| Cerrado por / fecha | |

# Anexo B — Plantilla de bitácora diaria

| Fecha | Paso | Equipo | Resultado esperado | Resultado real | Observaciones |
|---|---|---|---|---|---|
| | Chequeo 1 — enlaces | SW-CORE-MDF | todos `up/up` | | |
| | Chequeo 2 — VLANs | SW-CORE-MDF | 7 VLANs activas | | |
| | Chequeo 3 — RSTP raíz | SW-CORE-MDF | `This bridge is the root` | | |
| | Chequeo 4 — inconsistentports | SW-CORE-MDF | sin salida | | |
| | Chequeo 5 — DHCP | R1-INTERVLAN | bindings en .100–.199 | | |
| | Chequeo 6 — salida a Internet | R1-EDGE | ping OK + NAT activo | | |
