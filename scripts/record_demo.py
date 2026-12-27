#!/usr/bin/env python3
"""Run a project's `make demo` on a hidden screen, and make its .showcase/motion.webp from it.

    python3 scripts/record_demo.py REPO_FOLDER [--size 1280x800] [--start 3] [--seconds 3.5] [--crop W:H:X:Y] [--keep clip.avi] [--gpu] [NAME=VALUE ...]

The options that are left out come from [demo] in the repo's .showcase/project.toml. See SHOWCASE.md.
NAME=VALUE goes to make, for example GODOT=/path/to/godot. It needs Xvfb, ffmpeg and Pillow. It commits nothing.
Drawing is done by the processor, because many graphics cards can't draw to a hidden screen: --gpu tries the card.
"""
import argparse, ctypes, ctypes.util, os, signal, subprocess, sys, tempfile, time, tomllib
from pathlib import Path
from make_showcase import motion

def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("repo", type=Path); p.add_argument("make", nargs="*", metavar="NAME=VALUE")
    p.add_argument("--size"); p.add_argument("--start", type=float); p.add_argument("--seconds", type=float); p.add_argument("--crop"); p.add_argument("--keep", type=Path)
    p.add_argument("--gpu", action="store_true"); a = p.parse_args()
    repo = a.repo.resolve(); show = repo / ".showcase"
    said = tomllib.loads((show / "project.toml").read_text(encoding="utf-8")).get("demo", {})
    size = a.size or said.get("size", "1280x800"); start = said.get("start", 3) if a.start is None else a.start; crop = a.crop or said.get("crop"); seconds = a.seconds or said.get("seconds", 3.5)
    records_itself = "$(VIDEO)" in (repo / "Makefile").read_text(encoding="utf-8")
    with tempfile.TemporaryDirectory() as tmp:
        clip = (a.keep.resolve() if a.keep else Path(tmp) / "clip.avi"); clip.unlink(missing_ok=True)
        read, write = os.pipe()  # Xvfb picks a free screen number, and writes it here
        screen = subprocess.Popen([os.environ.get("XVFB", "Xvfb"), "-displayfd", str(write), "-screen", "0", size + "x24", "-nolisten", "tcp"],
                                  pass_fds=[write], stderr=subprocess.DEVNULL)
        os.close(write); number = os.read(read, 20).decode().strip()
        if not number: sys.exit("Xvfb did not start")
        env = {**os.environ, "DISPLAY": ":" + number, "XDG_SESSION_TYPE": "x11", "SDL_AUDIODRIVER": "dummy", "ALSA_CONFIG_PATH": "/dev/null", "PULSE_SERVER": "none"}
        env.pop("WAYLAND_DISPLAY", None)
        if not a.gpu: env |= {"LIBGL_ALWAYS_SOFTWARE": "1", "VK_LOADER_DRIVERS_SELECT": "*lvp*"}
        park_pointer(env["DISPLAY"], size)
        make = ["make", "-C", str(repo), "demo", *said.get("make", []), *a.make]
        try:
            if records_itself:
                subprocess.run([*make, f"VIDEO={clip}"], env=env, check=True)
            else:
                # wait for the build, so that `start` counts from about when the window opens
                window = subprocess.Popen(make, env=env, start_new_session=True)
                try:
                    wait_for_window(env, window); time.sleep(start); start = 0
                    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-f", "x11grab", "-framerate", "30", "-draw_mouse", "0", "-video_size", size,
                                    "-i", env["DISPLAY"], "-t", str(seconds + 1.5), "-crf", "12", "-pix_fmt", "yuv420p", str(clip)], check=True, stdin=subprocess.DEVNULL)
                    if window.poll() is not None: sys.exit("the demo ended before it was filmed")
                finally: os.killpg(window.pid, signal.SIGTERM) if window.poll() is None else None
        finally: screen.terminate()
        motion(str(clip), start, crop, show / "motion.webp", seconds)
    print(show / "motion.webp", (show / "motion.webp").stat().st_size // 1000, "KB: look at it before you commit it")

def park_pointer(screen, size):
    """Put the mouse pointer in the corner. It starts in the middle, where it would call up tooltips."""
    x = ctypes.CDLL(ctypes.util.find_library("X11")); x.XOpenDisplay.restype = ctypes.c_void_p; x.XDefaultRootWindow.restype = ctypes.c_ulong
    d = ctypes.c_void_p(x.XOpenDisplay(screen.encode())); w, h = map(int, size.split("x"))
    x.XWarpPointer(d, ctypes.c_ulong(0), ctypes.c_ulong(x.XDefaultRootWindow(d)), 0, 0, 0, 0, w - 1, h - 1); x.XSync(d, 0)
    # the pointer goes back to the middle if the last program on the screen leaves, so stay connected

def wait_for_window(env, process, most=900):
    """Wait until something is drawn on the empty, black screen."""
    until = time.time() + most
    while time.time() < until:
        if process.poll() is not None: sys.exit("make demo ended without showing anything")
        shot = subprocess.run(["ffmpeg", "-loglevel", "error", "-f", "x11grab", "-draw_mouse", "0", "-i", env["DISPLAY"], "-frames:v", "1", "-f", "rawvideo", "-pix_fmt", "gray", "-"],
                              capture_output=True, stdin=subprocess.DEVNULL).stdout
        if any(shot): return
        time.sleep(0.5)
    sys.exit("no window opened")

if __name__ == "__main__": main()
