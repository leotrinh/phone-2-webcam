"""Stream an Android phone camera through scrcpy-server (over adb) into the OBS Virtual Camera."""

import os
import shutil
import socket
import subprocess
import sys
import threading
import time

import av
import numpy as np
import pyvirtualcam

PORT = 27183
DEVICE_SERVER_PATH = "/data/local/tmp/scrcpy-server.jar"
PREVIEW_EVERY_N_FRAMES = 3
NO_WINDOW = subprocess.CREATE_NO_WINDOW if sys.platform == "win32" else 0


def bundled_dir():
    base = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))
    return os.path.join(base, "bundled")


def adb_path():
    # A system adb is preferred so we never fight an already-running adb server of a different version.
    return shutil.which("adb") or os.path.join(bundled_dir(), "adb.exe")


def run_adb(*args, timeout=15):
    return subprocess.run([adb_path(), *args], capture_output=True, text=True, timeout=timeout, creationflags=NO_WINDOW)


def connected_device():
    """Return the model name of the first authorized device, '' if none, or 'unauthorized'."""
    try:
        out = run_adb("devices", "-l").stdout
    except (OSError, subprocess.TimeoutExpired):
        return ""
    for line in out.splitlines()[1:]:
        parts = line.split()
        if len(parts) < 2:
            continue
        if parts[1] == "unauthorized":
            return "unauthorized"
        if parts[1] == "device":
            model = next((p.split(":", 1)[1] for p in parts if p.startswith("model:")), parts[0])
            return model.replace("_", " ")
    return ""


def even(n):
    return max(2, int(n) // 2 * 2)


def fit_frame(frame, rotation, out_w, out_h):
    """Rotate clockwise by `rotation` degrees and scale to exactly out_w x out_h; portrait results are pillarboxed so the virtual camera never changes size mid-call."""
    if rotation in (0, 180):
        if (frame.width, frame.height) != (out_w, out_h):
            frame = frame.reformat(width=out_w, height=out_h)
        rgb = frame.to_ndarray(format="rgb24")
        return rgb if rotation == 0 else np.ascontiguousarray(rgb[::-1, ::-1])
    # After a quarter turn the source width becomes the height, so scale it down until that height fits out_h.
    small = frame.reformat(width=out_h, height=even(out_h * out_h / out_w), format="rgb24").to_ndarray()
    turned = np.rot90(small, k=-1 if rotation == 90 else 1)
    canvas = np.zeros((out_h, out_w, 3), dtype=np.uint8)
    x = (out_w - turned.shape[1]) // 2
    canvas[:, x:x + turned.shape[1]] = turned
    return canvas


class PhoneStream:
    def __init__(self, on_status, on_preview):
        self.on_status = on_status
        self.on_preview = on_preview
        self.stop_event = threading.Event()
        self.restart_event = threading.Event()
        self.server_proc = None
        self.server_pushed = False
        self.thread = None
        self.rotation = 0
        self.facing = "back"
        self.size = "1280x720"

    @property
    def running(self):
        return self.thread is not None and self.thread.is_alive()

    def start(self, facing, size):
        self.facing, self.size = facing, size
        self.server_pushed = False
        self.stop_event.clear()
        self.thread = threading.Thread(target=self._run, daemon=True)
        self.thread.start()

    def stop(self):
        self.stop_event.set()
        self._kill_server()

    def switch_camera(self, facing):
        """Reopen the phone camera on the other side while keeping the virtual camera (and the Teams call) alive."""
        self.facing = facing
        if self.running:
            self.restart_event.set()
            self._kill_server()

    def _kill_server(self):
        if self.server_proc and self.server_proc.poll() is None:
            self.server_proc.kill()

    def _run(self):
        try:
            self._stream()
        except Exception as e:
            self.on_status(f"Lỗi: {e}", running=False)
        else:
            self.on_status("Đã tắt webcam.", running=False)
        finally:
            self._kill_server()
            run_adb("forward", "--remove", f"tcp:{PORT}")

    def _stream(self):
        if connected_device() in ("", "unauthorized"):
            raise RuntimeError("Chưa thấy điện thoại. Cắm cáp và bấm 'Cho phép' USB gỡ lỗi trên máy.")
        self.on_status("Đang khởi động camera điện thoại...")
        self._prepare_device()

        cam = None
        try:
            while not self.stop_event.is_set():
                self.restart_event.clear()
                cam = self._run_session(cam)
        finally:
            if cam:
                cam.close()

    def _prepare_device(self):
        if not self.server_pushed:
            push = run_adb("push", os.path.join(bundled_dir(), "scrcpy-server"), DEVICE_SERVER_PATH, timeout=60)
            if push.returncode != 0:
                raise RuntimeError(f"adb push lỗi: {push.stderr.strip()}")
            self.server_pushed = True
        run_adb("forward", f"tcp:{PORT}", "localabstract:scrcpy")

    def _run_session(self, cam):
        """Stream one phone-camera session until stop or a camera switch; returns the (possibly new) virtual camera."""
        with open(os.path.join(bundled_dir(), "scrcpy-version.txt"), encoding="ascii") as f:
            version = f.read().strip()
        server_args = [
            f"CLASSPATH={DEVICE_SERVER_PATH}", "app_process", "/", "com.genymobile.scrcpy.Server", version,
            "tunnel_forward=true", "audio=false", "control=false", "raw_stream=true",
            "video_source=camera", f"camera_facing={self.facing}", f"camera_size={self.size}",
            "video_codec=h264", "max_fps=30", "cleanup=false",
        ]
        self.server_proc = subprocess.Popen([adb_path(), "shell", *server_args], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, creationflags=NO_WINDOW)

        sock = self._connect()
        codec = av.CodecContext.create("h264", "r")
        frame_count = 0
        try:
            while not (self.stop_event.is_set() or self.restart_event.is_set()):
                try:
                    data = sock.recv(1 << 16)
                except OSError:
                    data = b""
                if self.stop_event.is_set() or self.restart_event.is_set():
                    break
                if not data:
                    raise RuntimeError("Điện thoại ngắt kết nối." + self._server_log())
                for packet in codec.parse(data):
                    for frame in codec.decode(packet):
                        if cam is None:
                            cam = pyvirtualcam.Camera(width=frame.width, height=frame.height, fps=30, backend="obs")
                        if frame_count == 0:
                            side = "sau" if self.facing == "back" else "trước"
                            self.on_status(f"Đang phát camera {side} {cam.width}x{cam.height}. Trong Teams chọn camera '{cam.device}'.", running=True)
                        rgb = fit_frame(frame, self.rotation, cam.width, cam.height)
                        cam.send(rgb)
                        frame_count += 1
                        if frame_count % PREVIEW_EVERY_N_FRAMES == 0:
                            self.on_preview(rgb)
        finally:
            sock.close()
            self._kill_server()
        return cam

    def _connect(self):
        # adb forward accepts the connection even before the server listens; an immediate EOF means "not ready yet".
        deadline = time.time() + 15
        while time.time() < deadline and not self.stop_event.is_set():
            if self.server_proc.poll() is not None:
                raise RuntimeError("scrcpy-server thoát sớm." + self._server_log())
            try:
                sock = socket.create_connection(("127.0.0.1", PORT), timeout=5)
                sock.settimeout(10)
                if sock.recv(1 << 16, socket.MSG_PEEK):
                    return sock
                sock.close()
            except OSError:
                pass
            time.sleep(0.2)
        raise RuntimeError("Hết thời gian chờ camera điện thoại." + self._server_log())

    def _server_log(self):
        if self.server_proc and self.server_proc.poll() is not None and self.server_proc.stdout:
            log = self.server_proc.stdout.read().decode(errors="replace").strip()
            return f"\n{log[-500:]}" if log else ""
        return ""
