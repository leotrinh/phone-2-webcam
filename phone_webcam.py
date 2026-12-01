"""Phone Webcam: one-click app that turns an Android phone camera into a webcam for Teams."""

import threading
import time
from tkinter import messagebox

import customtkinter as ctk
from PIL import Image

import virtual_camera_driver
from phone_stream import PhoneStream, connected_device

PREVIEW_SIZE = (400, 225)
DEVICE_POLL_SECONDS = 2
FACING = {"Camera sau": "back", "Camera trước": "front"}
SIZES = ["1280x720", "1920x1080", "640x480"]

OK_COLOR = "#2ecc71"
BAD_COLOR = "#e74c3c"
WARN_COLOR = "#f39c12"
START_COLOR = ("#1f9d55", "#1f9d55")
STOP_COLOR = ("#c0392b", "#c0392b")


class StatusRow(ctk.CTkFrame):
    def __init__(self, master, title):
        super().__init__(master, fg_color="transparent")
        self.dot = ctk.CTkLabel(self, text="●", width=16, text_color=WARN_COLOR)
        self.dot.pack(side="left")
        ctk.CTkLabel(self, text=title, font=ctk.CTkFont(size=13, weight="bold")).pack(side="left", padx=(4, 0))
        self.action = ctk.CTkButton(self, text="", width=90, height=26)
        self.value = ctk.CTkLabel(self, text="Đang kiểm tra...", text_color="gray70")
        self.value.pack(side="right")

    def set(self, text, color, action_text=None, action=None):
        self.dot.configure(text_color=color)
        self.value.configure(text=text)
        if action_text:
            self.action.configure(text=action_text, command=action)
            self.action.pack(side="right", padx=(8, 0))
        else:
            self.action.pack_forget()


class App(ctk.CTk):
    def __init__(self):
        super().__init__()
        ctk.set_appearance_mode("dark")
        self.title("Phone Webcam")
        self.resizable(False, False)

        self.stream = PhoneStream(self.on_stream_status, self.on_preview)
        self.closing = False
        self.preview_pending = None

        body = ctk.CTkFrame(self, fg_color="transparent")
        body.pack(padx=20, pady=18)

        ctk.CTkLabel(body, text="Phone Webcam", font=ctk.CTkFont(size=22, weight="bold")).pack(anchor="w")
        ctk.CTkLabel(body, text="Dùng camera điện thoại làm webcam cho Teams", text_color="gray60").pack(anchor="w", pady=(0, 12))

        checks = ctk.CTkFrame(body, corner_radius=12)
        checks.pack(fill="x")
        self.phone_row = StatusRow(checks, "Điện thoại")
        self.phone_row.pack(fill="x", padx=14, pady=(12, 4))
        self.driver_row = StatusRow(checks, "Driver webcam")
        self.driver_row.pack(fill="x", padx=14, pady=(4, 12))

        self.preview = ctk.CTkLabel(body, text="Chưa phát", width=PREVIEW_SIZE[0], height=PREVIEW_SIZE[1],
                                    corner_radius=12, fg_color=("gray85", "gray14"), text_color="gray50")
        self.preview.pack(pady=14)
        # CTkLabel cannot clear an image with image=None (the stale Tk image breaks later updates), so a transparent placeholder is swapped in instead.
        blank = Image.new("RGBA", (1, 1), (0, 0, 0, 0))
        self.blank_preview = ctk.CTkImage(light_image=blank, dark_image=blank, size=PREVIEW_SIZE)
        self.preview.configure(image=self.blank_preview)

        options = ctk.CTkFrame(body, fg_color="transparent")
        options.pack(fill="x")
        self.facing = ctk.CTkSegmentedButton(options, values=list(FACING), command=self.on_facing_change)
        self.facing.set("Camera sau")
        self.facing.pack(side="left")
        self.size = ctk.CTkOptionMenu(options, values=SIZES, width=120)
        self.size.set(SIZES[0])
        self.size.pack(side="right")
        self.rotate = ctk.CTkButton(options, text=self.rotate_label(), width=84, fg_color="gray25", hover_color="gray35",
                                    command=self.rotate_next)
        self.rotate.pack(side="right", padx=8)

        self.button = ctk.CTkButton(body, text="▶  Bật webcam", height=44, corner_radius=10,
                                    font=ctk.CTkFont(size=15, weight="bold"), fg_color=START_COLOR, command=self.toggle)
        self.button.pack(fill="x", pady=(14, 8))

        self.status = ctk.CTkLabel(body, text="", text_color="gray70", wraplength=PREVIEW_SIZE[0], justify="left")
        self.status.pack(anchor="w")

        self.protocol("WM_DELETE_WINDOW", self.close)
        self.refresh_driver()
        threading.Thread(target=self.poll_device, daemon=True).start()

    # --- environment checks ---

    def poll_device(self):
        while not self.closing:
            if not self.stream.running:
                model = connected_device()
                self.after(0, self.show_device, model)
            time.sleep(DEVICE_POLL_SECONDS)

    def show_device(self, model):
        if model == "unauthorized":
            self.phone_row.set("Bấm 'Cho phép' trên điện thoại", WARN_COLOR)
        elif model:
            self.phone_row.set(model, OK_COLOR)
        else:
            self.phone_row.set("Chưa cắm / chưa bật USB gỡ lỗi", BAD_COLOR)

    def refresh_driver(self):
        if virtual_camera_driver.is_installed():
            self.driver_row.set("OBS Virtual Camera", OK_COLOR)
        else:
            self.driver_row.set("Chưa cài", BAD_COLOR, "Cài driver", self.install_driver)

    def install_driver(self):
        if not messagebox.askyesno("Cài driver webcam",
                                   "Máy chưa có driver webcam ảo (OBS Virtual Camera).\n\n"
                                   "Cài OBS Studio để có driver này? Windows sẽ hỏi quyền admin."):
            return
        self.driver_row.set("Đang cài OBS...", WARN_COLOR)

        def work():
            ok, message = virtual_camera_driver.install()
            self.after(0, lambda: (self.refresh_driver(), self.set_status(message)))
        threading.Thread(target=work, daemon=True).start()

    # --- streaming ---

    def on_facing_change(self, label):
        if self.stream.running:
            self.set_status("Đang chuyển camera...")
        self.stream.switch_camera(FACING[label])

    def rotate_label(self):
        return f"⟳ {self.stream.rotation}°"

    def rotate_next(self):
        self.stream.rotation = (self.stream.rotation + 90) % 360
        self.rotate.configure(text=self.rotate_label())

    def toggle(self):
        if self.stream.running:
            self.button.configure(state="disabled", text="Đang tắt...")
            self.stream.stop()
            return
        if not virtual_camera_driver.is_installed():
            self.refresh_driver()
            self.install_driver()
            return
        self.button.configure(text="■  Tắt webcam", fg_color=STOP_COLOR)
        self.size.configure(state="disabled")
        self.stream.start(FACING[self.facing.get()], self.size.get())

    def on_stream_status(self, text, running=None):
        self.after(0, self.apply_stream_status, text, running)

    def apply_stream_status(self, text, running):
        self.set_status(text)
        if running is False:
            self.button.configure(state="normal", text="▶  Bật webcam", fg_color=START_COLOR)
            self.size.configure(state="normal")
            self.preview.configure(image=self.blank_preview, text="Chưa phát")
            self.preview_pending = None

    def on_preview(self, rgb):
        image = Image.fromarray(rgb)
        image.thumbnail(PREVIEW_SIZE)
        first = self.preview_pending is None
        self.preview_pending = image
        if first:
            self.after(0, self.show_preview)

    def show_preview(self):
        image = self.preview_pending
        if image is None or not self.stream.running:
            return
        self.preview_pending = None
        self.preview.configure(image=ctk.CTkImage(light_image=image, dark_image=image, size=image.size), text="")

    def set_status(self, text):
        self.status.configure(text=text)

    def close(self):
        self.closing = True
        self.stream.stop()
        self.destroy()


if __name__ == "__main__":
    App().mainloop()
