# Changelog

Formato basado en [Keep a Changelog](https://keepachangelog.com/es-ES/1.1.0/) y versionado con
[SemVer](https://semver.org/lang/es/).

## [No publicado]

### Agregado

- **Barra de acciones** en la ventana junto al cursor: **Copiar** pone el texto seleccionado en el
  portapapeles (con aviso «Copiado»), **Cortar** y **Borrar** lo quitan de la app y solo aparecen
  cuando el foco está en un campo editable (detectado por AT-SPI), y **Más** / **Menos** despliega las
  acepciones del diccionario y el aviso «ya la habías buscado», que ahora empiezan plegados.
- La ventana se puede **arrastrar** con el ratón desde cualquier zona que no sea un botón, sin salirse
  del monitor; una vez movida ya no se oculta sola.
- La ventana **no se oculta mientras el puntero está encima**; al salir vuelve a contar el tiempo.

## [0.6.0] - 2026-12-03

### Agregado

- **Palabras difíciles**: cada palabra o frase corta (hasta tres palabras) que traduces al seleccionar
  se cuenta en `~/.local/share/trujaman/words.json`. La ventana avisa «×3 — ya la habías buscado» y el
  menú lista las más consultadas con su traducción; se pueden borrar una a una o todas (con
  confirmación). Se apaga con «Guardar palabras difíciles» en los ajustes.
- **Diccionario offline** para palabras sueltas y frases cortas, con Open English WordNet 2024 y el
  wordnet español de OMW: hasta cuatro acepciones con categoría, definición, ejemplo y palabras en el
  otro idioma. Una palabra en español muestra la definición en inglés y sus equivalentes en inglés (el
  wordnet español no trae definiciones). Reconoce formas conjugadas en inglés (`ran` → `run`). Se
  instala con `trujaman install --dictionary` (unos 125 MB; extra `trujaman[dictionary]`) y se apaga
  con «Definiciones de palabras sueltas».

## [0.5.0] - 2026-12-03

### Agregado

- Botón **Sintaxis** en la ventana junto al cursor (cuando el texto está en inglés) y en «Traducir
  texto»: desglosa la oración por colores en sujeto, verbo, objeto, modo, lugar, tiempo y frecuencia,
  y nombra el tiempo verbal («present perfect continuous», «future simple passive», imperativo,
  modales). Solo inglés.
- `trujaman install --syntax` instala spaCy y `en_core_web_sm` (sin PyTorch); también como extra
  `trujaman[syntax]`. `trujaman doctor` indica si está instalado.

## [0.4.0] - 2026-12-03

### Agregado

- «Guía rápida de inglés» en el menú: orden de adjetivos (OSASCOMP), orden de la oración
  (S V O M P T), sustantivo + sustantivo, preguntas y adverbios de frecuencia, con ejemplos.

### Corregido

- En «Traducir texto» y «Corregir ortografía» ya se puede escribir y pegar: la fila del menú le
  quitaba el foco al área de texto al pasar el puntero, y el área grande solo aceptaba clics en su
  línea central.

## [0.3.0] - 2026-12-01

### Cambiado

- El texto en español se traduce después de aplicar la mejor corrección ortográfica; las
  correcciones siguen apareciendo sobre la traducción. Con el interruptor de ortografía apagado se
  traduce tal cual.
- La detección de idioma usa el diccionario Hunspell del español, que conoce las conjugaciones; frases
  cortas como «yo quiero ablar» ya no se toman por inglés.
- El menú muestra el idioma de origen elegido en el título («Idioma de origen: Automático»), para notar
  cuando quedó forzado.

## [0.2.0] - 2026-11-30

### Agregado

- «Corregir ortografía» en el menú: un área grande para pegar un párrafo, que lista los cambios y
  ofrece **Aplicar** y **Copiar corregido**. Revisa hasta 5000 caracteres con un presupuesto de 10 s y
  avisa si la revisión quedó parcial.
- Modo `spell` del demonio: corrige sin traducir y devuelve el texto corregido.

### Cambiado

- Seleccionar texto dentro del menú ya no dispara la traducción automática.

## [0.1.1] - 2026-11-30

### Cambiado

- La última consulta ya no se guarda en disco: vive solo en memoria mientras dura la sesión.
- `trujaman models --install` solo descarga los pares que faltan.
- El error de modelo ausente indica el comando para instalarlo.

### Corregido

- La corrección ortográfica tiene un presupuesto de un segundo y salta las palabras de más de 20
  letras; una selección de código ya no congela el demonio durante segundos.
- El motor carga los modelos en `int8` y prueba una frase al cargar; si la salida es basura repetida
  (pasa en algunas CPU, y con `int16` que elegía `auto`), recarga en `float32`. La CI del motor lo
  detectó.
- Sin demonio, la extensión ya no deja un `…` en la ventana; si el demonio se detiene, avisa.
- Reinstalar ya no borra la extensión que funciona si falla la compilación de los esquemas.
- La ventana sigue al cursor cuando haces otra selección mientras está abierta.
- Los títulos (`Dr.`, `Sra.`, `Lic.`) ya no parten una oración en dos.

### Eliminado

- La clave `last-query` de los ajustes y la función `models_present`.

## [0.1.0] - 2026-11-30

### Agregado

- Extensión de GNOME Shell 50 que traduce al seleccionar texto: lee la selección PRIMARY, espera un
  momento configurable y muestra la traducción junto al cursor.
- Motor de traducción sin PyTorch: modelos de Argos sobre CTranslate2, con tokenizadores
  SentencePiece y BPE, división en oraciones y descarga desde el índice de Argos.
- Detección automática de inglés y español, o idioma de origen forzado.
- Corrección ortográfica en español con Hunspell y sugerencias ordenadas por frecuencia.
- Icono en la barra superior con la última consulta, interruptores y un traductor con área de texto.
- Ventana de ajustes (libadwaita): idioma, espera, límite de caracteres, cierre automático, botón de
  cerrar, tipografía y ancho.
- Íconos de tesela y tipografía Rotulo Sans.
- Comandos `trujaman install`, `uninstall`, `models`, `doctor` y `daemon`.
