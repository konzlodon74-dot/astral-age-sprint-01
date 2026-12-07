"""Astral Age Sprint entrypoint: hand in the sheet of stills of our video.

The video (video.mp4) was made before entry by generate_video.py, our own
program, on our own machine. The sheet (keyframes.jpg) was made from that
video with the exact ffmpeg commands in the bounty rules. This program only
copies the sheet to the output path make.fun expects and prints that path.
"""

import os
import shutil


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    sheet = os.path.join(here, "keyframes.jpg")
    if not os.path.isfile(sheet):
        raise SystemExit("keyframes.jpg missing next to main.py")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    out = os.path.join(out_dir, "entry.png")
    os.makedirs(out_dir, exist_ok=True)
    shutil.copyfile(sheet, out)
    print(out)


if __name__ == "__main__":
    main()
