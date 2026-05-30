# ⚒ DevToolbox

A powerful developer & everyday toolbox built with Python and CustomTkinter.

## Features

### Dev Tools
- **JSON Formatter** — Format, validate, minify JSON
- **Regex Tester** — Live regex matching with group breakdown
- **Hash Generator** — MD5, SHA-1, SHA-256, SHA-512, BLAKE2b with optional HMAC
- **JWT Decoder** — Decode header/payload, check expiry
- **HTTP Client** — Full REST client with headers, body, auth tabs

### Text Tools
- **Text Sorter** — Sort, deduplicate, reverse lines
- **Diff Viewer** — Unified/context diff between two texts
- **Markdown Preview** — Live side-by-side preview

### Generators
- **UUID Generator** — v1, v4, v5 with options
- **Password Generator** — Customizable with strength meter
- **Cron Builder** — Visual cron editor with next-run preview

### Normal Tools
- **Calculator** — Scientific calculator with history
- **Unit Converter** — 8 categories: length, weight, temp, speed, area, volume, data, time
- **Date & Time** — Timestamp converter, date diff, age calculator, world clock

## Installation

```bash
pip install -r requirements.txt
python main.py
```

## Settings

Stored at `~/.devtoolbox/settings.json`

## Project structure

```
DevToolbox/
  main.py           ← entry point
  app.py            ← main window + sidebar + navigation
  settings_page.py  ← settings panel
  config/
    settings.py     ← load/save settings
  tools/
    base_tool.py    ← base class all tools inherit
    dev/            ← developer tools
    text/           ← text tools
    generators/     ← generator tools
    normal/         ← everyday tools
  utils/
    helpers.py      ← shared utilities
```
