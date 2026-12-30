# BrickCode Studio — Guía de usuario

[English](USER_GUIDE.en.md)

## 1. Qué es BrickCode Studio

BrickCode Studio es un editor nativo para programar ladrillos clásicos compatibles con LEGO desde Linux y macOS, sin drivers viejos: escribes el programa, pulsas **Ejecutar** y el ladrillo lo corre.

Escribe tres lenguajes. NQC y NXC se teclean en la app y se cambian con el selector **NQC / NXC** de la barra superior; el Python de Pybricks se arma con bloques (sección 12):

- **NQC** para el RCX, el Scout y el Spybot (Spybotics). `nqc` compila el programa y lo envía por la torre USB (infrarrojo).
- **NXC** para el NXT. `nbc` lo compila y la propia app lo sube por USB, sin driver del sistema.
- **Python de Pybricks** para el EV3, el BOOST Move Hub, el hub SPIKE Essential, el Technic Hub, el hub SPIKE Prime, el hub Robot Inventor y el City Hub, por USB o Bluetooth.
- **Bloques de WeDo 2.0** para el hub WeDo 2.0, que corren en el computador y lo manejan por Bluetooth (sección 12).

**Qué necesitas para conectar.** El RCX, el Scout y el Spybot se programan con la **torre USB de LEGO** (infrarrojo; la torre serial aún no se ha probado); el NXT se programa con un **cable USB** directo al computador. El EV3 y los hubs necesitan el firmware de Pybricks y **Chrome, Chromium o Edge** (sección 12).

Para NQC y NXC la app es solo una interfaz: usa `nqc` y `nbc` por debajo, así que ambos deben estar instalados. Funciona en Linux (Arch/Omarchy, Fedora, Mint y otras) y en macOS con Apple Silicon. Está disponible en inglés y español (los editores de bloques, en inglés).

![Modo NQC](screenshot-nqc-dark-es.png)

## 2. Instalación

Todo el código y las versiones están en [github.com/JimBolanos/brickcode-studio-apple-linux](https://github.com/JimBolanos/brickcode-studio-apple-linux). Los comandos se ejecutan en una terminal desde la carpeta del proyecto.

| Sistema | Cómo instalar |
| --- | --- |
| Arch / Omarchy | `bash linux/install-arch.sh` compila nqc, nbc y la app en `~/.local/brickcode`. |
| Fedora | `bash linux/install-fedora.sh` instala dependencias y compila nqc, nbc y la app en `~/.local/brickcode`. |
| Debian / Ubuntu / Mint | `bash linux/install-debian.sh` (igual que Fedora). |
| Otras distros Linux | Instala los paquetes de desarrollo de GTK4 y libusb-1.0, y ejecuta `make && sudo make install`. |
| macOS (Apple Silicon) | Con Homebrew y las Xcode Command Line Tools, ejecuta `bash macos/install-mac.sh`. Crea `~/Applications/BrickCode Studio.app`. |

Los instaladores también copian los firmware del RCX (`firmware/*.lgo`) y parchean `nqc` para que el control remoto funcione bien.

### Desde cero, paso a paso

Si nunca abriste una terminal, esto es todo. Copiá cada bloque, pegalo, apretá Return y esperá a que vuelva el cursor antes del siguiente.

**En macOS (Apple Silicon)**

1. Abrí la Terminal: ⌘ Espacio, escribí `Terminal`, Return.

2. Las herramientas de desarrollo de Apple:

   ```
   xcode-select --install
   ```

   Se abre una ventana: dale **Instalar** y esperá. Si dice que ya están, seguí.

3. Homebrew, que trae las librerías:

   ```
   /bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
   ```

   Te pide la contraseña de la Mac — al escribirla no se ve nada, es normal. Al final puede imprimir dos líneas con `echo` y pedirte que las ejecutes: hacelo, ponen Homebrew en el PATH. Si ya lo tenías, salteá este paso.

4. Bajá el código:

   ```
   git clone https://github.com/JimBolanos/brickcode-studio-apple-linux.git
   cd brickcode-studio-apple-linux
   ```

5. Instalá:

   ```
   bash macos/install-mac.sh
   ```

   La primera vez tarda unos minutos: compila dos compiladores desde el código fuente. Terminó cuando imprime `Done.` y vuelve el cursor.

Ya podés abrir **BrickCode Studio** desde Aplicaciones. Para actualizar más adelante: `cd brickcode-studio-apple-linux` y `bash macos/update-mac.sh`.

**En Debian, Ubuntu o Linux Mint**

1. Abrí una terminal: Ctrl-Alt-T.

2. `sudo apt update && sudo apt install -y git`

3. Bajá el código:

   ```
   git clone https://github.com/JimBolanos/brickcode-studio-apple-linux.git
   cd brickcode-studio-apple-linux
   ```

4. `bash linux/install-debian.sh`

   Pide la contraseña una vez, para los paquetes, y cerca del final pregunta si instalar la regla USB del NXT: respondé **y** salvo que no tengas NXT. La primera vez tarda unos minutos.

Abrilo desde el menú de aplicaciones. Para actualizar: `git pull` y volver a correr el script.

En Fedora es igual cambiando los dos primeros comandos por `sudo dnf install -y git` y `bash linux/install-fedora.sh`.

**Permisos USB en Linux.** Para que el NXT funcione sin ser root hace falta la regla udev `70-nxt.rules` (la instalan el paquete `nbc-git` y el script de Fedora); luego desconecta y vuelve a conectar el NXT. Para la torre del RCX, tu usuario debe pertenecer al grupo que la controla (`dialout` o `plugdev`, según la distro); cierra sesión y vuelve a entrar tras añadirlo.

**macOS no necesita drivers ni sudo.** `nqc` habla con la torre por su cuenta y la app usa libusb para el NXT.

## 3. La ventana principal

La app abre en **INICIO**, un panel con los doce ladrillos que sabe programar, en dos filas de seis.

![El panel](screenshot-dashboard-en.png)

El botón **EN / ES** de la esquina superior derecha cambia toda la app entre
English y Español con un clic. La app recuerda tu elección.

| Fila | Tarjetas | Qué hace un clic |
| --- | --- | --- |
| Arriba | **RCX**, **SCOUT**, **SPYBOT**, **NXT** | Abre el editor de código configurado para ese ladrillo: lenguaje, modelo y herramientas. |
| Arriba | **EV3** | Abre en el navegador el editor de bloques Pybricks del EV3. |
| Abajo | **BOOST**, **ESSENTIAL**, **TECHNIC**, **SPIKE**, **INVENTOR** | Abre en el navegador el editor de bloques Pybricks de ese hub. |

Abajo hay cuatro entradas:

| Entrada | Qué hace |
| --- | --- |
| **INICIO** | El panel. Elige un ladrillo. |
| **CÓDIGO** | El editor. Es la ventana que se describe abajo. |
| **BLOQUES** | Abre un menú pequeño para elegir el editor de bloques (RCX / Scout NQC, Spybot NQC, NXT NXC, o Pybricks para EV3, BOOST Move Hub, SPIKE Essential, Technic Hub, SPIKE Prime, Robot Inventor o City Hub, o los bloques de WeDo 2.0) y luego lo abre en Chrome o Chromium. Es una puerta, no una pantalla: te quedas donde estabas. Ver la sección 11. |
| **ACERCA DE** | Qué es la app, qué usa, la documentación y los enlaces. |

Las cuatro entradas están en el panel y en Acerca de. La pantalla del editor tiene sus propias barras.

### La pantalla del editor

![La pantalla del editor](screenshot-nqc-dark-es.png)

El programa ocupa la ventana, con la consola debajo. Se trabaja con un programa a la vez.

| Dónde | Elemento | Qué hace |
| --- | --- | --- |
| Arriba a la izquierda | Casita | Vuelve al panel. |
| Arriba a la izquierda | Etiqueta NQC / NXC y nombre del archivo | El lenguaje activo y el programa abierto (`sin título` si aún no lo guardas). Un punto • tras el nombre indica cambios sin guardar. |
| Arriba a la izquierda | Pestañas | Una por programa, con su lenguaje y nombre. Pulsa una para verla y **×** para cerrarla. |
| Arriba a la izquierda | Menú ⋮ | **Nuevo**, **Abrir…**, **Guardar**, **Guardar como…**, los editores de bloques y **Acerca de BrickCode Studio**. |
| Arriba a la izquierda | **+** | Nuevo programa en otra pestaña. |
| Arriba a la derecha | **NQC · RCX / Scout** y **NXC · NXT** | Cambia el lenguaje y sus herramientas. |
| Sobre el editor | Botón del ladrillo | Estado del ladrillo: la torre RCX y el NXT. Su punto se pone verde cuando encuentra uno. |
| Sobre el editor | Botón de la llave | Las herramientas (abajo). |
| Sobre el editor | Botón del engranaje | Los ajustes: modelo, tema del editor, **Idioma** y, del lado del RCX, archivo de firmware, puerto de la torre y apagado automático; la línea de comandos. |
| Encabezado de la consola | **>_** | Muestra u oculta la consola. A la izquierda está el último resultado (*Listo.*, errores o el progreso) y a la derecha **Datalog** (solo con el RCX), **Guardar CSV…** y **Guardar texto…** (cuando ya se descargó un registro) y **Limpiar**. |
| Abajo a la izquierda | **Código** / **Bloques** | **Bloques** abre en el navegador el editor de bloques del lenguaje y modelo actuales (sección 11). |
| Abajo a la derecha | Programa (NQC) o puerto (NXC) | La ranura de programa del RCX, o **USB** / **Bluetooth** para el NXT. |
| Abajo a la derecha | **Descargar**, en azul | Compila y envía el programa sin ejecutarlo. |
| Abajo a la derecha | **Detener** | Detiene el comando en curso. Solo está activo mientras algo se ejecuta. |
| Abajo a la derecha | **Ejecutar (F5)**, en verde | Compila, envía y ejecuta. F5 hace lo mismo desde el teclado. |

### Las herramientas

- **NQC**: *Control remoto*, *VLL*, *Registro de datos*, *Firmware…*, *Watch*, *Probar ladrillo*, *Probar herramientas* y, bajo **En el ladrillo**, *Ejecutar programa*, *Borrar ladrillo*, *IR cerca* e *IR lejos*.
- **NXC**: *Explorador NXT*, *Pantalla del NXT*, *NXT Watch*, *Registro del NXT*, *Probar NXT* y *Probar herramientas*.

![Las herramientas](screenshot-tools-es.png)

## 4. Archivos y editor

El editor tiene números de línea y resalta la sintaxis del lenguaje activo: palabras clave, funciones del ladrillo, directivas `#`, números, cadenas y comentarios. El tema del editor, oscuro o claro, se elige en los ajustes.

1. **Nuevo** (menú ⋮ o botón **+**) abre una pestaña nueva con un programa de ejemplo. Las demás quedan como están.
2. **Abrir…** abre archivos `.nqc`, `.nxc`, `.nqh` y `.nxh` en una pestaña nueva (una pestaña *sin título* que no hayas tocado se reutiliza). La pestaña es NQC o NXC según la extensión. Un archivo que no sea texto UTF-8 no se abre.
3. **Guardar** y **Guardar como…** guardan el programa. El compilador trabaja sobre el archivo, no sobre el texto del editor: si pulsas Ejecutar sin haber guardado, la app te pide un nombre y guarda primero.
4. **Cerrar** una pestaña (**×**) o la ventana con cambios sin guardar pregunta: **Guardar**, **No guardar** o **Cancelar**.
5. **La próxima vez** vuelven las pestañas que tienen archivo. Las *sin título* no.

En NXC, el compilado `.rxe` queda junto al archivo fuente, y el nombre en el NXT es el del archivo, sin extensión y con un máximo de 15 caracteres, más `.rxe`.

La carpeta `examples/` incluye programas listos, por ejemplo `forward_and_back.nqc`, `counter_to_display.nqc`, `button_to_light.nqc` (RCX), `scout_button_light.nqc` (Scout), `forward_and_back.nxc` y `touch_sensor_motor.nxc` (NXT).

## 5. Modo NQC: RCX, Scout y Spybot

Abre los ajustes (botón del engranaje) para ver las opciones de NQC.

![Ajustes, NQC](screenshot-settings-es.png)

**Modelo (target).** Le dice a `nqc` qué ladrillo tienes y qué firmware usa.

| Target | Para qué ladrillo |
| --- | --- |
| RCX2 (firm0328.lgo) | RCX 2.0 con firmware 0328 o más nuevo. Es el valor por defecto de nqc. |
| RCX (firm0309.lgo) | RCX 1.0 con el firmware original. |
| Scout | Scout. |
| Spy | Spybot (Spybotics). Ver *El Spybot*, más abajo. |

**Ranura de programa (1 a 5).** El RCX guarda cinco programas. La ranura elegida es donde se descarga el programa; **Ejecutar** corre el programa de la ranura activa.

**Cómo se manda un programa.** Con **Descargar** la app compila y envía el programa a la ranura elegida. Con **Ejecutar (F5)** hace lo mismo y lo ejecuta de inmediato. El ladrillo debe estar encendido, cerca de la torre y apuntando hacia ella. Si hay errores de compilación, aparecen en la consola y la app marca la línea en el editor.

**Puerto de la torre.** Se configura en los ajustes, campo **Puerto de la torre**. En Linux y macOS el valor correcto para la torre USB es `usb`. El botón **Detectar** lo rellena por ti. La torre serial aún no se ha probado; si la usas, escribe su puerto, por ejemplo `/dev/ttyUSB0`, y cuéntanos cómo te va. Si lo dejas vacío, `nqc` usa su valor por defecto.

### El Spybot

La tarjeta **SPYBOT** abre el editor de código con el **Modelo** en `Spy` y un
programa inicial que avanza, regresa y hace un sonido.

| Qué | En NQC |
| --- | --- |
| Motor izquierdo / derecho | `OUT_B` / `OUT_A` |
| Sensor de tacto (adelante) | `SENSOR_1` |
| Sensor de luz (atrás) | `SENSOR_2` |

Se descarga y se ejecuta como cualquier programa NQC, por la torre USB.
Todavía no se ha probado con un Spybot real: si tienes uno, cuéntanos cómo te
va. El Spybot además tiene su propio editor de bloques (sección 11).

### El registro de datos: grabar lecturas y guardarlas

El RCX puede anotar valores mientras corre un programa y entregarlos después al
computador. El programa primero pide el espacio y luego añade un valor a la vez.
Este lee el sensor de luz del puerto 1 una vez por segundo:

```c
task main()
{
    CreateDatalog(100);                  // espacio para 100 lecturas
    SetSensor(SENSOR_1, SENSOR_LIGHT);

    repeat (50)
    {
        AddToDatalog(SENSOR_1);          // una lectura
        Wait(100);                       // una por segundo
    }
    PlaySound(SOUND_UP);
}
```

1. Ejecútalo y espera el sonido.
2. Apunta el RCX a la torre y pulsa **Datalog**, junto a **Limpiar** (también está en las herramientas, como **Registro de datos**). La consola muestra cada dato con su origen, por ejemplo `Sensor 1: 45`.
3. Pulsa **Guardar CSV…** o **Guardar texto…**, que aparecen al lado, y elige dónde guardar el archivo.

![El registro de datos y los botones para guardarlo](screenshot-datalog-es.png)

El archivo es CSV y lo abren LibreOffice, Excel, Numbers y Google Sheets:

```
entry,source,number,value
1,Sensor,1,45
2,Sensor,1,47
3,Variable,3,10
```

**source** es `Sensor`, `Variable`, `Timer` o `Watch` (reloj), y **number** dice cuál (`Watch` no tiene). Los valores de sensor son los que vio el programa, los temporizadores cuentan en décimas de segundo y el reloj en minutos. **Guardar texto…** escribe los mismos datos como líneas sueltas, una por dato (`Sensor 1: 45`), el formato de `nqc -datalog_full` y BricxCC, para scripts hechos para ellos.

Los botones conservan el último registro descargado hasta que vuelvas a pulsar **Registro de datos**.

### Control remoto

**Control remoto** (herramientas) abre una ventana con las teclas del control remoto infrarrojo del RCX, para mover los motores y mandar mensajes sin escribir un programa.

![Control remoto](screenshot-remote-es.png)

| Botón | Qué hace |
| --- | --- |
| Mensaje 1, 2, 3 | Envía la tecla de mensaje 1, 2 o 3. Un programa NQC puede leerla. |
| ▲ / ▼ de A, B, C | Mientras mantienes el botón pulsado, el motor gira hacia adelante (▲) o hacia atrás (▼). Al soltarlo, se detiene. |
| P1 a P5 | Elige el programa 1 a 5 del RCX. |
| Detener | Detiene los motores. |
| Sonido | Envía la tecla de sonido del control remoto. |

El RCX necesita su firmware, debe estar encendido y apuntando a la torre, y el **Modelo** y el **Puerto de la torre** deben ser los correctos (usa **Probar ladrillo** para comprobarlo). En la consola aparece cada comando enviado, con el prefijo `$ nqc -raw1`.

### Watch: el RCX en vivo

**Watch** (herramientas) muestra por la torre los tres sensores (1 a 3), las tres salidas de motor (A a C) y la batería del RCX: deja el ladrillo apuntando a la torre. El RCX no sabe qué sensor tiene conectado, así que se elige en la lista de cada tarjeta, o se deja **como está** para leer lo que puso el último programa. De un motor muestra si está encendido, la dirección y la potencia, no los grados. El infrarrojo es lento: los valores cambian más o menos cada segundo o más. Elegir un tipo de sensor cambia ese ajuste en el ladrillo. Todavía no lee el Scout ni el Spybot. Probado con un RCX real en la app de Windows; en macOS y Linux, por ahora solo con uno simulado.

![Watch con un RCX (simulado)](screenshot-watch-rcx-es.png)

### VLL (Micro Scout)

**VLL** (herramientas, modo NQC) abre una ventana para controlar un Micro Scout desde un ladrillo **Scout**. La app le pide al Scout (por la torre USB) que envíe un código VLL con su luz, así que no hace falta ningún programa.

![VLL](screenshot-vll-es.png)

| Botón | Qué hace |
| --- | --- |
| ▲ / ▼ | Motor hacia adelante / hacia atrás (comandos directos VLL 0 y 1). |
| Pitido 1 a 5 | Reproduce el pitido 1 a 5 (códigos VLL 4 a 8). |

Apunta la luz del Scout hacia el Micro Scout. El Scout debe estar encendido, al alcance de la torre y con su firmware. Siempre usa el modelo Scout, sin importar lo que diga **Modelo**. La consola muestra cada comando, con el prefijo `$ nqc -TScout -raw1`. Probado en macOS; en Linux sigue en pruebas.

### Firmware

El RCX necesita su firmware una sola vez, y lo pierde si se le quitan las pilas un rato. **Firmware…** abre una hoja para instalarlo.

![Hoja de firmware](screenshot-firmware-es.png)

1. Elige `firm0328.lgo` (RCX 2.0, recomendado), `firm0309.lgo` (RCX 1.0) o **Elegir otro archivo .lgo…**. Los instaladores copian los dos archivos estándar, así que aparecen listos para usar.
2. Pon pilas nuevas en el RCX, enciéndelo, apúntalo a la torre, cerca y quieto.
3. Pulsa **Instalar firmware**. Una barra muestra el porcentaje y el bloque, por ejemplo *bloque 40 de 125*, con el tiempo restante. Tarda unos 3 a 5 minutos. No muevas el RCX hasta que la ventana diga que terminó.
4. **Cancelar** detiene la transferencia; el RCX puede quedarse sin firmware, así que instálalo de nuevo antes de usarlo. Si el RCX no responde, la hoja lo avisa y ofrece **Intentar de nuevo**.

## 6. Modo NXC: NXT

Al cambiar a **NXC · NXT**, la barra de abajo muestra el puerto de conexión, y los ajustes el modelo fijo del NXT (firmware estándar).

![Ajustes, NXC](screenshot-nxc-settings-es.png)

**Puerto.** **USB** es la opción normal: la app habla con el NXT directamente por libusb. Con **Bluetooth** aparece un campo para el dispositivo, por defecto `/dev/rfcomm0`, y en ese caso la descarga la hace `nbc`. Bluetooth solo se ha previsto en Linux.

**Cómo se manda un programa por USB.**

1. `nbc` compila el `.nxc` a un `.rxe`.
2. Si hay un programa corriendo en el NXT, la app lo detiene (un NXT no acepta un archivo nuevo mientras ejecuta otro).
3. Borra la versión anterior del archivo, escribe la nueva en bloques y la cierra. Si el NXT responde que está ocupado, reintenta hasta cuatro veces.
4. Con **Ejecutar (F5)** arranca el programa; con **Descargar** solo lo deja guardado en el ladrillo.

**Explorador NXT** (herramientas) gestiona los archivos del ladrillo:

- **Conectar** conecta con el NXT y muestra su batería (en mV) y su versión de firmware.
- **Actualizar** refresca la lista de archivos, con el tamaño de cada uno en bytes.
- **Guardar en el computador…** copia el archivo elegido del NXT a la carpeta que escojas.
- **Eliminar selección** borra el archivo elegido. No pide confirmación.

### Registro de datos en el NXT

Tu programa puede grabar lecturas en un archivo dentro del NXT, y la app lo trae al computador.

1. Abre o pega este programa ([`examples/datalog.nxc`](../examples/datalog.nxc)) y pulsa **Ejecutar (F5)**. Lee el sensor de luz del puerto 3 durante 10 segundos y suena al terminar.

```c
// Records the light sensor (port 3) every half second for 10 seconds into
// datalog.csv on the NXT. Then press "NXT datalog" to save it on the computer.
#define SAMPLES 20

task main()
{
    byte handle;
    unsigned int size = 1024, written;
    string line = "sample,light";              // nbc splits a literal at its comma

    SetSensorLight(IN_3);
    DeleteFile("datalog.csv");                 // start a new file each run
    CreateFile("datalog.csv", size, handle);
    WriteLnString(handle, line, written);

    for (int i = 1; i <= SAMPLES; i++) {
        int light = Sensor(IN_3);
        line = NumToStr(i) + "," + NumToStr(light);
        WriteLnString(handle, line, written);
        NumOut(0, LCD_LINE1, light);
        Wait(500);
    }

    CloseFile(handle);                         // without this the file is not kept whole
    PlayTone(880, 200);
    Wait(300);
}
```

2. Pulsa **Registro del NXT** (herramientas). La app copia todos los archivos `.csv` del NXT: si hay uno, te pide el nombre; si hay varios, te pide una carpeta. Nunca escribe encima de un archivo de esa carpeta.
3. Abre el `.csv` en cualquier hoja de cálculo.

Cierra el archivo en tu programa (`CloseFile`) antes de leerlo. Si la app dice que no puede leerlo, detén primero el programa. Cualquier otro archivo se copia con **Guardar en el computador…** en el Explorador NXT. Funciona por el cable USB. Se probó con un NXT simulado, todavía no con uno real.

**Pantalla del NXT** (herramientas) muestra un dibujo del NXT con su pantalla, refrescada dos veces por segundo. Se conecta al abrirse; **Conectar** vuelve a intentarlo. Haz clic en los botones dibujados (◀, el Enter naranja, ▶ y el Exit gris) como en los del propio NXT, para moverte por sus menús desde el computador; mantén uno pulsado para una pulsación larga. Las flechas, Return y Esc hacen lo mismo. El Explorador NXT y la Pantalla del NXT no pueden usar el cable USB a la vez, así que cierra uno antes de abrir el otro. Probado en macOS; en Linux sigue en pruebas.

![Pantalla del NXT](screenshot-nxt-screen-es.png)

**NXT Watch** (herramientas) muestra por el cable USB los motores A a C (grados girados, y la potencia mientras corren), los sensores 1 a 4 y la batería, cada uno donde está en el ladrillo. El NXT no sabe qué sensor tiene conectado, así que se elige en la lista de cada tarjeta (contacto, luz, sonido, ultrasónico o el sensor de color del NXT 2.0), o se deja **como está**. Lee mientras no corre ningún programa; si hay uno, ofrece detenerlo. Probado con un NXT real en macOS y en la app de Windows; en Linux todavía no.

![NXT Watch (simulado)](screenshot-watch-nxt-es.png)

Si el NXT está en modo firmware (SAMBA), el estado del ladrillo lo indica, pero la app no sube programas en ese estado.

![Modo NXC](screenshot-nxc-es.png)

## 7. Herramientas, una por una

### Modo NQC (RCX y Scout)

| Botón | Qué hace | Comando de nqc |
| --- | --- | --- |
| Ejecutar programa | Ejecuta el programa que ya está en el ladrillo, sin enviar nada. | `-run` |
| Borrar ladrillo | Borra todos los programas y el registro de datos del ladrillo. | `-clear` |
| Registro de datos | Descarga el registro que grabó tu programa y lo muestra en la consola. Después, **Guardar CSV…** (para una hoja de cálculo) o **Guardar texto…**, junto a **Limpiar**, lo escriben en un archivo. | `-datalog_full` |
| IR cerca | Pone la torre en alcance corto. | `-near` |
| IR lejos | Pone la torre en alcance largo. | `-far` |
| Enviar firmware | Envía al RCX el archivo `.lgo` elegido. El botón **…** abre el selector de archivos. | `-firmware` |
| Puerto de la torre + Detectar | Fija el puerto de la torre. **Detectar** busca el valor correcto y lo escribe. | `RCX_PORT` |
| Apagado automático + Aplicar | Minutos de inactividad antes de que el ladrillo se apague solo. **0** lo desactiva. Lo guarda el propio RCX o Scout. | `-sleep` |
| Probar herramientas | Comprueba que `nqc` y `nbc` estén en el PATH y muestra su ruta y la primera línea de su ayuda. | — |
| Watch | Los sensores y motores del RCX en vivo (sección 5). | `-raw` |
| Probar ladrillo | Le pide la versión al ladrillo. Si responde, la torre, el puerto y el ladrillo funcionan. | `-getversion` |

### Modo NXC (NXT)

| Botón | Qué hace |
| --- | --- |
| Explorador NXT | Ventana para ver, guardar en el computador y borrar los archivos del NXT (sección 6). |
| Registro del NXT | Guarda los archivos `.csv` que tu programa grabó en el NXT (sección 6). |
| Pantalla del NXT | La pantalla y los botones del NXT en el computador (sección 6). |
| NXT Watch | Los sensores y motores del NXT en vivo (sección 6). |
| Probar herramientas | Igual que en NQC: revisa `nqc` y `nbc`. |
| Probar NXT | Abre el NXT por USB y le pide batería y versión de firmware. Si responde, el cable y los permisos están bien. |

### Ajustes comunes

Además del modelo, el puerto y la ranura, el panel tiene **Tema del editor** (oscuro o claro). Los ajustes se guardan al cerrar la ventana.

## 8. Consola y línea de comandos

**Consola.** Se muestra bajo el editor, abierta desde el inicio (el botón **>_** la oculta). Cada comando aparece con el prefijo `$` y su salida en colores: cian para el comando, verde para éxito, rojo para errores, amarillo para avisos y gris para detalles. **Limpiar** la vacía. Cuando `nqc` o `nbc` informan un error con número de línea, la app salta a esa línea y la resalta en el editor.

**Línea de comandos.** Es la última fila de los ajustes. Su prefijo (`nqc` o `nbc`, según el modo) ya está escrito; tú añades los argumentos y pulsas **Ejecutar**. Sirve para cualquier opción que la interfaz no tenga como botón, por ejemplo `-firmware fast.lgo`, `-sleep 5` o `-pgm 3 -run`. Las flechas ↑ y ↓ recorren los comandos anteriores.

**Tiempos.** Cada comando tiene un límite de 90 segundos; el envío de firmware, de 7 minutos. Si se agota el tiempo, la app detiene el comando y lo avisa. **Detener** lo detiene antes.

**Cambio de modo.** Al cambiar entre NQC y NXC, si el editor todavía tiene el programa inicial sin tocar, la app pone el programa inicial del otro lenguaje. Tu propio código nunca se reemplaza.

## 9. Solución de problemas

Empieza siempre por **Probar herramientas** y **Probar ladrillo** (sección 7): separan los fallos de instalación de los de conexión.

| Síntoma | Causa probable | Qué hacer |
| --- | --- | --- |
| *'nqc' was not found* (o nbc) | La herramienta no está instalada o no está en el PATH. | Instala nqc/nbc (sección 2). La app ya busca en `~/.local/brickcode/bin`, `~/.local/bin`, `/usr/local/bin` y `/opt/homebrew/bin`. |
| nqc no puede abrir la torre en Linux | El puerto tiene una ruta como `/dev/usb/legousbtower0`: nqc la toma por un puerto serial. | Pon `usb` en **Puerto de la torre** (usa **Detectar**). |
| Permission denied con la torre o el NXT | Falta la regla udev o el grupo del usuario. | Instala `70-nxt.rules` para el NXT; añade tu usuario a `dialout` o `plugdev` para la torre; cierra sesión y reconecta el dispositivo. |
| Probar ladrillo no recibe respuesta (RCX) | Sin firmware, pilas bajas, el RCX no mira a la torre o el modelo no coincide. | Revisa las pilas, acércalo a la torre, elige el modelo correcto y envía el firmware si hace falta. |
| El firmware muestra `!!!!` o *failed (-3)* | El RCX no respondió durante la transferencia. | Pilas nuevas, RCX cerca y quieto, desconecta y vuelve a conectar la torre, y reintenta. |
| *NXT not found* | Cable, ladrillo apagado o permisos. | Revisa el cable, enciende el NXT, instala la regla udev y reconecta. Con **Probar NXT** se comprueba. |
| El NXT dice que el archivo existe u ocupado | Un programa anterior seguía corriendo. | La app lo detiene y reintenta. Si persiste, detén el programa en el NXT con el botón gris y vuelve a probar. |
| La consola dice *No answer in time* | El comando tardó más que el límite. | Acerca el ladrillo a la torre y repite. Para firmware, no muevas el RCX durante el envío. |
| Ejecutar pide guardar | El compilador trabaja sobre un archivo. | Guarda el programa con un nombre y vuelve a pulsar Ejecutar. |

Si nada de esto resuelve el problema, abre un *issue* en el repositorio de GitHub o escribe en el hilo de Eurobricks, e incluye lo que muestra la consola.

## 10. Idioma, ajustes y enlaces

**Idioma.** El botón **EN / ES** del panel, o **Idioma** en los ajustes, cambia toda la interfaz entre English y Español al instante. La primera vez, la app elige el idioma del sistema y recuerda tu elección.

**Versiones nuevas.** Al abrir, la app le pregunta a GitHub cuál es el último release. Si hay uno más nuevo, aparece **Versión X disponible** en la esquina superior izquierda del panel; **Buscar actualizaciones**, en Acerca de, vuelve a preguntar cuando quieras. Los dos solo abren la página de descarga: no se descarga ni se instala nada solo, y para actualizar instalas la versión nueva igual que la primera vez. La consulta no lleva nada sobre ti ni sobre tus programas (GitHub ve tu dirección IP, como en cualquier visita), y sin conexión la app simplemente no dice nada. Usa `curl`, que macOS y casi todos los Linux ya traen.

**Ajustes guardados.** Al cerrar la ventana se guardan el idioma, el modelo, la ranura, el puerto, el tema del editor y el resto de opciones en `~/.config/brickcode-studio/settings.ini`. Si algo se comporta raro, borrar ese archivo restablece los valores de fábrica.

**Tema en Omarchy.** En Omarchy la app sigue en vivo los colores del tema del sistema.

**Acerca de.** **Acerca de BrickCode Studio** en el menú ⋮ (o **ACERCA DE** en el panel) muestra la versión, la licencia (MIT) y el autor, Jim Bolaños.

**Enlaces.**

- Código y descargas: [github.com/JimBolanos/brickcode-studio-apple-linux](https://github.com/JimBolanos/brickcode-studio-apple-linux)
- Perfil de Rebrickable: [rebrickable.com/users/jimbolanos](https://rebrickable.com/users/jimbolanos/)
- Firmwares para el RCX: [carpeta firmware de nqc](https://github.com/jverne/nqc/tree/master/firmware)

BrickCode Studio no está afiliado a LEGO. LEGO, Mindstorms, RCX, Scout y NXT son marcas de sus respectivos dueños.

## 11. El editor de bloques

¿Prefieres arrastrar bloques a escribir? **BLOQUES** en el panel te deja elegir cuál editor (RCX / Scout, Spybot, NXT, o uno de los de Pybricks de la sección 12), y **Bloques**, abajo en la pantalla del editor, abre el del modo y modelo actuales; los dos lo abren en Chrome o Chromium, o en tu navegador habitual si no está ninguno. Es una sola página autocontenida: Blockly, la paleta y los iconos van dentro, así que funciona sin red.

Escribe **NQC** para el RCX y el Scout o **NXC** para el NXT, y el conmutador de arriba a la derecha elige cuál. La app le pasa el lenguaje en el que ya está, así que normalmente abre en el correcto.

**Guardar** y **Guardar como…** usan siempre la extensión que el lenguaje necesita: escribas lo que escribas, un programa en modo NQC se guarda `.nqc` y uno en modo NXC `.nxc`. Más adelante `nqc` y `nbc` se eligen por la extensión, así que un `.txt` sencillamente no compilaría.

**Los programas se llevan sus bloques dentro.** Al guardar, el espacio de trabajo se escribe en el archivo como un comentario al final, y **Abrir** lo lee de vuelta: un programa hecho aquí se abre otra vez como bloques y sigues donde lo dejaste. Un `.nqc` o `.nxc` escrito en otro sitio se muestra como código, y la página lo dice: los bloques no se pueden reconstruir desde el texto, porque el mismo código puede salir de muchos arreglos distintos.

Los dos compiladores ignoran ese comentario. Medido: el `.rcx` y el `.rxe` que producen son byte a byte los mismos con y sin él.

### Los bloques del Spybot

![Editor de bloques del Spybot](screenshot-blocks-spy-en.png)

El Spybot tiene su propia página, solo con lo que un Spybot tiene:

| Categoría | Bloques |
| --- | --- |
| Motors | Girar adelante o atrás, detener y fijar la potencia (0 a 7) del motor izquierdo (B), el derecho (A) o ambos. |
| Movement | Avanzar y girar por unos segundos, empezar y parar de moverse, velocidad de movimiento. |
| Light | Las animaciones de las luces delanteras, encenderlas y apagarlas, y la luz trasera. |
| Sound | Los sonidos propios del Spybot, un tono, detener los sonidos. |
| Sensors | Sensor de tacto presionado, sensor de luz en porcentaje, valor crudo, cronómetro. |

Events, Control, Operators, Variables y My Blocks son los mismos del RCX.
Pulsa **Save** y abre el archivo en la app con el modelo en `Spy`.

## 12. Pybricks: el EV3 y los hubs Powered Up

Seis tarjetas del panel abren un editor de bloques que escribe **Python de Pybricks** y lo envía solo al ladrillo. Para ellos no hay pantalla de código en la app: el editor es una página en tu navegador y funciona sin red.

| Tarjeta | Página | Se conecta por |
| --- | --- | --- |
| EV3 | `pybricks-blocks.html` | Cable USB o Bluetooth |
| BOOST | `boost-blocks.html` | Bluetooth |
| TECHNIC | `technic-blocks.html` | Bluetooth |
| ESSENTIAL | `essential-blocks.html` | Bluetooth |
| SPIKE | `spike-blocks.html` | Bluetooth |
| INVENTOR | `inventor-blocks.html` | Bluetooth |
| CITY | `city-blocks.html` | Bluetooth |

Los mismos editores están en **BLOQUES** y en el menú **Archivo**. Por ahora están solo en inglés.

### Antes del primer programa

1. Instala **Chrome o Chromium** (Edge también sirve). Otros navegadores no llegan al ladrillo; ahí igual puedes armar el programa y copiar el Python. En Linux, los hubs por Bluetooth necesitan además activar una vez `chrome://flags/#enable-experimental-web-platform-features`.
2. Instala el **firmware de Pybricks** en el ladrillo, una sola vez, con el instalador de Pybricks en [code.pybricks.com](https://code.pybricks.com) (para el EV3, Pybricks 4, también en [beta.pybricks.com](https://beta.pybricks.com)). **BrickCode Studio no instala, no modifica ni distribuye el firmware.**

### Correr un programa

1. Haz clic en la tarjeta. La página abre con un ejemplo ya armado.
2. Enciende el ladrillo.
3. Pulsa **Connect hub** y elige el hub en la lista del navegador (EV3: pulsa **USB** o **Bluetooth**).
4. Pulsa **Run on hub** / **Run on EV3**, o F5. El programa se compila en la página y se envía igual que en Pybricks Code. Lo que imprime aparece debajo del código, y **Stop** lo detiene.

El programa queda guardado en el ladrillo con el nombre del proyecto (el de **Save as…** u **Open**), o `main` mientras no tenga uno. **Copy Python** copia el código al portapapeles.

### Watch: sensores y motores en vivo

**Watch**, el botón junto al nombre del hub debajo del Python, muestra lo que hay conectado en cada puerto, con su valor, mientras no corre ningún programa: ángulo y velocidad del motor, color o luz reflejada (se elige en la tarjeta), distancia, fuerza, contacto y giroscopio, y en los hubs la inclinación, el giro y la batería. No guarda nada en el ladrillo. **Run** lo cierra y corre tu programa; si ya hay un programa corriendo, Watch pregunta antes de detenerlo. Probado con hardware real desde la app de Windows, aunque no con todos los hubs.

![Watch en un hub SPIKE Prime (simulado)](screenshot-watch-hub-en.png)

Funciona en EV3, SPIKE Prime, Robot Inventor, Technic Hub, SPIKE Essential y City Hub. El BOOST Move Hub no lo tiene.

### Cómo funcionan los editores

Un bloque **set up** arriba nombra cada dispositivo una sola vez: el ladrillo, los motores, los sensores, una base de tracción. Los demás bloques eligen un dispositivo de una lista con esos nombres, así dos motores del mismo tipo no se confunden y al renombrar uno cambia en todas partes. Los bloques de **Movement** solo necesitan la pareja de motores de las ruedas (`set movement motors to A+B`). Un bloque que apunta a algo que falta, o dos dispositivos en un mismo puerto, muestra un triángulo de aviso y el Python lo dice en una línea `# ERROR:`.

Cada bloque de sensor dice de qué familia es (EV3, NXT, SPIKE, Inventor, BOOST o WeDo 2.0).

### El editor del EV3

![Editor del EV3](screenshot-blocks-pybricks-en.png)

Motores en A a D, sensores en S1 a S4: los del EV3 (touch, color, giroscopio, ultrasónico, infrarrojo con su beacon y control) y los del NXT (touch, luz, color, sonido, ultrasónico, temperatura).

**Conexión.** **USB** usa el cable en el puerto PC del EV3. **Bluetooth** necesita que el EV3 esté emparejado antes: el EV3 muestra los pasos en su pantalla y luego se empareja desde los ajustes de Bluetooth de la computadora.

Con el Pybricks viejo de la **microSD** (ev3dev), pulsa **Copy Python** y guárdalo como `main.py`. Dos bloques solo existen ahí, **show image** y los buzones de **Bluetooth**; Run on EV3 no envía un programa que los use y lo avisa.

### El editor del Robot Inventor

![Editor del Robot Inventor](screenshot-blocks-inventor-en.png)

Para el hub de LEGO MINDSTORMS Robot Inventor (51515). Motores y sensores en A a F. Bloques para las luces de 5 × 5 (íconos incluidos, un dibujo que haces con clics, texto, números, luces sueltas), la luz del botón y el altavoz, los botones, la inclinación y el giro del hub, y los sensores de color, distancia y fuerza, además de los de BOOST y WeDo 2.0.

La categoría **Remote Control** lee un **control de Xbox** o el **control remoto Powered Up de LEGO**. El programa se conecta al arrancar, así que enciéndelo y ponlo en modo de emparejamiento antes.

### El editor del SPIKE Prime

![Editor del SPIKE Prime](screenshot-blocks-spike-en.png)

El mismo editor preparado para `PrimeHub`. Los dos hubs usan el mismo Pybricks y comparten todos los bloques, así que un proyecto guardado en uno abre en el otro.

### El editor del Technic Hub

![Editor del Technic Hub](screenshot-blocks-technic-en.png)

Motores y sensores en A a D: los de SPIKE, BOOST y WeDo 2.0, la luz, la inclinación y el giro del hub, y Remote Control. El hub no tiene matriz de luces ni altavoz, así que **Display** solo tiene `print` y no hay bloques de sonido. Su único botón detiene el programa.

### El editor del BOOST Move Hub

![Editor del BOOST Move Hub](screenshot-blocks-boost-en.png)

Los dos motores internos del hub están en A y B, así que los bloques de Movement manejan un robot BOOST tal cual; los motores y sensores externos van en C y D. El Pybricks del Move Hub es el más pequeño: solo números enteros (÷ descarta el resto y un decimal en un bloque es error), sin control de Xbox ni ángulo de giro (yaw). El control remoto Powered Up sí funciona.

### El editor del SPIKE Essential

![Editor del SPIKE Essential](screenshot-blocks-essential-en.png)

Para el hub pequeño del set LEGO Education SPIKE Essential, como
`EssentialHub`. Tiene dos puertos, **A y B**, para motores y sensores: un
robot que anda con dos motores no tiene puerto libre para un sensor.
**Display** trae la **matriz de luces de colores de 3×3** del set, que se
conecta a un puerto (llenarla de un color, dibujar, apagarla), y `print`, que
sale en la página. El hub no tiene pantalla ni altavoz, así que no hay bloques
de sonido, y su único botón detiene el programa. Están la luz, la inclinación
y el giro del hub, y Remote Control. Probado con un hub simulado; todavía no
con uno real.

### El editor del City Hub

![Editor del City Hub](screenshot-blocks-city-en.png)

Para el City Hub de Powered Up (`CityHub`), con los puertos **A y B**. Los
motores se mueven por potencia, así que el motor de tren Powered Up funciona;
los bloques que giran por grados necesitan un motor con sensor de rotación.
Probado con un hub simulado; todavía no con uno real.

### El editor del WeDo 2.0

![Editor del WeDo 2.0](screenshot-blocks-wedo-en.png)

El hub WeDo 2.0 no puede usar Pybricks, así que este editor es distinto: el
programa corre **en el computador** y maneja el hub por Bluetooth. No se instala
firmware; deja la página abierta mientras corre el programa.

1. Haz clic en la tarjeta **WEDO 2.0** (Chrome, Chromium o Edge).
2. Pulsa el botón verde del hub y luego **Connect hub**.
3. Pulsa **Run**. **Save as…** guarda el proyecto como archivo `.wedo`.

Los bloques cubren motores y movimiento, la luz del hub y las luces Powered Up,
sonido, variables, My Blocks y los sensores de inclinación y movimiento de WeDo,
de color de BOOST y de fuerza de SPIKE / Robot Inventor. El sensor ultrasónico
de SPIKE no es compatible. Los motores y sensores de otros sets gastan más
energía que las piezas WeDo: usa pilas nuevas, al 100 %. Lo que se ha probado en
un hub real está en [`wedo`](../wedo).

**Watch**, junto al nombre del hub, muestra los dos puertos en grande: qué hay
conectado, su lectura o la potencia del motor, el botón del hub y la carga de las
baterías leída al conectar. Sigue actualizándose mientras corre un programa.
Probado con un WeDo 2.0 real desde la app de Windows.

![Watch en el WeDo 2.0 (simulado)](screenshot-watch-wedo-en.png)

### Cuando algo no funciona

| Lo que ves | Qué probar |
| --- | --- |
| *This browser cannot reach the hub* | Abre la página en Chrome, Chromium o Edge. |
| El hub no sale en la lista | Enciéndelo, confirma que tiene Pybricks y cierra otras páginas o apps conectadas a él (como code.pybricks.com). En Linux, revisa la opción de arriba. |
| El EV3 no sale en la lista de Bluetooth | Emparéjalo primero con la computadora. |
| El EV3 por USB da error de permisos en Linux | Agrega tu usuario al grupo `dialout` (`uucp` en Arch) y vuelve a iniciar sesión. |
| Una línea `# ERROR:` arriba del Python | Busca el bloque con el triángulo y corrige lo que dice. |

