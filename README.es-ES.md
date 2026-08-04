

# hyprland-mcp

Servidor MCP para la automatización del escritorio Hyprland. Otorga a los asistentes de IA la capacidad de ver la pantalla, controlar el ratón y el teclado, gestionar ventanas e interactuar con el escritorio, todo a través de las herramientas nativas de Wayland de Hyprland.

Desarrollado para [Claude Code](https://docs.anthropic.com/en/docs/claude-code), pero funciona con cualquier cliente MCP.

## Qué hace

- **Capturas de pantalla** — Captura el escritorio completo, un monitor específico, una ventana o una región. Las imágenes se redimensionan automáticamente y se comprimen en JPEG para ajustarse a los límites de salida de MCP. Cada captura incluye un mapeo de coordenadas para que la IA sepa cómo traducir las posiciones de la imagen a coordenadas de pantalla.
- **OCR** — Busca y hace clic en texto en la pantalla usando Tesseract. `click_text("Send")` captura la pantalla, ejecuta OCR, encuentra el texto y hace clic en él, todo en una sola llamada de herramienta. Se ajusta automáticamente al ámbito de la ventana activa para mayor precisión.
- **Ratón** — Mover, hacer clic, desplazarse y arrastrar. El posicionamiento utiliza `movecursor` nativo de Hyprland (precisión a nivel de píxel, sin problemas de aceleración del ratón).
- **Teclado** — Escribir texto o enviar combinaciones de teclas. Los atajos pueden dirigirse a ventanas específicas sin necesidad de enfocarlas.
- **Gestión de ventanas** — Listar, enfocar, cerrar, mover, redimensionar, poner en pantalla completa y flotar ventanas.
- **Espacios de trabajo y monitores** — Listar espacios de trabajo, cambiar entre ellos, consultar la disposición de los monitores y la posición del cursor.
- **Portapapeles** — Leer y escribir texto en el portapapeles.
- **Lanzamiento de aplicaciones** — Iniciar aplicaciones a través de Hyprland (desconectado, sin expansión de shell).

## Requisitos

- [Hyprland](https://hyprland.org/) (compositor Wayland)
- Python 3.10+
- Herramientas del sistema: `grim`, `wtype`, `ydotool`, `wl-clipboard`, `tesseract`

El script de instalación verifica todos estos y ofrece instalar los que falten.

## Instalación

```bash
curl -sSL https://raw.githubusercontent.com/alderban107/hyprland-mcp/main/install.sh | bash
```

El script de instalación maneja todo automáticamente:
1. Detecta tu administrador de paquetes (pacman, apt, dnf, zypper, xbps, emerge, nix)
2. Instala las dependencias del sistema que falten
3. Instala hyprland-mcp mediante pipx
4. Registra el servidor MCP con Claude Code

Reinicia Claude Code después de instalar.

Verifica con `claude mcp list` — deberías ver `hyprland: ✓ Connected`.

<details>
<summary>Instalación manual</summary>

```bash
pipx install git+https://github.com/alderban107/hyprland-mcp.git
claude mcp add --transport stdio --scope user hyprland -- hyprland-mcp
```

O desde un clon local:

```bash
git clone https://github.com/alderban107/hyprland-mcp.git
cd hyprland-mcp
python3 -m venv .venv
.venv/bin/pip install -e .
claude mcp add --transport stdio --scope user hyprland -- /path/to/hyprland-mcp/.venv/bin/hyprland-mcp
```

</details>

## Herramientas (27)

### Captura de pantalla y OCR

| Herramienta | Descripción |
|------|-------------|
| `screenshot` | Captura el escritorio, monitor, ventana o región. Devuelve un JPEG en línea + mapeo de coordenadas para traducir posiciones de imagen a coordenadas de pantalla. |
| `screenshot_with_ocr` | Captura + OCR en una sola llamada. Devuelve la imagen y todo el texto detectado. Se ajusta automáticamente al ámbito de la ventana activa. |
| `click_text` | Encuentra texto en pantalla mediante OCR y hace clic en él. Una llamada de herramienta reemplaza captura → análisis → clic. Se ajusta automáticamente al ámbito de la ventana activa. |
| `find_text_on_screen` | Encuentra texto en pantalla mediante OCR. Devuelve las coordenadas de pantalla de todas las coincidencias, listas para `mouse_click`. |
| `type_into` | Encuentra un campo de entrada de texto por su texto de marcador de posición, hace clic en él, escribe y opcionalmente presiona Intro. |

### Ratón

| Herramienta | Descripción |
|------|-------------|
| `mouse_move` | Mueve el cursor a coordenadas absolutas (precisión a nivel de píxel mediante `movecursor` de Hyprland) |
| `mouse_click` | Hace clic en una posición o en la ubicación actual (izquierdo/derecho/medio, simple/doble) |
| `mouse_scroll` | Desplaza la rueda hacia arriba/abajo en una posición o en la ubicación actual |
| `mouse_drag` | Haz clic y arrastra desde una posición a otra |

### Teclado

| Herramienta | Descripción |
|------|-------------|
| `type_text` | Escribe texto como entrada de teclado (vía `wtype`) |
| `key_press` | Presiona una combinación de teclas como `ctrl+c`, `alt+F4` (vía `sendshortcut` de Hyprland) |
| `send_shortcut` | Envía un atajo con modificadores y tecla explícitos, opcionalmente dirigido a una ventana específica |

### Gestión de ventanas

| Herramienta | Descripción |
|------|-------------|
| `list_windows` | Lista todas las ventanas con clase, título, tamaño y posición (filtrable por espacio de trabajo/monitor) |
| `get_active_window` | Obtiene detalles sobre la ventana actualmente enfocada |
| `focus_window` | Enfoque una ventana por selector de clase o título |
| `close_window` | Cierra una ventana (WM_CLOSE: las aplicaciones pueden mostrar cuadros de diálogo de guardar) |
| `move_window` | Mueve una ventana a una posición en píxeles o a un espacio de trabajo |
| `resize_window` | Redimensiona una ventana a dimensiones exactas en píxeles |
| `toggle_fullscreen` | Alterna el modo de pantalla completa o maximizar |
| `toggle_floating` | Alterna el modo flotante |

### Espacio de trabajo y monitor

| Herramienta | Descripción |
|------|-------------|
| `list_monitors` | Lista los monitores conectados con resolución, posición y tasa de refresco |
| `list_workspaces` | Lista los espacios de trabajo activos con recuentos de ventanas |
| `switch_workspace` | Cambia a un espacio de trabajo por nombre o número |
| `get_cursor_position` | Obtiene la posición actual del cursor en coordenadas de disposición absolutas |

### Portapapeles y sistema

| Herramienta | Descripción |
|------|-------------|
| `clipboard_read` | Lee el texto actual del portapapeles |
| `clipboard_write` | Escribe texto en el portapapeles |
| `launch_app` | Inicia una aplicación (desconectado, vía `hyprctl dispatch exec`) |

## Cómo funciona

### Mapeo de coordenadas de capturas de pantalla

Las configuraciones de múltiples monitores y el escalado de imágenes hacen que la traducción de coordenadas sea complicada. Cada llamada a `screenshot` devuelve un mapeo de coordenadas junto con la imagen:

```
Coordinate mapping: This 941x1030 image covers screen region
starting at absolute (5447, 38), native size 941x1030.
To convert image coordinates to absolute screen coordinates:
  screen_x = image_x * 1.00 + 5447
  screen_y = image_y * 1.00 + 38
```

Esto evita que la IA utilice las posiciones de píxeles de la imagen directamente como coordenadas de pantalla, un modo de fallo común en configuraciones de múltiples monitores donde los monitores tienen diferentes posiciones en la disposición.

### OCR y temas oscuros

Tesseract OCR fue diseñado para texto negro sobre papel blanco. La mayoría de las aplicaciones de escritorio usan temas oscuros, lo que reduce drásticamente la precisión del OCR. hyprland-mcp detecta automáticamente las capturas con fondo oscuro y las invierte antes de ejecutar el OCR, mejorando significativamente la detección de texto.

Las herramientas de OCR se ajustan automáticamente al ámbito de la ventana activa de forma predeterminada (configurable con `scope="full"` para todo el escritorio). Área de captura más pequeña = mejor precisión del OCR = mapeo de coordenadas más fiable.

### Posicionamiento del ratón

El movimiento del ratón utiliza `hyprctl dispatch movecursor`, el comando IPC nativo de Hyprland que establece el cursor en coordenadas de píxeles exactas. Sin aceleración del ratón, sin movimiento relativo, sin deriva de coordenadas. ydotool solo se usa para eventos de clic y desplazamiento (que no implican posicionamiento).

### Tamaño de las capturas de pantalla

Las capturas de pantalla se escalan automáticamente para ajustarse a los límites de salida de MCP. Predeterminado: ancho máximo 1024px, calidad JPEG 60. Un escritorio de 2560x1440 se convierte en ~80-100 KB, lo suficientemente pequeño para mostrarlo en línea en la conversación.

Para leer texto fino o detalles de la interfaz de usuario, usa el parámetro `region` para capturar un área más pequeña a resolución completa, o captura una `window` específica.

## Estructura del proyecto

```
hyprland_mcp/
  server.py       # Instancia de FastMCP, todas las definiciones de herramientas, punto de entrada
  hyprctl.py      # Envolturas asíncronas para IPC de hyprctl (consulta, envío, lote)
  screenshot.py   # Captura con grim + redimensionar/comprimir con Pillow + mapeo de coordenadas
  input.py        # Ratón (movecursor + ydotool) y teclado (wtype + sendshortcut)
  clipboard.py    # Envolturas para wl-copy / wl-paste
  ocr.py          # OCR con Tesseract con preprocesamiento de temas oscuros
  errors.py       # Jerarquía de excepciones + verificaciones de disponibilidad de herramientas
```

## Seguridad

- `close_window` envía WM_CLOSE: las aplicaciones pueden mostrar cuadros de diálogo de "¿guardar cambios?". No hay herramienta para finalizar a la fuerza.
- `launch_app` se ejecuta a través de `hyprctl dispatch exec`: desconectado del proceso MCP, sin expansión de shell.
- Sin acceso al sistema de archivos: el MCP puede ver la pantalla e interactuar con ella, pero no puede leer ni escribir archivos.
- Las herramientas del sistema faltantes generan mensajes de error claros que indican qué instalar.

## Licencia

MIT
