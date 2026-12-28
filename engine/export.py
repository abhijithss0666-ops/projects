"""Video exporter with ffmpeg support and automatic animated-GIF fallback."""
import pathlib
import shutil
import subprocess
from PIL import Image


class Mp4:
    """Writes RGB frame bytes to MP4 (via ffmpeg) or falls back to animated GIF."""

    def __init__(self, path, width, height, fps=30):
        self.path = pathlib.Path(path)
        self.width = width
        self.height = height
        self.fps = fps
        self._ffmpeg = shutil.which("ffmpeg")
        self._proc = None
        self._frames = []

        if self._ffmpeg:
            cmd = [
                self._ffmpeg,
                "-y",
                "-f", "rawvideo",
                "-vcodec", "rawvideo",
                "-s", f"{width}x{height}",
                "-pix_fmt", "rgb24",
                "-r", str(fps),
                "-i", "-",
                "-c:v", "libx264",
                "-pix_fmt", "yuv420p",
                "-movflags", "+faststart",
                str(self.path),
            ]
            self._proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)

    def write(self, rgb_bytes):
        if self._proc is not None:
            self._proc.stdin.write(rgb_bytes)
        else:
            img = Image.frombytes("RGB", (self.width, self.height), rgb_bytes)
            self._frames.append(img.convert("P", palette=Image.Palette.ADAPTIVE, colors=128))

    def close(self):
        if self._proc is not None:
            self._proc.stdin.close()
            self._proc.wait()
            return
        if self._frames:
            gif_path = self.path.with_suffix(".gif")
            duration = max(20, round(1000 / self.fps))
            self._frames[0].save(
                gif_path,
                save_all=True,
                append_images=self._frames[1:],
                duration=duration,
                loop=0,
                optimize=True,
            )
            print(f"(ffmpeg not found — saved animated GIF to {gif_path})")
            self._frames.clear()
