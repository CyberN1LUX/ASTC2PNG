<div align="center">

# 🎨 ASTC → PNG Converter

![Banner](docs/images/banner.png)

**A Flask web app + REST API that converts G-Box / Free Fire `.astc` texture icons into normal `.png` images — either by uploading files or by simply typing an Item ID.**

[![Python](https://img.shields.io/badge/Python-3.11-3776ab?logo=python&logoColor=white)](runtime.txt)
[![Flask](https://img.shields.io/badge/Flask-Web%20App-black?logo=flask&logoColor=white)](https://flask.palletsprojects.com/)
[![Pillow](https://img.shields.io/badge/Pillow-Image%20Kit-ffa500?logo=opencv&logoColor=white)](https://python-pillow.org/)
[![astcenc](https://img.shields.io/badge/ARM-astcenc-green?logo=arm&logoColor=white)](https://github.com/ARM-software/astc-encoder)
[![Render](https://img.shields.io/badge/Deploy-Render-46e3b7?logo=render&logoColor=black)](render.yaml)
[![Vercel](https://img.shields.io/badge/Deploy-Vercel-000?logo=vercel&logoColor=white)](vercel.json)
[![License](https://img.shields.io/badge/License-MIT-blue)](#license)

</div>

---

## 📑 Table of Contents

- [What is this?](#-what-is-this)
- [Why ASTC?](#-why-astc)
- [Features](#-features)
- [Live Demo](#-live-demo)
- [How It Works (Visual Pipeline)](#-how-it-works-visual-pipeline)
- [Architecture](#-architecture)
- [Project Structure](#-project-structure)
- [Installation & Run](#-installation--run)
- [API Reference](#-api-reference)
- [Deployment](#-deployment)
- [Troubleshooting](#-troubleshooting)
- [Tech Stack](#-tech-stack)
- [License](#-license)

---

## 🔍 What is this?

Games like **Garena Free Fire** store their item icons on a CDN in **ASTC** format
(*Adaptive Scalable Texture Compression*) — a GPU-only, block-compressed image
format that normal image viewers, browsers and editors **cannot open**.

This project gives you a tiny web tool where you can:

| Mode | You give it | You get back |
|------|-------------|--------------|
| 📤 **Upload mode** | one or many `.astc` files | PNG previews + a **ZIP download** |
| 🆔 **Item-ID mode** | just a numeric Free Fire item ID (e.g. `8102`) | the icon fetched from the official CDN → converted **PNG** |
| 🔌 **API mode** | HTTP request | raw PNG bytes or ZIP — no browser needed |

Under the hood it shells out to ARM's official **`astcenc`** decoder (bundled in
[`bin/`](bin/)) and uses **Pillow** to re-encode the result as PNG.

---

## 🧠 Why ASTC?

```text
ASTC  =  how GPUs store textures          PNG = how humans/browsers view images
┌──────────────────────────┐              ┌──────────────────────────┐
│ ▓▓▓ ░░░ ▒▒▒ ███  blocks  │   astcenc    │ ████████████████████████ │
│ 6×6 / 8×8 pixel blocks,  │  ─────────►  │ full RGBA pixels,        │
│ tiny file, not viewable  │   decode     │ previewable everywhere   │
└──────────────────────────┘              └──────────────────────────┘
```

ASTC files start with the magic bytes `13 AB A1 5C` — the app validates this
before attempting any conversion, so garbage uploads fail gracefully instead of
crashing.

---

## ✨ Features

- 🖥️ **Clean Tailwind CSS web UI** — mobile-friendly, big touch targets, live preview grid
- 🗂️ **Bulk conversion** — drop many `.astc` files at once, download everything as one ZIP
- 🆔 **CDN fetch by Item ID** — no file hunting; type the number, get the icon
- 🔄 **Smart profile fallback** — automatically tries `-dl → -ds → -dh → -dH` until one decodes
- 🧪 **Magic-byte validation** — rejects non-ASTC uploads (`13 AB A1 5C` header check)
- 🧹 **Zero leftover files** — every temp `.astc`/`.tga` is deleted in a `finally` block
- 🌐 **REST API** — `/api/convert` and `/api/fetch` for scripting / bots
- 🚀 **One-click deploy** — ready-made [`render.yaml`](render.yaml) blueprint *and* [`vercel.json`](vercel.json)
- 💾 **Cross-platform binaries bundled** — SSE2 / SSE4.1 / AVX2 builds for Linux & Windows in [`bin/`](bin/)

---

## 🎬 Live Demo

<div align="center">

![Conversion demo](docs/images/demo-conversion.png)

*Left: what an ASTC icon looks like when naively displayed (blocky 6×6 compression blocks).
Middle: decoded & re-encoded as PNG. Right: a second item converted via the Item-ID flow.*

</div>

---

## 🔧 How It Works (Visual Pipeline)

<div align="center">

![Workflow](docs/images/workflow.png)

</div>

Step-by-step explanation of [`app.py`](app.py):

1. **INPUT** — The user either uploads `.astc` files (`multipart/form-data` POST to `/`)
   or enters an Item ID, which makes the server GET
   `https://dl.cdn.freefiremobile.com/live/ABHotUpdates/IconCDN/android/<id>_rgb.astc`.
2. **VALIDATE** — The first 4 bytes are checked against the ASTC magic `13 AB A1 5C`.
   Invalid files are reported per-file and skipped.
3. **DECODE** — `subprocess.run()` invokes `bin/astcenc-avx2` writing an intermediate
   `.tga`. If one block-profile fails, the next is tried: `-dl`, `-ds`, `-dh`, `-dH`.
4. **ENCODE** — Pillow opens the TGA, thumbnails it to ≤ 200 px for the preview, and
   saves full-quality PNG bytes (also base64-inlined into the page for instant preview).
5. **OUTPUT** — Results render as a card grid; successful PNGs are zipped and stored in
   the server-side session for the **Download All (ZIP)** button (`/download_zip`).

---

## 🏗️ Architecture

<div align="center">

![Architecture](docs/images/architecture.png)

</div>

```mermaid
sequenceDiagram
    participant U as 👤 User Browser
    participant F as ⚙️ Flask (app.py)
    participant C as ☁️ Free Fire CDN
    participant A as 🧩 astcenc binary
    participant P as 🖼️ Pillow

    U->>F: POST / (files[] or item_id)
    alt Item ID given
        F->>C: GET {id}_rgb.astc
        C-->>F: ASTC bytes
    end
    F->>F: validate magic bytes 13 AB A1 5C
    loop profiles: -dl, -ds, -dh, -dH
        F->>A: astcenc -dX temp.astc temp.tga
        A-->>F: TGA output (or error → try next)
    end
    F->>P: Image.open(tga) → save PNG
    P-->>F: PNG bytes
    F-->>U: HTML preview grid + ZIP ready
    U->>F: GET /download_zip
    F-->>U: 📦 converted_pngs.zip
```

---

## 📂 Project Structure

<div align="center">

![Project tree](docs/images/project-tree.png)

</div>

| File | Role |
|------|------|
| [`app.py`](app.py) | All routes, the ASTC→PNG pipeline, temp-file cleanup, REST API |
| [`templates/index.html`](templates/index.html) | Tailwind UI: upload form, Item-ID form, preview cards, ZIP button |
| [`bin/`](bin/) | Bundled `astcenc` decoder binaries (Linux ELF + Windows `.exe`, SSE2/SSE4.1/AVX2) |
| [`requirements.txt`](requirements.txt) | `flask`, `Pillow`, `gunicorn`, `flask-session`, `requests` |
| [`render.yaml`](render.yaml) | Render blueprint: build script `chmod +x`s the binary, starts gunicorn |
| [`vercel.json`](vercel.json) | Vercel serverless routing (`index.py` entrypoint) |
| [`wsgi.py`](wsgi.py) / [`index.py`](index.py) | WSGI entrypoints for gunicorn / serverless hosts |
| [`runtime.txt`](runtime.txt) | Pins `python-3.11` |

---

## 🚀 Installation & Run

### 1️⃣ Clone & install

```bash
git clone https://github.com/<your-username>/astc-to-png.git
cd astc-to-png
pip install -r requirements.txt
```

### 2️⃣ Make sure the decoder is executable (Linux/macOS)

```bash
chmod +x bin/astcenc-avx2      # done automatically by render.yaml too
```

### 3️⃣ Run locally

```bash
python app.py                  # dev server → http://localhost:5000
# or production-style:
gunicorn app:app --bind 0.0.0.0:5000
```

### 4️⃣ Open the app

Visit **http://localhost:5000**, drop some `.astc` files or type an item ID, hit **Convert** 🎉

> ⚠️ On Apple Silicon Macs the bundled x86 `astcenc` may need Rosetta, or replace
> `ASTCENC_PATH` at the top of [`app.py`](app.py) with a native build.

---

## 🔌 API Reference

<div align="center">

![Endpoints](docs/images/api-endpoints.png)

</div>

### `POST /api/convert` — upload files

```bash
curl -X POST https://your-app.onrender.com/api/convert \
     -F "files=@8102_rgb.astc" -F "files=@8105_rgb.astc" \
     --output converted.zip
```

- 1 file → returns a single **PNG**
- multiple files → returns a **ZIP** of PNGs
- failure → `400 {"error": "<file>: reason"}`

### `GET /api/fetch` — convert by item id

```bash
curl "https://your-app.onrender.com/api/fetch?item_id=8102" --output 8102.png
```

### Web form endpoints

| Endpoint | Method | Purpose |
|----------|--------|---------|
| `/` | GET | Show converter UI |
| `/` | POST | Convert uploaded `files[]` and/or `item_id` |
| `/fetch_id` | POST | Legacy single-item lookup form endpoint |
| `/download_zip` | GET | Grab the ZIP of the last successful batch (session-based) |

---

## ☁️ Deployment

### Render.com (recommended — persistent server)

The included [`render.yaml`](render.yaml) blueprint does everything:

```yaml
buildCommand: pip install -r requirements.txt && chmod +x ./bin/astcenc-avx2
startCommand: gunicorn app:app --bind 0.0.0.0:$PORT
```

Just push the repo → **New + → Blueprint** → pick the repo. ✅

### Vercel

[`vercel.json`](vercel.json) maps all routes to `index.py` (`from wsgi import app`).
Note: serverless timeouts may cut off large batches, and the bundled binary is x86 —
Render/Fly/Railway is safer for heavy use.

---

## 🩺 Troubleshooting

| Symptom | Cause | Fix |
|---------|-------|-----|
| `astcenc binary not found` | missing/wrong path | ensure [`bin/astcenc-avx2`](bin/) exists; Windows uses `astcenc-avx2.exe` |
| `binary is not executable` | lost exec bit | `chmod +x bin/astcenc-avx2` |
| `Failed to convert with any profile` | file isn't plain LDR ASTC or is corrupt | verify magic bytes: `xxd file.astc \| head -1` should show `13ab a15c` |
| CDN fetch 404 | wrong item id / region | double-check the numeric Item ID |
| Empty/garbage preview | unsupported block size | try the desktop `astcenc` CLI manually to confirm |

---

## 🧰 Tech Stack

<p align="center">
  <img src="https://skillicons.dev/icons?i=py,flask,html,css,js,tailwind,git,vercel&perline=9" alt="Tech stack icons" />
</p>

| Layer | Technology | Where |
|-------|-----------|-------|
| Backend framework | **Flask** + flask-session | [`app.py`](app.py) |
| Texture decoding | **ARM astcenc** (subprocess) | [`bin/`](bin/) |
| Image encoding | **Pillow** (TGA → PNG, thumbnails) | [`app.py`](app.py) |
| HTTP client | **requests** (CDN fetches) | [`app.py`](app.py) |
| Frontend | **Tailwind CSS** (CDN) | [`templates/index.html`](templates/index.html) |
| Server / deploy | **gunicorn**, Render, Vercel | [`render.yaml`](render.yaml), [`vercel.json`](vercel.json) |

---

## 🙏 Acknowledgements

- [ARM Software — astc-encoder](https://github.com/ARM-software/astc-encoder) — the actual decoder doing the heavy lifting
- Garena Free Fire Icon CDN — source of the `.astc` item icons
- [Pillow](https://python-pillow.org/) and the [Flask](https://flask.palletsprojects.com/) community

## 📜 License

Distributed under the **MIT License** — free to use, modify and ship.
*(Converted game assets remain the property of Garena; use responsibly.)*

---

<div align="center">

**⭐ Star this repo if it saved you from opening 500 files in a hex editor!**

Made with ☕ + Python · README graphics generated by [`docs/make_assets.py`](docs/make_assets.py)

</div>
