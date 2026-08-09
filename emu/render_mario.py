"""Capture le VRAI Mario en vidéo : joue un agent, encode les frames en MP4
(upscale ×3 pixels nets). Sert à valider que le jeu tourne / à filmer une IA.

Usage : python -m emu.render_mario [out.mp4]  (agent scripté par défaut)
"""
from __future__ import annotations
import sys, os, subprocess
import numpy as np
from emu.marioenv import rollout

RUNS = os.path.join(os.path.dirname(__file__), "..", "runs")


def scripted(obs, info, ram):
    # fonce à droite en sautant (action 4 = →+A+B = courir+sauter)
    return 4


def render(act_fn, out, world=1, stage=1, max_decisions=600, skip=4, scale=3):
    res = rollout(act_fn, world=world, stage=stage, max_decisions=max_decisions,
                  skip=skip, capture=True)
    frames = res["frames"]
    h, w = frames[0].shape[:2]
    print(f"joué : x_max={res['x_max']} flag={res['flag']} decisions={res['decisions']} "
          f"| {len(frames)} frames {w}x{h}", flush=True)
    proc = subprocess.Popen(
        ["ffmpeg", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{w}x{h}",
         "-r", "30", "-i", "-", "-vf", f"scale={w*scale}:{h*scale}:flags=neighbor",
         "-pix_fmt", "yuv420p", "-vcodec", "libx264", "-crf", "20", out],
        stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    for f in frames:
        proc.stdin.write(f.tobytes())
    proc.stdin.close(); proc.wait()
    print(f"écrit -> {out}", flush=True)


if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(RUNS, "mario_test.mp4")
    render(scripted, out)
