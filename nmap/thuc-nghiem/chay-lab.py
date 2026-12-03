#!/usr/bin/env python3
"""Lab Nmap chỉ quét 127.0.0.1; mỗi lần chạy tạo một thư mục riêng."""
import datetime
import http.server
import json
import pathlib
import platform
import shlex
import shutil
import socket
import subprocess
import threading
import xml.etree.ElementTree as ET

ROOT = pathlib.Path(__file__).resolve().parent
TITLE = "Nmap Local Lab"


class Handler(http.server.BaseHTTPRequestHandler):
    def handle(self):
        try:
            super().handle()
        except (ConnectionResetError, BrokenPipeError):
            # Nmap có thể đóng kết nối ngay sau khi thăm dò; đây không phải lỗi lab.
            pass

    def do_GET(self):
        data = ("<!doctype html><html><head><title>" + TITLE
                + "</title></head><body>Nmap local experiment</body></html>").encode()
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def log_message(self, fmt, *args):
        pass


def run_lab():
    if shutil.which("nmap") is None:
        raise SystemExit("Chưa tìm thấy nmap trong PATH. Hãy cài Nmap trước.")
    stamp = datetime.datetime.now(datetime.timezone.utc).strftime("%Y%m%dT%H%M%S.%fZ")
    out = ROOT / "ket-qua" / ("lan-chay-" + stamp)
    out.mkdir(parents=True, exist_ok=False)
    manifest = {
        "created_utc": stamp, "target": "127.0.0.1",
        "platform": platform.system() + " " + platform.release(),
        "python": platform.python_version(),
        "nmap_version": subprocess.check_output(["nmap", "--version"], text=True),
        "provenance": "Chạy tự động trên máy thực thi script; không phải máy của nhóm sinh viên nếu chưa tự chạy lại.",
        "cases": [], "checks": [], "status": "running",
    }
    server = None
    thread = None
    guard = socket.socket()

    def scan(case, options):
        prefix = out / case
        cmd = ["nmap", "-n", "-Pn", "-sT", "--reason", "-p", "18080,18081",
               *options, "-oN", str(prefix.with_suffix(".nmap")),
               "-oX", str(prefix.with_suffix(".xml")), "127.0.0.1"]
        entry = {"id": case, "command": shlex.join(cmd),
                 "started_utc": datetime.datetime.now(datetime.timezone.utc).isoformat()}
        manifest["cases"].append(entry)
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=180)
        prefix.with_suffix(".txt").write_text(result.stdout + result.stderr, encoding="utf-8")
        entry["returncode"] = result.returncode
        if result.returncode:
            raise RuntimeError("Nmap thất bại ở " + case + "; xem file .txt")
        xml = ET.parse(prefix.with_suffix(".xml"))
        if xml.find("./runstats/finished").get("exit") != "success":
            raise RuntimeError("XML không xác nhận hoàn thành: " + case)
        ports = {p.get("portid"): p.find("state").get("state")
                 for p in xml.findall("./host/ports/port")}
        entry["ports"] = ports
        return xml, ports

    def check(condition, message):
        if not condition:
            raise AssertionError(message)
        manifest["checks"].append(message)

    try:
        # Giữ cổng đối chứng mà không listen để tránh dịch vụ khác chiếm trong lab.
        guard.bind(("127.0.0.1", 18081))
        server = http.server.ThreadingHTTPServer(("127.0.0.1", 18080), Handler,
                                                 bind_and_activate=False)
        server.server_bind()
        _, ports = scan("01-truoc-khi-bat", [])
        check(ports == {"18080": "closed", "18081": "closed"}, "Ban đầu: cả hai cổng closed")
        server.server_activate()
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        _, ports = scan("02-da-bat-http", [])
        check(ports == {"18080": "open", "18081": "closed"}, "Bật HTTP: 18080 open, 18081 closed")
        xml, _ = scan("03-nhan-dien-dich-vu", ["-sV", "--version-light"])
        service = xml.find("./host/ports/port[@portid='18080']/service")
        check(service is not None and service.get("name") == "http"
              and service.get("method") == "probed", "Nhận diện HTTP bằng probe, không chỉ tra số cổng")
        xml, _ = scan("04-nse-http-title", ["-sV", "--version-light", "--script", "http-title"])
        script = xml.find("./host/ports/port[@portid='18080']/script[@id='http-title']")
        check(script is not None and TITLE in script.get("output", ""), "NSE đọc đúng tiêu đề Nmap Local Lab")
        server.shutdown()
        thread.join(timeout=5)
        thread = None
        server.server_close()
        server = None
        _, ports = scan("05-sau-khi-tat", [])
        check(ports == {"18080": "closed", "18081": "closed"}, "Tắt HTTP: cả hai cổng trở lại closed")
        manifest["status"] = "passed"
    except Exception as exc:
        manifest["status"] = "failed"
        manifest["error"] = str(exc)
        raise
    finally:
        if server is not None:
            if thread is not None:
                server.shutdown()
                thread.join(timeout=5)
            server.server_close()
        guard.close()
        (out / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
        print(out)
        print("Trạng thái:", manifest["status"])


if __name__ == "__main__":
    run_lab()
