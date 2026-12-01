# phone-2-webcam

[English](README.md) · **Tiếng Việt**

Biến điện thoại Android thành webcam USB cho Microsoft Teams, Zoom, Google Meet hay bất kỳ ứng dụng nào trên Windows — chỉ một cú bấm, không cần cài app lên điện thoại.

![Ứng dụng Phone Webcam](docs/images/app.png)

## Tính năng

- **Một cú bấm:** cắm điện thoại, bấm **Bật webcam**, trong app họp chọn **OBS Virtual Camera**.
- **Không cài gì lên điện thoại:** hình được truyền qua cáp USB bằng server của [scrcpy](https://github.com/Genymobile/scrcpy), app tự đẩy lên máy.
- **Xem trước** đúng hình mà cuộc họp đang thấy.
- **Đổi camera trước / sau ngay khi đang phát** — webcam ảo không bị đóng, cuộc gọi không mất hình.
- **Xoay 0° / 90° / 180° / 270°** khi dựng điện thoại đứng; hình dọc được thêm viền đen hai bên nên kích thước webcam không đổi.
- **Tự kiểm tra:** báo điện thoại đã kết nối / đã cho phép chưa, driver webcam ảo đã cài chưa, và đề nghị cài nếu thiếu.
- adb và scrcpy-server đã đóng gói sẵn trong file exe.

## Yêu cầu

| | |
|---|---|
| Máy tính | Windows 10/11 (64-bit) |
| Điện thoại | Android **12 trở lên** (scrcpy chỉ quay camera được từ Android 12) |
| Cáp | Cáp USB có truyền dữ liệu |
| Driver | **OBS Virtual Camera** — đi kèm [OBS Studio](https://obsproject.com). App tự phát hiện và đề nghị cài qua `winget`. |

## Bắt đầu nhanh

1. **Bật USB gỡ lỗi trên điện thoại:** *Cài đặt → Thông tin điện thoại → bấm 7 lần vào "Số hiệu bản tạo"* (hoặc "Phiên bản MIUI/HyperOS"), rồi vào *Tùy chọn nhà phát triển → Gỡ lỗi USB*. Máy Xiaomi/POCO bật thêm *Gỡ lỗi USB (Cài đặt bảo mật)* nếu có.
2. Tải `PhoneWebcam.exe` ở mục [Releases](https://github.com/leotrinh/phone-2-webcam/releases) và chạy.
3. Cắm điện thoại, bấm **Cho phép** ở hộp thoại "Cho phép gỡ lỗi USB?" (tích *Luôn cho phép máy tính này*).
4. Nếu dòng **Driver webcam** báo đỏ, bấm **Cài driver** và đồng ý quyền admin.
5. Bấm **▶ Bật webcam**. Ô xem trước hiện hình camera.
6. Trong Teams: *⋯ → Settings → Devices → Camera →* **OBS Virtual Camera**.

> Nếu Teams đang mở lúc cài driver, hãy tắt hẳn Teams (chuột phải icon dưới khay đồng hồ → *Quit*) rồi mở lại — ứng dụng chỉ đọc danh sách camera lúc khởi động.

## Các nút điều khiển

| Nút | Chức năng |
|---|---|
| Camera sau / Camera trước | Chọn camera. Đổi được khi đang phát (mất khoảng 1,5 giây). |
| ⟳ 0° | Mỗi lần bấm xoay hình 90°, áp dụng ngay. Dùng 90°/270° khi dựng máy đứng. |
| 1280x720 ▾ | Độ phân giải đầu ra. Chọn trước khi bật. |
| ▶ Bật webcam / ■ Tắt webcam | Bật / tắt webcam. |

## Xử lý sự cố

| Hiện tượng | Cách xử lý |
|---|---|
| "Chưa cắm / chưa bật USB gỡ lỗi" | Kiểm tra cáp có truyền dữ liệu và đã bật gỡ lỗi USB. |
| "Bấm 'Cho phép' trên điện thoại" | Mở khóa điện thoại và bấm cho phép gỡ lỗi USB. |
| App họp không thấy *OBS Virtual Camera* | Tắt hẳn app họp rồi mở lại. |
| "scrcpy-server thoát sớm" | Điện thoại dưới Android 12, hoặc camera đang bị app khác dùng. |
| Windows SmartScreen cảnh báo file exe | File exe chưa ký số. Bấm *More info → Run anyway*, hoặc tự build (bên dưới). |

## Cách hoạt động

```
Camera điện thoại ──H.264 qua USB (adb + scrcpy-server)──► giải mã PyAV ──► xoay/co giãn ──► OBS Virtual Camera ──► Teams / Zoom / Meet
```

- `phone_stream.py` — đẩy `scrcpy-server` lên điện thoại, chạy ở chế độ camera với luồng H.264 thô, giải mã rồi đưa vào webcam ảo.
- `virtual_camera_driver.py` — kiểm tra / cài driver OBS Virtual Camera.
- `phone_webcam.py` — giao diện CustomTkinter.

## Tự build

Cần Python 3.11+ và đã cài scrcpy (`winget install Genymobile.scrcpy`) — script build chép `adb` và `scrcpy-server` từ đó vào thư mục `bundled/`.

```powershell
git clone https://github.com/leotrinh/phone-2-webcam.git
cd phone-2-webcam
.\build.ps1                 # -> release\PhoneWebcam.exe
.\build.ps1 -RefreshScrcpy  # chép lại adb/scrcpy-server sau khi nâng cấp scrcpy
```

Chạy không cần build: `pip install -r requirements.txt`, chạy `.\build.ps1` một lần (để có thư mục `bundled/`), rồi `python phone_webcam.py`.

## Đóng góp

Rất hoan nghênh issue và pull request — xem [CONTRIBUTING.md](CONTRIBUTING.md) và [Quy tắc ứng xử](CODE_OF_CONDUCT.md). Báo lỗi bảo mật: [SECURITY.md](SECURITY.md).

## Phần mềm bên thứ ba

Danh sách thư viện và giấy phép: xem mục *Third-party software* trong [README.md](README.md#third-party-software).

## Giấy phép

[MIT](LICENSE) © 2026 Leo ([tinhtd.info@gmail.com](mailto:tinhtd.info@gmail.com))
