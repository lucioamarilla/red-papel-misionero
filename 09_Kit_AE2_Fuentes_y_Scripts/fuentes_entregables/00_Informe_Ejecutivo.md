---
title: "Informe Ejecutivo"
subtitle: "Red de Datos y Cableado Estructurado — Proyecto «Papel Misionero»"
author: "Lucio Amarilla"
date: "7 de octubre de 2026"
---

| Dato | Valor |
|---|---|
| Cliente | Papel Misionero |
| Versión | 1.0 — Aprobado |
| Alcance | Diseño, instalación y puesta a marcha de la red de datos de la planta |
| Herramienta de diseño y verificación | Cisco Packet Tracer (la implementación final es sobre el hardware físico del proyecto) |

```{=openxml}
<w:p><w:r><w:br w:type="page"/></w:r></w:p>
```

```{=html}
<div class="salto-pagina"></div>
```

# Resumen ejecutivo

Se diseñó e implementó la red de datos que conecta los 8 edificios de la planta: **19 equipos de red, 135 puestos de trabajo, 1.540 metros de fibra óptica y 159 enlaces** documentados uno por uno. La red segmenta el tráfico en 7 redes independientes (oficina, producción, cámaras, telefonía, Wi-Fi, gestión y datos generales), tiene **cuatro caminos de respaldo** que conmutan solos ante un corte, y sale a Internet por **dos carriers independientes** con failover automático. Presupuesto referencial: **USD 26.300**, con el 62% en hardware y el 27% en cableado. La puesta a marcha está secuenciada en **9 semanas**.

# Objetivos y alcance

- **Segmentar** el tráfico de la planta en redes por función: oficina, producción, cámaras, telefonía, Wi-Fi y gestión.
- **Blindar la conectividad**: si se corta un enlace principal, la red reconverge en menos de 6 segundos sin intervención humana.
- **Duplicar la salida a Internet**: dos carriers conmutables; si cae el principal, el tráfico sale por el respaldo.
- **Identificar cada circuito**: etiqueta numerada en la roseta, en la patchera y en el switch — 270 etiquetas en total.
- **Dejar todo documentado**: configuraciones, planillas de puertos y este paquete de entrega.

Alcance: 8 edificios, 7 segmentos de red, 19 equipos de red, 135 puestos, cableado estructurado de cobre y fibra, y la documentación completa de la obra.

Aclaración de alcance: el caso se modela y verifica en Cisco Packet Tracer, pero la configuración final se aplica sobre los dispositivos físicos definidos al inicio del proyecto.

# Beneficios esperados

**Rendimiento.** El tráfico entre edificios viaja por fibra dedicada (9 tramos del backbone, hasta 245 m cada uno) y la conmutación ante fallos pasó de media minuto a pocos segundos. Cada segmento de red lleva sólo su propio tráfico: menos congestionamiento en las horas pico de la oficina central.

**Seguridad.** El perímetro tiene firewall con lista explícita de servicios permitidos (sólo web y FTP del servidor de archivos hacia el exterior), y las cámaras, los teléfonos y la Wi-Fi viven en redes separadas: un incidente en una no se propaga a las otras. La salida a Internet se traduce por NAT en el router de borde.

**Escalabilidad.** El switch core quedó con 9 puertos libres y el diseño de direccionamiento (redes /24 por área) admite sumar puestos, cámaras o AP sin rediseñar nada. Sumar un edificio nuevo es un ducto, un switch y una fila en la planilla.

# Indicadores del proyecto

Los tres gráficos siguientes resumen el presupuesto, la mejora respecto del diseño anterior (AE1) y la distribución de los equipos por red.

![Figura 1. Distribución del presupuesto por rubro. Cifras referenciales estimadas sobre los volúmenes del proyecto (19 equipos de red, 1.540 m de fibra, 159 enlaces, ~120 horas de obra).](fig/presupuesto.png)

![Figura 2. Mejora estimada del rendimiento y la protección: antes (diseño AE1) vs. después (AE2). La convergencia ante cortes se mide en segundos: menos es mejor.](fig/antes_despues.png)

![Figura 3. Uso de VLANs (segmentos de red) por área, en cantidad de equipos conectados.](fig/vlans_area.png)

# Cronograma resumido

![Figura 4. Cronograma resumido del proyecto: 9 semanas desde el diseño hasta la entrega de la documentación.](fig/gantt.png)

| Semana | Hito |
|---|---|
| 1–2 | Diseño, planificación y aprobación |
| 3–4 | Adquisición de material y desbaje de fibra |
| 5–6 | Cableado estructurado y terminación |
| 7 | Instalación, configuración y etiquetado |
| 8 | Pruebas de aceptación y ajustes |
| 9 | Puesta en marcha y entrega documental |

# Conclusiones y próximos pasos

- La red queda **documentada al 100%**: cada cable, cada puerto, cada configuración y cada etiqueta tienen su registro en este paquete.
- Los tres problemas detectados en las configuraciones originales fueron **corregidos y documentados** (acceso remoto en dos equipos y NAT de salida dual-carrier).
- La verificación se ejecuta con el **checklist de puesta a marcha** incluido en los anexos: pruebas de conectividad, redundancia, DHCP y salida a Internet, una por una.

**Próximos pasos:**

1. Ejecutar el checklist de verificación en sitio, en el orden indicado.
2. Imprimir y aplicar las 270 etiquetas según el procedimiento del anexo.
3. Capacitar al personal de operación con el Manual de Operación y Mantenimiento de este paquete.
4. Programar el mantenimiento preventivo mensual de la sala de comunicaciones.
