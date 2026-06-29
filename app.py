#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Tipografía Color Real — app local
Abre una interfaz web local y compila fuentes COLR/CPAL v1 con nanoemoji/fontTools.
"""
from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import sys
import threading
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse

APP_DIR = Path(__file__).resolve().parent
OUT_DIR = APP_DIR / "salidas"
PORT = int(os.environ.get("TIPO_COLOR_PORT", "8765"))


def safe_name(name: str) -> str:
    cleaned = re.sub(r"[^A-Za-z0-9_.-]+", "_", name or "MiFuente").strip("_")
    return cleaned or "MiFuente"


def normalize_svg(svg: str, width: int = 1000, height: int = 1000) -> str:
    svg = re.sub(r"<\?xml[^?]*\?>", "", svg or "", flags=re.I).strip()
    svg = re.sub(r"<!DOCTYPE[^>]*>", "", svg, flags=re.I).strip()
    if not re.search(r"<svg[\s>]", svg, flags=re.I):
        svg = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}">{svg}</svg>'
    if "xmlns=" not in svg[:400]:
        svg = re.sub(r"<svg", '<svg xmlns="http://www.w3.org/2000/svg"', svg, count=1, flags=re.I)
    if not re.search(r"viewBox=", svg[:600], flags=re.I):
        svg = re.sub(r"<svg", f'<svg viewBox="0 0 {width} {height}"', svg, count=1, flags=re.I)
    return svg



def apply_svg_translate(svg: str, tx: int = 0, ty: int = 0) -> str:
    """Wraps SVG contents in a transform without requiring external editors.
    Negative ty moves the drawing up inside the font box.
    """
    if not tx and not ty:
        return svg
    m = re.search(r"(<svg\b[^>]*>)", svg, flags=re.I | re.S)
    if not m:
        return svg
    open_tag = m.group(1)
    start = m.end()
    close = re.search(r"</svg\s*>", svg, flags=re.I)
    if not close:
        return svg
    inner = svg[start:close.start()]
    transform = f'translate({int(tx)} {int(ty)})'
    return svg[:start] + f'<g transform="{transform}">' + inner + '</g>' + svg[close.start():]

def nanoemoji_cmd() -> list[str] | None:
    exe = shutil.which("nanoemoji")
    if exe:
        return [exe]
    # Fallback: python -m nanoemoji
    try:
        subprocess.run([sys.executable, "-m", "nanoemoji", "--help"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=False, timeout=8)
        return [sys.executable, "-m", "nanoemoji"]
    except Exception:
        return None


def compile_font(payload: dict) -> dict:
    family = payload.get("familyName") or "MiFuenteColor"
    family_file = safe_name(family)
    units_per_em = int(payload.get("unitsPerEm") or 1000)
    ascender = int(payload.get("ascender") or 850)
    descender = int(payload.get("descender") or -150)
    y_offset = int(payload.get("yOffset") or 0)
    glyphs = payload.get("glyphs") or {}

    valid_items = []
    for ch, item in glyphs.items():
        svg = (item or {}).get("svg", "").strip()
        if svg:
            valid_items.append((ch, item))
    if not valid_items:
        raise RuntimeError("No hay letras con SVG. Pega al menos un SVG en una casilla.")

    cmd_base = nanoemoji_cmd()
    if not cmd_base:
        raise RuntimeError("No encuentro nanoemoji. Ejecuta primero INSTALAR_DEPENDENCIAS_WINDOWS.bat o: python -m pip install -r requirements.txt")

    OUT_DIR.mkdir(exist_ok=True)
    work = OUT_DIR / family_file
    glyph_dir = work / "glyphs"
    glyph_dir.mkdir(parents=True, exist_ok=True)

    project_json = work / f"{family_file}_proyecto_color.json"
    project_json.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")

    svg_paths = []
    for ch, item in valid_items:
        cp = ord(ch)
        width = int(item.get("width") or units_per_em)
        height = int(item.get("height") or units_per_em)
        svg = normalize_svg(item.get("svg", ""), width, height)
        svg = apply_svg_translate(svg, 0, y_offset)
        out_svg = glyph_dir / f"emoji_u{cp:04X}.svg"
        out_svg.write_text(svg, encoding="utf-8")
        svg_paths.append(str(out_svg))

    output_file = work / f"{family_file}-COLOR-COLR-v1.ttf"
    config_file = work / "nanoemoji.toml"
    config_file.write_text("\n".join([
        f'family = "{family}"',
        f'output_file = "{output_file}"',
        'color_format = "glyf_colr_1"',
        f'upem = {units_per_em}',
        f'ascender = {ascender}',
        f'descender = {descender}',
        'width = 1000',
        ''
    ]), encoding="utf-8")

    cmd = [*cmd_base, "--config", str(config_file), *svg_paths]
    proc = subprocess.run(cmd, cwd=str(work), capture_output=True, text=True, timeout=180)
    if proc.returncode != 0:
        raise RuntimeError((proc.stderr or proc.stdout or "nanoemoji falló").strip())
    if not output_file.exists():
        raise RuntimeError("nanoemoji terminó, pero no encuentro la fuente generada.")

    return {
        "ok": True,
        "font": str(output_file),
        "project": str(project_json),
        "folder": str(work),
        "stdout": proc.stdout[-3000:],
    }


class Handler(BaseHTTPRequestHandler):
    def log_message(self, fmt, *args):
        return

    def send_json(self, data: dict, status: int = 200):
        raw = json.dumps(data, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)

    def do_GET(self):
        path = urlparse(self.path).path
        if path == "/" or path == "/index.html":
            p = APP_DIR / "index.html"
            raw = p.read_bytes()
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(raw)))
            self.end_headers()
            self.wfile.write(raw)
            return
        if path == "/api/status":
            self.send_json({"ok": True, "nanoemoji": bool(nanoemoji_cmd()), "outDir": str(OUT_DIR)})
            return
        self.send_error(404)

    def do_POST(self):
        path = urlparse(self.path).path
        if path != "/api/compile":
            self.send_error(404)
            return
        try:
            length = int(self.headers.get("Content-Length", "0"))
            payload = json.loads(self.rfile.read(length).decode("utf-8"))
            result = compile_font(payload)
            self.send_json(result)
        except Exception as exc:
            self.send_json({"ok": False, "error": str(exc)}, 500)


def main():
    OUT_DIR.mkdir(exist_ok=True)
    server = ThreadingHTTPServer(("127.0.0.1", PORT), Handler)
    url = f"http://127.0.0.1:{PORT}/"
    print("Tipografía Color Real")
    print("Abriendo:", url)
    threading.Timer(0.8, lambda: webbrowser.open(url)).start()
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nCerrando app...")


if __name__ == "__main__":
    main()
