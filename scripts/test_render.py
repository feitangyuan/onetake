#!/usr/bin/env python3
"""Run with python3 scripts/test_render.py. Requires Chromium, ffmpeg and ffprobe."""

import json
import os
import subprocess
import sys
import tempfile
import unittest
import wave
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from threading import Event, Thread


RENDER = Path(__file__).with_name("render.py")


def render_command(comp, output, *args):
    return [sys.executable, str(RENDER), str(comp), "--out", str(output),
            "--fps", "4", "--width", "32", "--height", "32", "--shutter", "0", "--workers", "1", *args]


class RenderTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.folder = Path(folder.name)

    def composition(self, color, duration, seek=""):
        comp = self.folder / f"{color}.html"
        comp.write_text(f"""<!doctype html><style>html {{ background: {color}; }}</style>
<script>window.__meta = {{dur: {duration}}}; window.__seek = async t => {{ {seek} }};</script>""",
                        encoding="utf-8")
        return comp

    def render(self, comp, output, *args):
        run = subprocess.run(render_command(comp, output, *args), stdout=subprocess.PIPE,
                             stderr=subprocess.STDOUT, text=True, timeout=30)
        self.assertEqual(run.returncode, 0, run.stdout)

    def frame_colors(self, output):
        pixels = subprocess.check_output(["ffmpeg", "-v", "error", "-i", str(output), "-vf", "scale=1:1",
                                          "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], timeout=30)
        colors = {(True, False, False): "red", (False, False, True): "blue"}
        return [colors.get((red > 128, green > 128, blue > 128), "other")
                for red, green, blue in zip(pixels[::3], pixels[1::3], pixels[2::3])]

    def test_parallel_outputs_keep_their_own_frames(self):
        waiting, release = Event(), Event()

        class Gate(BaseHTTPRequestHandler):
            def do_GET(self):
                waiting.set()
                release.wait(30)
                self.send_response(204)
                self.send_header("Access-Control-Allow-Origin", "*")
                self.end_headers()

            def log_message(self, *args):
                pass

        with HTTPServer(("127.0.0.1", 0), Gate) as server:
            thread = Thread(target=server.serve_forever)
            thread.start()
            try:
                # Pause the red renderer after it has saved its first three frames.
                red = self.composition("red", 1, f"if (t === 0.75) await fetch('http://127.0.0.1:{server.server_port}');")
                blue = self.composition("blue", 0.75)
                red_mp4, blue_mp4 = self.folder / "red.mp4", self.folder / "blue.mp4"
                with subprocess.Popen(render_command(red, red_mp4), stdout=subprocess.PIPE,
                                      stderr=subprocess.STDOUT, text=True) as first:
                    try:
                        self.assertTrue(waiting.wait(30), "red renderer did not reach the last frame")
                        self.render(blue, blue_mp4, "--keep-frames")
                    finally:
                        release.set()
                        try:
                            log, _ = first.communicate(timeout=30)
                        except subprocess.TimeoutExpired:
                            first.kill()
                            raise
                    self.assertEqual(first.returncode, 0, log)
            finally:
                server.shutdown()
                thread.join()

        self.assertEqual(self.frame_colors(red_mp4), ["red"] * 4, log)
        self.assertEqual(self.frame_colors(blue_mp4), ["blue"] * 3)
        blue_cache = blue_mp4.with_name("blue.mp4.frames")
        (blue_cache / "_frames" / "00001.png").unlink()
        self.render(blue, blue_mp4, "--resume")
        metadata = json.loads(blue_mp4.with_suffix(".render.json").read_text(encoding="utf-8"))
        self.assertEqual(metadata["captures"], 1)
        self.assertEqual(self.frame_colors(blue_mp4), ["blue"] * 3)
        self.assertFalse(blue_cache.exists())

    def test_render_preserves_other_files_in_cache_parent(self):
        comp = self.composition("red", 1)
        for mode, args in (("normal", ()), ("keep", ("--keep-frames",)), ("resume", ("--resume",))):
            with self.subTest(mode=mode):
                output = self.folder / f"{mode}.mp4"
                cache = self.folder / f"{output.name}.frames"
                frames = cache / "_frames"
                files = {
                    cache / "notes.txt": b"Keep this note.\n",
                    frames / "readme.txt": b"Keep this readme.\n",
                    frames / "preexisting" / "asset.bin": b"\x00\xff",
                    frames / "1234.png": b"Keep this other PNG.\n",
                    frames / "12345.png": b"Keep this higher numbered file.\n",
                    frames / "１２３４５.png": b"Keep this full-width filename.\n",
                    frames / "12346.png" / "asset.bin": b"Keep this directory.\n",
                }
                for path, contents in files.items():
                    path.parent.mkdir(parents=True, exist_ok=True)
                    path.write_bytes(contents)
                self.render(comp, output, *args)
                for path, contents in files.items():
                    with self.subTest(path=path.relative_to(cache)):
                        self.assertTrue(path.is_file(), f"{mode} render deleted {path.relative_to(cache)}")
                        self.assertEqual(path.read_bytes(), contents)

    def test_shorter_fresh_render_ignores_stale_higher_frames(self):
        output = self.folder / "take.mp4"
        frames = self.folder / "take.mp4.frames" / "_frames"
        self.render(self.composition("blue", 2), output, "--keep-frames")
        self.assertEqual(self.frame_colors(output), ["blue"] * 8)
        stale_frames = [frames / f"{i:05d}.png" for i in range(4, 8)]
        stale_contents = [path.read_bytes() for path in stale_frames]

        self.render(self.composition("red", 1), output, "--keep-frames")
        self.assertEqual(self.frame_colors(output), ["red"] * 4)
        self.assertTrue(all(path.is_file() for path in stale_frames))
        self.assertEqual([path.read_bytes() for path in stale_frames], stale_contents)

    def test_file_at_cache_path_is_reported_before_browser_launch(self):
        comp = self.composition("red", 1)
        output = self.folder / "take.mp4"
        cache = self.folder / "take.mp4.frames"
        cache.write_bytes(b"Keep this file.\n")
        env = dict(os.environ, PLAYWRIGHT_BROWSERS_PATH=str(self.folder / "unavailable-browsers"))
        result = subprocess.run(render_command(comp, output), env=env, capture_output=True, text=True, timeout=30)

        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(cache.read_bytes(), b"Keep this file.\n")
        self.assertFalse(output.exists())
        self.assertIn(f"Move '{cache}'", result.stderr)
        self.assertNotIn("Traceback", result.stderr)

    def test_output_filenames_are_literal(self):
        comp = self.composition("red", 1)
        names = ("scene%02d.mp4", "scene 100%.mp4", "scene %% [%d] {a,b} #&.mp4")
        for name in names:
            with self.subTest(name=name):
                output = self.folder / name
                self.render(comp, output)
                self.assertEqual(self.frame_colors(output), ["red"] * 4)

    def test_long_soundtrack_does_not_extend_mp4(self):
        duration, fps, sample_rate = 2, 30, 48000
        comp = self.composition("red", duration)
        audio = self.folder / "long.wav"
        with wave.open(str(audio), "wb") as track:
            track.setparams((1, 2, sample_rate, 0, "NONE", "not compressed"))
            track.writeframes(b"\0\0" * (3 * sample_rate))
        output = self.folder / "red.mp4"
        self.render(comp, output, "--fps", str(fps), "--workers", "2", "--shutter", "180", "--sfx", str(audio))
        probe = json.loads(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries",
                                                    "format=duration:stream=codec_type", "-of", "json", str(output)],
                                                   text=True, timeout=30))
        self.assertEqual({stream["codec_type"] for stream in probe["streams"]}, {"video", "audio"})
        self.assertEqual(self.frame_colors(output), ["red"] * (duration * fps))
        self.assertLessEqual(float(probe["format"]["duration"]), duration + 1 / fps)


if __name__ == "__main__":
    unittest.main(verbosity=2)
