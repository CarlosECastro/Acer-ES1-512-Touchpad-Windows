# Touchpad ELAN0501 (I2C-HID) no detectado en Windows 11 IoT Enterprise sobre Intel Bay Trail: diagnóstico y resolución mediante instalación manual del controlador Intel Serial IO I2C (Acer Aspire ES1-512)

**Autor:** Carlos E. Castro (GitHub: [@CarlosECastro](https://github.com/CarlosECastro))  
**Versión:** 1.0, 20 de diciembre de 2026 · **Tipo:** informe técnico / caso de estudio (sin revisión por pares)  
**Estado de la evidencia:** un solo equipo (n = 1); resultado final reportado por el autor, sin captura posterior a la intervención (ver §6)

**Palabras clave:** HID sobre I2C, touchpad, ELAN0501, Intel Bay Trail, Serial IO, ACPI\80860F41, Windows 11 IoT Enterprise, Acer Aspire ES1-512, controladores heredados.

---

## Resumen

En una Acer Aspire ES1-512 (Intel Celeron N2940, BIOS Insyde H2O V1.06) con Windows 11 IoT Enterprise instalado desde cero, el touchpad no aparece en el Administrador de dispositivos, mientras que una sesión de Ubuntu en el mismo equipo lo detecta sin configuración. Mediante comparación entre sistemas operativos y consultas de solo lectura con PowerShell se identificó que el touchpad es un dispositivo HID sobre I2C (`ELAN0501:00 04F3:300B`) conectado al controlador I2C `ACPI\80860F41\1` de Intel Bay Trail, y que dicho controlador figuraba en estado «OK» pero con el campo `Service` vacío, es decir, sin ningún driver de función enlazado. Se descartaron tres hipótesis alternativas: la ausencia de los drivers GPIO (instalarlos no bastó), la ruta heredada PS/2 (no disponible en el asistente de hardware) y el modo «Basic» del BIOS (la opción no existe en V1.06). Tras la instalación manual, por archivo INF y sin ejecutar el instalador, del driver Intel Serial IO (I2C) del paquete de Acer para Windows 10 indicado en el procedimiento (identificado a posteriori en la carpeta de descargas del autor), el autor reportó que el touchpad funcionaba; el archivo `iaioi2ce.inf` de ese paquete declara compatibilidad con `ACPI\80860F41`. El resultado es consistente con la arquitectura documentada por Microsoft, en la que `HIDI2C.sys` depende de un driver de controlador I2C aportado por el fabricante del silicio. Se documentan las limitaciones: un solo equipo, origen de terceros del paquete de drivers, ausencia de evidencia fotográfica posterior a la solución y necesidad de los drivers GPIO no probada de forma aislada.

## Abstract

On an Acer Aspire ES1-512 (Intel Celeron N2940, Insyde H2O BIOS V1.06) running a clean install of Windows 11 IoT Enterprise, the touchpad is not detected, while Ubuntu detects it out of the box. Cross-OS comparison and read-only PowerShell queries showed that the touchpad is an HID-over-I2C device (`ELAN0501:00 04F3:300B`) attached to Intel Bay Trail I2C controller `ACPI\80860F41\1`, which was reported as «OK» but had an empty `Service` field (no function driver bound). Three alternative hypotheses were ruled out: missing GPIO drivers (installing them was not sufficient), the legacy PS/2 path (not offered by the Add Hardware wizard) and BIOS «Basic» touchpad mode (option absent in V1.06). After manually installing Intel's Serial IO (I2C) INF from the Acer Windows 10 package named in the procedure (identified afterwards in the author's downloads folder), without running its installer, the author reported the touchpad worked; that package's `iaioi2ce.inf` declares support for `ACPI\80860F41`. The result is consistent with Microsoft's documented HID-I2C driver stack. Limitations are stated: a single machine, third-party hosting of the driver package, no post-fix screenshot, and GPIO necessity not tested in isolation.

---

## 1. Introducción

Muchos portátiles de bajo costo con SoC Intel Bay Trail (Celeron/Pentium serie N y J, c. 2013–2015) incorporan touchpads que no se comunican por PS/2, sino por **HID sobre I2C**. Cuando se instala un Windows moderno en estos equipos, el sistema trae de serie los drivers genéricos de HID, pero no necesariamente el driver del **controlador I2C** del chipset, que es específico de Intel. La consecuencia es que el usuario ve un touchpad inexistente, sin ningún dispositivo de touchpad que oriente la búsqueda; las únicas advertencias visibles (los GPIO) apuntan en otra dirección.

Este informe documenta un caso concreto (Acer Aspire ES1-512) y propone un procedimiento reproducible. Su valor práctico es doble: (i) ofrece un criterio de diagnóstico de dos comprobaciones que permite saber si un equipo tiene este mismo problema (§7, Figura 11) y (ii) describe una vía de solución sin cambiar el BIOS y sin ejecutar el instalador heredado del fabricante, que falla en este tipo de equipos.

**Nota sobre novedad.** El autor considera que no encontró una guía equivalente para este modelo, pero la búsqueda fue limitada (§6.3), por lo que **no se afirma prioridad** sobre la solución. Se afirma únicamente que el procedimiento fue verificado por el autor en su propio equipo.

## 2. Antecedentes técnicos

**HID sobre I2C.** Es un protocolo especificado por Microsoft para que dispositivos de entrada simples (touchpads, teclados, pantallas táctiles, sensores) se comuniquen con el anfitrión por bus I2C [3]. Windows lo soporta desde Windows 8 mediante el driver incluido `HIDI2C.sys`, que forma parte de las ediciones cliente [1][5].

**Pila de drivers.** Según la documentación de Microsoft, la pila HID-I2C se compone de componentes de Microsoft y de componentes del fabricante del silicio. Entre estos últimos se encuentran el **driver del controlador I2C**, que expone la interfaz SPB (Simple Peripheral Bus) para leer y escribir, y el **driver del controlador GPIO**, que entrega las interrupciones del dispositivo [1]. `HIDI2C.sys` solo se carga cuando ACPI enumera el dispositivo y existe un identificador compatible que lo asocie con el INF correspondiente [2].

**El touchpad ELAN0501.** El identificador ACPI `ELAN0501` corresponde a touchpads Elan conectados por I2C. Un reporte de Kernel.org sobre otro portátil Acer muestra un touchpad `ELAN0501` enlazado por Linux como «I2C HID» mediante `hid-multitouch` [6], es decir, un dispositivo HID sobre I2C estándar.

**Intel Bay Trail.** En el SoC de este equipo, el controlador I2C aparece en Windows con el ID de hardware `ACPI\80860F41` y el nombre «…Serial IO (SIO) – I2C Port 1 – 0F41». Sin un driver de función, el nodo existe y reporta «OK», pero no sirve el bus.

## 3. Materiales y métodos

### 3.1 Equipo y software

| Elemento | Valor |
|---|---|
| Equipo | Acer Aspire ES1-512 (C1F8) |
| Procesador | Intel Celeron N2940 @ 1.83 GHz (Bay Trail) |
| BIOS | Insyde H2O, V1.06; GOP 7.2.1003; arranque UEFI (Figura 1) |
| Almacenamiento | Acer SSD SA100 240 GB |
| SO afectado | Windows 11 IoT Enterprise, instalación limpia (compilación no registrada) |
| SO de contraste | Sesión de Ubuntu (versión y kernel no registrados) |
| Touchpad | `ELAN0501:00 04F3:300B` (VID 04F3, PID 300B) |

![Figura 1](evidence/ev02_bios_v106.jpg)

*Figura 1. Pantalla «Information» del BIOS: Celeron N2940, V1.06, GOP 7.2.1003, producto Aspire ES1-512. Se taparon el número de serie, el UUID y el serial del SSD.*

### 3.2 Procedimiento de diagnóstico

1. Se comparó el comportamiento en Ubuntu y Windows.
2. En Ubuntu se leyó `/proc/bus/input/devices` filtrando por `touchpad|synaptics|elan` (`scripts/diagnostico-linux.sh`).
3. En Windows se enumeraron los dispositivos ACPI presentes y el estado del controlador `ACPI\80860F*` con `Get-PnpDevice` (`scripts/diagnostico-windows.ps1`). Todas las consultas son de solo lectura.
4. Se evaluaron cuatro hipótesis en orden (§4.2).
5. La intervención y la verificación final las realizó el propio autor sobre el equipo; el asistente (Claude, de Anthropic) orientó el diagnóstico y verificó la factibilidad de cada paso en fuentes públicas antes de proponerlo. Las fotografías fueron tomadas por el autor con un teléfono.

### 3.3 Fuentes de drivers consultadas

Catálogo de Microsoft Update (búsquedas `INT33FC`, `80860F41`, `ACPI\80860F41`, «Intel Serial IO I2C Controller»), página oficial de soporte de Acer para el ES1-512, Intel Download Center («Intel Serial IO Driver for Windows 10») y listados de terceros [7][8][9][12][13][14].

## 4. Resultados

### 4.1 Observaciones

**O1. En Windows no existe ningún dispositivo de touchpad.** El Administrador de dispositivos muestra tres «Dispositivo desconocido» en «Otros dispositivos» (Figura 2), pero ninguno es el touchpad. La enumeración ACPI solo contiene, como dispositivo de entrada, un «Teclado PS/2 estándar» (Figura 3).

![Figura 2](evidence/ev01_dispositivos_desconocidos.jpg)

*Figura 2. Administrador de dispositivos antes de instalar los GPIO: tres «Dispositivo desconocido».*

![Figura 3](evidence/ev04_powershell_acpi.jpg)

*Figura 3. `Get-PnpDevice -PresentOnly | ? InstanceId -like 'ACPI\*'`: no hay touchpad; el único dispositivo de entrada es «Teclado PS/2 estándar».*

**O2. Los tres desconocidos eran los controladores GPIO `ACPI\INT33FC\1`, `\2` y `\3`** (Figura 4). Se instalaron desde el Catálogo de Microsoft Update y pasaron a mostrarse como «GPIO Controller» (Figura 5). El touchpad siguió sin aparecer. Esas tres advertencias eran lo único visible en el Administrador de dispositivos y apuntaban a una causa que no explicaba el síntoma.

![Figura 4](evidence/ev08_gpio_instanceid.jpg)

*Figura 4. Identificadores `ACPI\INT33FC\1`, `\2` y `\3`, con nombre vacío (recorte de una captura mayor para omitir datos ajenos).*

![Figura 5](evidence/ev03_dispositivos_sistema_gpio.jpg)

*Figura 5. «Dispositivos del sistema» tras instalar los GPIO: tres «GPIO Controller» y, entre otros, «Serial IO (SIO) – I2C Port 1 – 0F41».*

**O3. En Ubuntu el touchpad está en un bus I2C.** `/proc/bus/input/devices` lista dos entradas con `Bus=0018 Vendor=04f3 Product=300b`, `Phys=i2c-ELAN0501:00` y `Sysfs=/devices/platform/80860F41:00/i2c-0/i2c-ELAN0501:00/0018:04F3:300B.0001/...` (Figura 6; transcripción en el Apéndice A). Una entrada se presenta como «Mouse» (`input7`) y otra como «Touchpad» (`input8`), con la misma ruta física `Phys`. Esto identifica el controlador padre: `80860F41`.

![Figura 6](evidence/ev06_ubuntu_elan0501.jpg)

*Figura 6. Ubuntu: `/proc/bus/input/devices` (foto rotada para facilitar la lectura).*

**O4. El controlador I2C existe en Windows pero sin driver de función.** La consulta `Get-PnpDevice … -like 'ACPI\80860F*'` devolvió `ACPI\80860F41\1`, `Status: OK`, `Problem: CM_PROB_NONE` y `Service` vacío (Figura 7).

![Figura 7](evidence/ev05_powershell_service_vacio.jpg)

*Figura 7. Consulta `ACPI\80860F*` (transcripción en el Apéndice A).*

**O5. El asistente «Agregar hardware heredado» no ofrece una ruta PS/2.** Tras recorrer la lista completa de clases (Figura 8), no existe la clase «Mouse y otros dispositivos señaladores»; la lista pasa de «Módems» a «Neural processors» (captura 5). El autor reportó además que, con un mouse USB conectado, tampoco apareció esa opción.

![Figura 8](evidence/ev07_asistente_hardware_heredado.jpg)

*Figura 8. Lista completa de clases del asistente en seis capturas consecutivas (1 a 6).*

**O6. El BIOS V1.06 no ofrece ajuste de touchpad.** Según el reporte del autor, no existe la opción «Touchpad: Basic/Advanced» que otros usuarios describen en BIOS más recientes [10]. La Figura 1 solo documenta la pestaña «Information»; no hay captura de la pestaña «Main».

### 4.2 Hipótesis y resultado

![Figura 9](figures/fig2_hipotesis.png)

*Figura 9. Hipótesis evaluadas. H1–H3 no condujeron a una solución; H4 es consistente con la evidencia y con la intervención.*

| ID | Hipótesis | Prueba | Resultado |
|:--|:--------------|:-----------------------------|:------------|
| H1 | Faltan drivers GPIO (`INT33FC`) | Instalación desde Microsoft Update Catalog | Los tres se instalan; el touchpad **no** aparece (O2). No suficiente |
| H2 | Ruta heredada PS/2 | Recorrido del asistente de hardware heredado | La clase «Mouse» no existe (O5). Descartada |
| H3 | Modo «Basic» en BIOS | Revisión del BIOS V1.06 | Opción inexistente (O6). Actualizar a V1.15 no se probó |
| H4 | Falta el driver de función del controlador I2C `80860F41` | Consulta `Service` + instalación manual del INF | `Service` vacío (O4); tras la instalación manual, el touchpad funciona (reportado, sin captura) |

### 4.3 Mecanismo propuesto

![Figura 10](figures/fig1_pila_i2c_hid.png)

*Figura 10. Pila de componentes en Linux (observada), en Windows antes de la intervención y después. La columna «después» refleja el resultado reportado por el autor, no una captura.*

El mecanismo propuesto es el siguiente. Sin driver de función para `ACPI\80860F41`, el bus I2C no está operativo; el dispositivo hijo `ACPI\ELAN0501` no llega a enumerarse y, por tanto, `HIDI2C.sys` nunca se carga. Es una **inferencia a partir de la documentación de Microsoft [1][2]** y de la observación O4, no una medición directa: no se capturó el árbol de dispositivos ni el estado de `ACPI\ELAN0501` después de la solución.

### 4.4 Intervención

El procedimiento indicado al autor fue instalar manualmente, por Administrador de dispositivos → Actualizar controlador → Elegir en una lista → Usar disco, el INF de I2C del paquete «Intel Serial IO» de Acer para Windows 10 (versión 604.10135.1001.53001, 3.4 MB, fechado 18/08/2015; el paquete figura asociado al ES1-512 en un listado de terceros [7]), **sin ejecutar `Setup.exe`**, y reiniciar. Después de hacerlo, el autor reportó que el touchpad funcionaba. **El autor no registró en el momento qué archivo instaló;** el paquete se identificó después, en su carpeta de descargas, y se inspeccionó:

| Dato | Valor |
|:--|:----------|
| Archivo | `IO Drivers_Intel_604.10135.1001.53001_W10x64_A.zip` (3 610 557 bytes) |
| SHA-256 del zip | `071c2cb6845170a4b09c9505e93024402287c94f9828a60a9cd42bec74fb3cb1` |
| Descargado | 20/12/2026 (fecha del archivo en el equipo del autor; el autor confirmó que es el paquete que usó) |
| Contenido (carpeta `Win10/`) | `iaioi2ce.inf/.sys/.cat` (controlador I2C) y `iaiogpioe.inf/.sys/.cat` (GPIO); en la raíz, `SetupSerialIO.exe` |
| `iaioi2ce.inf` | `DriverVer=11/13/2014,604.10135.1001.53001`; IDs de hardware: `ACPI\80860F41` y `ACPI\VEN_8086&DEV_0F41` (revisiones 0002 a 0004) |
| `iaiogpioe.inf` | `DriverVer=12/17/2014,604.10135.1001.55518`; IDs: `ACPI\INT33FC` y `ACPI\INT33B2` |
| Catálogos `.cat` | Cadena de certificados presente: «Microsoft Windows Hardware Compatibility Publisher» → «Microsoft Windows Third Party Component CA 2012» → «Microsoft Root Certificate Authority 2010» |
| SHA-256 `iaioi2ce.inf` | `40d4ccda1c3c8cb612b89f45ee19f18369de160aa2e65f3e57473330fffc71e6` |
| SHA-256 `iaioi2ce.sys` | `24654f998d7e59acaa141416051cab4bd056b796cc85bda16594fd5b12a1c9cc` |
| SHA-256 `iaioi2ce.cat` | `9f3fc1738ac6cc9cba4371df1a853e5041e4a85c723a3fd9ef2b92db7910f6a6` |

El INF de I2C del paquete incluye de forma explícita el ID `ACPI\80860F41`, lo que respalda que es el driver apropiado para el controlador observado en O4. La relación con el resultado sigue siendo **probable pero no documentada**: no se capturó qué INF eligió el autor en el asistente. El paquete incluye además un INF de GPIO para `INT33FC`, alternativa al driver del Catálogo de Microsoft Update que sí se usó para los GPIO (O2).

**Alcance de la verificación del paquete.** Se leyeron los INF y los certificados de los catálogos; **no** se validó criptográficamente que cada `.cat` corresponda a los archivos ni que la firma sea vigente, algo que Windows comprueba al instalar. El hash corresponde a la copia que el autor tenía en su equipo, no a una copia certificada por Acer.

El instalador del paquete (`Setup.exe`) se evitó deliberadamente: otros usuarios reportan que falla en equipos de este tipo con «system not supported» y error 1603 [10] y «Platform not supported» [11].

## 5. Discusión

**Coherencia con la documentación.** La ausencia del driver del controlador I2C explica por qué el touchpad no aparecía ni con advertencia: lo que faltaba no era el driver de un dispositivo visible, sino el de su bus. Las únicas advertencias (los GPIO) eran un falso indicio. Esto distingue el caso de los fallos típicos de HID-I2C que Microsoft describe (descriptor inválido, ASL incorrecto), que ocurren *después* de que el driver del controlador cargó [4].

**Papel de los drivers GPIO.** Microsoft indica que la interrupción del dispositivo llega por GPIO [1]. Es por tanto plausible que los tres controladores `INT33FC` fueran un requisito previo, pero **no se probó**: se instalaron antes que el driver I2C y no se hizo una prueba de ablación. Hasta que alguien lo verifique, el procedimiento recomienda instalar ambos.

**Qué no se resolvió.** No se descartó de forma independiente que el BIOS ocultara el dispositivo a Windows (prueba propuesta: volcar la DSDT desde Linux). El resultado final hace poco probable esa causa, pero no la excluye como causa concurrente.

**Por qué el hallazgo fue difícil de encontrar.** (a) Acer ya no publica el paquete de IO para este modelo; su página de soporte solo lista Windows 10 y, en la consulta del autor, únicamente «Quick Access» [12] (consulta del 20/12/2026). (b) En el Catálogo de Microsoft Update no se encontró un driver I2C para `80860F41` con las búsquedas listadas en §3.3. (c) El instalador de Acer rechaza el sistema, de modo que la vía obvia falla. (d) No aparece ningún dispositivo de touchpad, y las advertencias visibles apuntan a los GPIO.

## 6. Limitaciones y amenazas a la validez

1. **n = 1.** Un solo equipo, un solo SO. No se generaliza a otros modelos Bay Trail (por ejemplo ES1-311, ES1-411), aunque se citan reportes de síntomas parecidos [11].
2. **Sin evidencia posterior a la solución.** El estado «funciona» es un reporte del autor. No hay captura del Administrador de dispositivos, de `Service` ni del dispositivo I2C HID después de la instalación.
3. **Origen del paquete.** El paquete de Acer solo se localizó en espejos de terceros [7][8]. Se registró su SHA-256 (§4.4) y se leyó su cadena de certificados, pero no se pudo compararlo con una copia publicada por Acer, y este repositorio **no redistribuye ningún binario**. Quien lo repita debe comprobar la firma del `.cat` (§7 paso 3).
4. **Identificación exacta del archivo.** El paquete se identificó a posteriori (§4.4); lo que sigue sin registrarse es qué INF eligió el autor en el asistente y la versión mostrada en Propiedades → Controlador.
5. **Datos del software incompletos.** No se registró la compilación de Windows 11 ni la versión de Ubuntu o su kernel.
6. **Búsqueda de prioridad limitada.** La búsqueda de soluciones previas se hizo en las fuentes de §3.3 y en foros de Acer y OzBargain; no es una revisión sistemática. «No encontrada» no es lo mismo que «no existe».
7. **Fotografías de pantalla.** Las evidencias son fotos de un teléfono (reflejos, distorsión); se transcribe el texto relevante en el Apéndice A.
8. **Riesgos de instalar un driver antiguo.** Un driver de 2015 no está firmado para Windows 11; aunque funcionó aquí, otros equipos podrían requerir cambios de configuración de seguridad que este informe no evalúa.

## 7. Procedimiento reproducible

![Figura 11](figures/fig3_arbol_decision.png)

*Figura 11. Árbol de decisión para saber si un equipo tiene el mismo problema.*

> **Advertencia.** Procedimiento comunitario, sin soporte oficial de Acer, Intel ni Microsoft. Se aplica bajo la responsabilidad de quien lo ejecuta. Cree primero un punto de restauración.

**Verificación previa (solo lectura).**

1. En Linux: `scripts/diagnostico-linux.sh`. Debe aparecer `ELAN0501` y `Phys=i2c-…`.
2. En Windows, PowerShell como administrador: `scripts/diagnostico-windows.ps1`. Debe verse `ACPI\80860F41` con `Service` vacío y no debe haber ningún `ACPI\ELAN0501`.

**Instalación.**

1. *(Si hay «Dispositivo desconocido» con `ACPI\INT33FC`)* instalar desde Microsoft Update Catalog los «GPIO Controller» cuyo ID de hardware incluya `acpi\int33fc`.
2. Obtener el paquete de IO de Intel para Windows 10 de 64 bits correspondiente al equipo (en este caso, `io_drivers_intel_604.10135.1001.53001_w10x64_a.zip`, listado para el ES1-512 [7]).
3. Extraerlo en una carpeta nueva (usar la subcarpeta `Win10/`). **No ejecutar `SetupSerialIO.exe`.** Verificar la firma: clic derecho en el `.cat` → Propiedades → *Firmas digitales*. Debe constar Intel o Microsoft Windows Hardware Compatibility Publisher; si no tiene firma, **no instalar**. Registrar el SHA-256 del zip descargado y compararlo con el de §4.4 (`071c2cb6…cb1`); si difiere, el archivo no es el mismo.
4. Administrador de dispositivos → *Dispositivos del sistema* → clic derecho en «…Serial IO (SIO) – I2C Port 1 – 0F41» → *Actualizar controlador* → *Buscar en mi equipo* → *Elegir en una lista* → *Usar disco* → seleccionar `iaioi2ce.inf` (controlador I2C) → elegir el controlador I2C de Intel Serial IO → *Siguiente*.
5. **Reiniciar** (no apagar).
6. Comprobar que aparece un dispositivo I2C HID en *Dispositivos de interfaz humana* y que el puntero responde.

**Reversión.** Administrador de dispositivos → clic derecho en el controlador → *Propiedades* → *Controlador* → *Revertir*, o restaurar el punto de restauración.

## 8. Conclusiones

1. El touchpad ELAN0501 de la Acer Aspire ES1-512 es un dispositivo HID sobre I2C colgado del controlador Intel Bay Trail `80860F41`.
2. En Windows 11 IoT, el controlador figuraba sin driver de función (`Service` vacío). Es la anomalía observada que mejor explica la ausencia del touchpad, y la instalación manual de un driver I2C coincide con el restablecimiento del funcionamiento reportado por el autor (sin captura posterior).
3. Instalar los GPIO, usar la vía PS/2 o buscar un ajuste de BIOS no fueron suficientes o no estaban disponibles.
4. Un diagnóstico de dos comprobaciones (§7) permite identificar el caso sin modificar el sistema.

## 9. Trabajo pendiente y datos por confirmar

Estos puntos **no fueron registrados** y se dejan explícitos para no inducir a error:

- INF exacto elegido en el asistente (se presume `iaioi2ce.inf`, no documentado): _por confirmar_
- Versión del driver mostrada en Propiedades → Controlador: _pendiente_
- Validación de firma por Windows al instalar (mensaje o ausencia de advertencia): _pendiente_
- Compilación de Windows 11 y versión de Ubuntu/kernel: _pendiente_
- Captura posterior a la solución (dispositivo I2C HID y `Service` del controlador): _pendiente_
- Prueba de ablación: ¿funciona sin instalar los GPIO `INT33FC`? _pendiente_
- Efecto de actualizar el BIOS a V1.15 (reportado en foros [10], no verificado aquí): _no probado_
- Prueba en otros modelos Bay Trail: _no probado_

## Licencia

Texto del informe y diagramas originales (Figuras 9 a 11): CC BY 4.0. Scripts: MIT. **No** se licencia material de terceros: controladores, marcas, documentación citada, ni las capturas y fotografías de pantallas (Figuras 1 a 8 y carpeta `evidence/`), que se incluyen solo como evidencia documental. Los textos legales están en [`LICENSES/`](LICENSES/) y el alcance y las exclusiones en [`LICENSE`](LICENSE). Si eres titular de algún contenido y quieres que se retire, abre un *Issue*.

**Licencia del paquete de Intel.** El paquete de drivers es de Intel y se rige por el «Intel Software License Agreement (Final, Single User)» que incluye: permite usarlo en un equipo para uso personal o interno y prohíbe redistribuirlo, descompilarlo o desensamblarlo. Este repositorio no lo redistribuye; obténlo de una fuente de la que puedas confiar y revisa su firma (§7).

## Agradecimientos

El diagnóstico se realizó con asistencia de Claude (Anthropic), que orientó las consultas y la revisión de fuentes; la ejecución en el equipo, la fotografía de evidencias y la verificación del resultado son del autor.

## Referencias

1. Microsoft. *Architecture and overview for HID over the I2C transport*. <https://learn.microsoft.com/en-us/windows-hardware/drivers/hid/architecture-and-overview>
2. Microsoft. *Plug and play support and power management (HID over I2C)*. <https://learn.microsoft.com/en-us/windows-hardware/drivers/hid/plug-and-play-support-and-power-management>
3. Microsoft. *HID Over I2C Protocol Specification*, v1.0. <https://learn.microsoft.com/en-us/previous-versions/windows/hardware/design/dn642101(v=vs.85)>
4. Microsoft. *Troubleshooting common errors (HID over I2C)*. <https://learn.microsoft.com/windows-hardware/drivers/hid/troubleshooting-common-errors>
5. Microsoft. *Introduction to HID over I2C*. <https://msdn.microsoft.com/en-us/library/jj127208(v=vs.85)>
6. Kernel.org Bugzilla, bug 202503, *elan_i2c: touchpad stopped working on device with acpi id ELAN0501*. <https://bugzilla.kernel.org/show_bug.cgi?id=202503>
7. HelpDrivers. *Acer Aspire ES1-512, controladores*. <https://www.helpdrivers.com/notebooks/Acer/Aspire/Aspire_ES1-512/> (listado de terceros).
8. Softpedia. *Acer Aspire ES1-311 Intel Serial IO Driver 604.10135.1001.53001 for Windows 10 64-bit*. <https://drivers.softpedia.com/downloadTag/Aspire%20ES1-311> (espejo de terceros).
9. Treexy. *Intel Serial IO I2C ES0 Controller (ACPI\VEN_8086&DEV_0F41)*. <https://treexy.com/products/driver-fusion/database/system/intel/serial-io-i2c-es0-controller/>
10. Acer Community. Hilo sobre el instalador de IO y el BIOS del ES1-512. <https://community.acer.com/en/discussion/comment/332016>
11. OzBargain. Hilo sobre el Aspire ES1-411, «Platform not supported». <https://ozbargain.com.au/node/253656>
12. Acer. Página de soporte del Aspire ES1-512 (consultada el 20/12/2026). <https://www.acer.com/>
13. Microsoft. *Microsoft Update Catalog* (búsquedas del 20/12/2026). <https://www.catalog.update.microsoft.com/>
14. Intel. *Intel Serial IO Driver for Windows 10* (descarga 25601, v1.3, listado para Intel NUC; cobertura de Bay Trail no verificada). <https://www.intel.com/content/www/us/en/download/25601>

---

## Apéndice A. Transcripción de evidencias

Las fotografías las tomó el autor con un teléfono; se transcribe el texto relevante para facilitar la lectura y la búsqueda.

**Figura 7 (Windows, controlador I2C):**

```text
FriendlyName : Intel(R) Pentium(R) processor N- and J-series / Intel(R) Celeron(R)
               processor N- and J-series Serial IO (SIO) - I2C Port 1 - 0F41
InstanceId   : ACPI\80860F41\1
Status       : OK
Problem      : CM_PROB_NONE
Service      :
```

**Figura 6 (Ubuntu, segunda entrada):**

```text
I: Bus=0018 Vendor=04f3 Product=300b Version=0100
N: Name="ELAN0501:00 04F3:300B Touchpad"
P: Phys=i2c-ELAN0501:00
S: Sysfs=/devices/platform/80860F41:00/i2c-0/i2c-ELAN0501:00/0018:04F3:300B.0001/input/input8
H: Handlers=mouse1 event6
B: PROP=5   B: EV=1b   B: KEY=6420 10000 0 0 0 0   B: ABS=2e0800000000003
```

**Índice de archivos de evidencia**

| Archivo | Figura | Qué muestra |
|:--|:--|:--|
| `evidence/ev02_bios_v106.jpg` | 1 | BIOS V1.06 (datos personales tapados) |
| `evidence/ev01_dispositivos_desconocidos.jpg` | 2 | Tres dispositivos desconocidos |
| `evidence/ev04_powershell_acpi.jpg` | 3 | Dispositivos ACPI presentes |
| `evidence/ev08_gpio_instanceid.jpg` | 4 | IDs `INT33FC` (recorte) |
| `evidence/ev03_dispositivos_sistema_gpio.jpg` | 5 | Dispositivos del sistema tras GPIO |
| `evidence/ev06_ubuntu_elan0501.jpg` | 6 | Touchpad en Ubuntu |
| `evidence/ev05_powershell_service_vacio.jpg` | 7 | `Service` vacío |
| `evidence/ev07_asistente_hardware_heredado.jpg` | 8 | Clases del asistente de hardware heredado |

## Apéndice B. Privacidad y datos omitidos

Antes de publicar se retiraron o no se usaron: número de serie del equipo, UUID, serial del SSD (tapados en la Figura 1), nombre del equipo en Windows y seriales de memorias USB visibles en otras capturas (esas fotos **no** se incluyen; la Figura 4 es un recorte que los excluye). No se incluye ningún binario de controladores. El repositorio no contiene datos de ubicación ni cuentas.

## Apéndice C. Contenido del repositorio

| Ruta | Contenido |
|:--|:--|
| `README.md` | Este informe |
| `paper/informe-touchpad-elan0501.pdf` | Versión en PDF |
| `figures/` | Figuras 1–3 (diagramas) |
| `evidence/` | Fotografías (con datos personales tapados) |
| `scripts/` | Diagnóstico de solo lectura (Windows y Linux) y generador de figuras |
| `CITATION.cff` | Metadatos para citar |
| `LICENSE` | Alcance de las licencias y exclusiones de material de terceros |
| `LICENSES/` | Textos legales completos (CC BY 4.0 y MIT) |

## Cómo citar

Castro, C. E. (2026). *Touchpad ELAN0501 (I2C-HID) no detectado en Windows 11 IoT Enterprise sobre Intel Bay Trail: diagnóstico y resolución* (v1.0). GitHub, CarlosECastro/acer-es1-512-touchpad-windows.
