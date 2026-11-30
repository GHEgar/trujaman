# Changelog

Formato basado en [Keep a Changelog](https://keepachangelog.com/es-ES/1.1.0/) y versionado con
[SemVer](https://semver.org/lang/es/).

## [No publicado]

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
