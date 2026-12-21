#!/usr/bin/env python3
"""Start configured FFmpeg sources only while their Icecast mounts are requested."""

from __future__ import annotations

import http.client
import json
import logging
import signal
import subprocess
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import quote, urlsplit


LISTEN_PORT = 8002
ICECAST_PORT = 8000
IDLE_TIMEOUT_SECONDS = 60
START_TIMEOUT_SECONDS = 20
PROBE_INTERVAL_SECONDS = 0.25
PROBE_TIMEOUT_SECONDS = 2
READ_SIZE = 64 * 1024
HOP_BY_HOP_HEADERS = {
    "connection",
    "keep-alive",
    "proxy-authenticate",
    "proxy-authorization",
    "te",
    "trailer",
    "transfer-encoding",
    "upgrade",
}

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
LOGGER = logging.getLogger("icecast-stream-gateway")


def load_streams() -> dict[str, dict[str, str]]:
    with open("/data/options.json", encoding="utf-8") as options_file:
        options = json.load(options_file)

    streams: dict[str, dict[str, str]] = {}
    for stream in options.get("streams", []):
        mountpoint = str(stream["mountpoint"]).strip("/")
        if not mountpoint:
            raise ValueError("Stream mountpoint cannot be empty")
        if mountpoint in streams:
            raise ValueError(f"Duplicate stream mountpoint: {mountpoint}")
        streams[mountpoint] = {
            "name": str(stream["name"]),
            "stream_url": str(stream["stream_url"]),
            "transcoding": str(stream.get("transcoding") or "mp3"),
            "genre": str(stream.get("genre") or ""),
            "website_url": str(stream.get("website_url") or ""),
        }
    return streams


class ManagedStream:
    def __init__(self, mountpoint: str, config: dict[str, str]) -> None:
        self.mountpoint = mountpoint
        self.config = config
        self.lock = threading.RLock()
        self.process: subprocess.Popen[bytes] | None = None
        self.listeners = 0
        self.idle_since: float | None = None

    @property
    def path(self) -> str:
        return "/" + quote(self.mountpoint, safe="/")

    def _command(self) -> list[str]:
        audio_args = (
            ["-c:a", "copy"]
            if self.config["transcoding"] == "copy"
            else ["-c:a", "libmp3lame", "-b:a", "128k"]
        )
        return [
            "ffmpeg",
            "-hide_banner",
            "-loglevel",
            "error",
            "-nostats",
            "-re",
            "-i",
            self.config["stream_url"],
            *audio_args,
            "-ice_name",
            self.config["name"],
            "-ice_description",
            self.config["stream_url"],
            "-ice_genre",
            self.config["genre"],
            "-ice_url",
            self.config["website_url"],
            "-content_type",
            "audio/mpeg",
            "-f",
            "mp3",
            f"icecast://source:password@127.0.0.1:{ICECAST_PORT}{self.path}",
        ]

    def _source_ready(self) -> bool:
        connection = http.client.HTTPConnection(
            "127.0.0.1", ICECAST_PORT, timeout=PROBE_TIMEOUT_SECONDS
        )
        try:
            connection.request("GET", self.path, headers={"User-Agent": "Icecast source probe"})
            response = connection.getresponse()
            return response.status == 200
        except (OSError, http.client.HTTPException):
            return False
        finally:
            connection.close()

    def ensure_started(self) -> None:
        with self.lock:
            if self.process is None or self.process.poll() is not None:
                LOGGER.info("Starting FFmpeg for mountpoint %s", self.mountpoint)
                self.process = subprocess.Popen(
                    self._command(),
                    stdin=subprocess.DEVNULL,
                    stdout=subprocess.DEVNULL,
                )
                self.idle_since = time.monotonic()
            elif self.listeners == 0:
                self.idle_since = time.monotonic()
            process = self.process

        deadline = time.monotonic() + START_TIMEOUT_SECONDS
        while time.monotonic() < deadline:
            if process.poll() is not None:
                raise RuntimeError(f"FFmpeg exited before mountpoint {self.mountpoint} became ready")
            if self._source_ready():
                return
            time.sleep(PROBE_INTERVAL_SECONDS)
        raise TimeoutError(f"Mountpoint {self.mountpoint} did not become ready in time")

    def add_listener(self) -> None:
        with self.lock:
            if self.process is None or self.process.poll() is not None:
                raise RuntimeError(f"FFmpeg stopped for mountpoint {self.mountpoint}")
            self.listeners += 1
            self.idle_since = None

    def remove_listener(self) -> None:
        with self.lock:
            self.listeners = max(0, self.listeners - 1)
            if self.listeners == 0:
                self.idle_since = time.monotonic()

    def stop_if_idle(self, now: float) -> None:
        with self.lock:
            if self.listeners != 0 or self.idle_since is None:
                return
            if now - self.idle_since < IDLE_TIMEOUT_SECONDS:
                return
            process = self.process
            self.process = None
            self.idle_since = None

        if process is not None and process.poll() is None:
            LOGGER.info("Stopping idle FFmpeg for mountpoint %s", self.mountpoint)
            process.terminate()
            try:
                process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                process.kill()
                process.wait()

    def stop(self) -> None:
        with self.lock:
            process = self.process
            self.process = None
            self.idle_since = None
        if process is not None and process.poll() is None:
            process.terminate()
            try:
                process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                process.kill()
                process.wait()


class StreamManager:
    def __init__(self, streams: dict[str, dict[str, str]]) -> None:
        self.streams = {name: ManagedStream(name, config) for name, config in streams.items()}
        self._stop_event = threading.Event()
        self._monitor = threading.Thread(target=self._monitor_idle_streams, daemon=True)
        self._monitor.start()

    def find_stream(self, request_path: str) -> ManagedStream | None:
        requested_path = urlsplit(request_path).path
        for mountpoint, stream in self.streams.items():
            if requested_path == "/" + quote(mountpoint, safe="/"):
                return stream
        return None

    def _monitor_idle_streams(self) -> None:
        while not self._stop_event.wait(1):
            now = time.monotonic()
            for stream in self.streams.values():
                stream.stop_if_idle(now)

    def close(self) -> None:
        self._stop_event.set()
        for stream in self.streams.values():
            stream.stop()


class GatewayHandler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.0"
    server_version = "IcecastStreamGateway/1.0"
    manager: StreamManager

    def do_GET(self) -> None:
        self._proxy_request(count_listener=True)

    def do_HEAD(self) -> None:
        self._proxy_request(count_listener=False)

    def do_POST(self) -> None:
        self._proxy_request(count_listener=False)

    def do_OPTIONS(self) -> None:
        self._proxy_request(count_listener=False)

    def _proxy_request(self, count_listener: bool) -> None:
        stream = self.manager.find_stream(self.path)
        listener_added = False
        response_started = False
        if stream is not None:
            try:
                stream.ensure_started()
                if count_listener:
                    stream.add_listener()
                    listener_added = True
            except (OSError, RuntimeError, TimeoutError) as error:
                LOGGER.warning("Could not start mountpoint %s: %s", stream.mountpoint, error)
                self.send_error(503, "Stream is starting or its source is unavailable", explain=str(error))
                return

        connection = http.client.HTTPConnection("127.0.0.1", ICECAST_PORT, timeout=30)
        request_headers = {
            name: value
            for name, value in self.headers.items()
            if name.lower() not in HOP_BY_HOP_HEADERS
            and name.lower() not in {"host", "content-length"}
        }
        request_headers["Connection"] = "close"
        try:
            connection.request(self.command, self.path, headers=request_headers)
            response = connection.getresponse()
            self.send_response(response.status, response.reason)
            for name, value in response.getheaders():
                if name.lower() not in HOP_BY_HOP_HEADERS:
                    self.send_header(name, value)
            self.send_header("Connection", "close")
            self.end_headers()
            response_started = True
            if self.command != "HEAD":
                while True:
                    chunk = response.read(READ_SIZE)
                    if not chunk:
                        break
                    self.wfile.write(chunk)
                    self.wfile.flush()
        except (BrokenPipeError, ConnectionResetError):
            pass
        except (OSError, http.client.HTTPException) as error:
            LOGGER.warning("Icecast proxy request failed for %s: %s", self.path, error)
            if not response_started and not self.wfile.closed:
                try:
                    self.send_error(502, "Icecast upstream unavailable")
                except (BrokenPipeError, ConnectionResetError):
                    pass
        finally:
            connection.close()
            if listener_added and stream is not None:
                stream.remove_listener()
            self.close_connection = True

    def log_message(self, format_string: str, *args: object) -> None:
        LOGGER.info("%s - %s", self.address_string(), format_string % args)


class GatewayServer(ThreadingHTTPServer):
    daemon_threads = True
    allow_reuse_address = True


def main() -> None:
    streams = load_streams()
    manager = StreamManager(streams)

    class BoundGatewayHandler(GatewayHandler):
        pass

    BoundGatewayHandler.manager = manager
    server = GatewayServer(("0.0.0.0", LISTEN_PORT), BoundGatewayHandler)

    def shutdown(_signum: int, _frame: object) -> None:
        threading.Thread(target=server.shutdown, daemon=True).start()

    signal.signal(signal.SIGTERM, shutdown)
    signal.signal(signal.SIGINT, shutdown)
    LOGGER.info("On-demand stream gateway listening on port %s", LISTEN_PORT)
    try:
        server.serve_forever()
    finally:
        server.server_close()
        manager.close()


if __name__ == "__main__":
    main()
