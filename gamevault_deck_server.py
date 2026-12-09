#!/usr/bin/env python3
"""GameVault Deck Server — local network companion for GameVault iPhone.
Run from the Steam Deck desktop/terminal: python3 gamevault_deck_server.py
Scans ~/Emulation/roms read-only. It never deletes or modifies ROM files.
"""
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import hashlib, json, os, urllib.parse

HOST = "0.0.0.0"
PORT = 8765
PIN = os.environ.get("GAMEVAULT_PIN", "2468")
ROM_ROOT = Path.home() / "Emulation" / "roms"
EXTENSIONS = {".nsp", ".xci", ".nsz", ".xcz"}

def platform_for(path):
    parts = [p.lower().replace("-", "").replace("_", "") for p in path.parts]
    if "switch2" in parts or "switch2" in path.parent.name.lower().replace("-", ""):
        return "Switch 2"
    if "switch" in parts:
        return "Switch 1"
    return "Andere"

def scan():
    found, seen = [], {}
    if ROM_ROOT.exists():
        for p in ROM_ROOT.rglob("*"):
            if not p.is_file() or p.suffix.lower() not in EXTENSIONS:
                continue
            try:
                h = hashlib.sha256()
                with p.open("rb") as f:
                    for chunk in iter(lambda: f.read(1024 * 1024), b""):
                        h.update(chunk)
                digest = h.hexdigest()
                item = {"name": p.stem, "file": p.name, "platform": platform_for(p),
                        "relative_path": str(p.relative_to(ROM_ROOT)), "size": p.stat().st_size,
                        "sha256": digest}
                item["duplicate_group"] = digest
                found.append(item)
                seen[digest] = seen.get(digest, 0) + 1
            except (OSError, PermissionError):
                continue
    for item in found:
        item["duplicate_count"] = seen[item["sha256"]]
    return found

class Handler(BaseHTTPRequestHandler):
    def send_json(self, code, payload):
        body = json.dumps(payload, ensure_ascii=False).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Headers", "X-GameVault-PIN, Content-Type")
        self.send_header("Access-Control-Allow-Methods", "GET, OPTIONS")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)
    def do_OPTIONS(self):
        self.send_response(204)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Headers", "X-GameVault-PIN, Content-Type")
        self.send_header("Access-Control-Allow-Methods", "GET, OPTIONS")
        self.end_headers()
    def do_GET(self):
        if self.headers.get("X-GameVault-PIN", "") != PIN:
            return self.send_json(401, {"error": "PIN incorrect"})
        path = urllib.parse.urlparse(self.path).path
        if path == "/api/status":
            return self.send_json(200, {"app": "GameVault Deck Server", "version": "0.1",
                                        "rom_root": str(ROM_ROOT), "exists": ROM_ROOT.exists()})
        if path == "/api/games":
            games = scan()
            return self.send_json(200, {"count": len(games), "games": games})
        return self.send_json(404, {"error": "Not found"})
    def log_message(self, fmt, *args):
        print("[GameVault]", fmt % args)

if __name__ == "__main__":
    print("GameVault Deck Server läuft auf Port", PORT)
    print("ROM-Ordner:", ROM_ROOT)
    print("PIN:", PIN, "(ändere ihn mit GAMEVAULT_PIN=deinePIN)")
    print("Im selben WLAN im Browser: http://<STEAM-DECK-IP>:%d/api/status" % PORT)
    ThreadingHTTPServer((HOST, PORT), Handler).serve_forever()
