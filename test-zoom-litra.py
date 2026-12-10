#!/usr/bin/env python3
"""Run with python3 test-zoom-litra.py; no hardware is changed."""
import importlib.machinery
import importlib.util
import tempfile
from contextlib import suppress
from pathlib import Path
from unittest.mock import patch

loader = importlib.machinery.SourceFileLoader(
    'zoom_litra', str(Path(__file__).parent / 'home-arch/.local/bin/zoom-litra'))
spec = importlib.util.spec_from_loader(loader.name, loader)
assert spec is not None
app = importlib.util.module_from_spec(spec)
loader.exec_module(app)

with tempfile.TemporaryDirectory() as temporary:
    root = Path(temporary)
    light = root / 'hidraw13'
    for on in (False, True):
        app.set_light(light, on)
        assert light.read_bytes() == bytes([0x11, 0xff, 4, 0x1c, int(on)]) + bytes(15)

    for zoom, camera in [(False, False), (False, True), (True, False), (True, True)]:
        with (patch.object(app, 'light_device', return_value=light),
              patch.object(app, 'processes', return_value=[]),
              patch.object(app, 'zoom_running', return_value=zoom),
              patch.object(app, 'camera_active', return_value=camera),
              patch.object(app, 'set_light') as control,
              patch.object(app.time, 'sleep', side_effect=KeyboardInterrupt)):
            with suppress(KeyboardInterrupt):
                app.main()
            assert [call.args[1] for call in control.call_args_list] == [zoom and camera, False]

    with patch.object(app, 'snapshot', return_value=[{'class': 'chrome-app.zoom.us__wc_home-Default'}]):
        assert app.zoom_running([])
    with patch.object(app, 'snapshot', return_value=[{'class': 'chromium'}]):
        assert not app.zoom_running([])
        assert app.zoom_running([(root, 'zoom')])

    sys = root / 'sys'
    hid = sys / 'hidraw/hidraw13/device'
    hid.mkdir(parents=True)
    (hid / 'uevent').write_text('HID_ID=0003:0000046D:0000C900\n')
    camera = sys / 'video4linux/video1'
    camera.mkdir(parents=True)
    process = root / '123/fd'
    process.mkdir(parents=True)
    (process / '7').symlink_to('/dev/video1')
    with patch.object(app, 'SYS', sys), patch.object(app, 'snapshot', return_value=[]):
        assert app.light_device() == Path('/dev/hidraw13')
        assert app.camera_active([(process.parent, 'chrome')])
        assert not app.camera_active([(process.parent, 'pipewire')])
        (process / '7').unlink()
        assert not app.camera_active([(process.parent, 'chrome')])

    for state in ('running', 'suspended'):
        nodes = [{'info': {'state': state, 'props': {
            'media.class': 'Video/Source', 'device.api': 'v4l2'}}}]
        with patch.object(app, 'snapshot', return_value=nodes):
            assert app.camera_active([]) == (state == 'running')

    with (patch.object(app, 'light_device', return_value=light),
          patch.object(app, 'processes', return_value=[]),
          patch.object(app, 'zoom_running', side_effect=OSError('Detection failed')),
          patch.object(app, 'set_light') as control,
          patch.object(app.time, 'sleep', side_effect=KeyboardInterrupt)):
        with suppress(KeyboardInterrupt):
            app.main()
        assert all(call.args[1] is False for call in control.call_args_list)
        assert control.call_count == 2

print('Zoom/Litra checks passed')
