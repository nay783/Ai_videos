"""Build a vertical 'picture mode' reel: slow pans across stills + voiceover + captions + title."""
import subprocess, os, sys
OUT = "/home/user/Ai_videos/output"
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
FONT_R = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
W, H, FPS, XF = 1080, 1920, 30, 0.6
# (still, seconds, pan direction)
shots = [("03_stars.jpg", 6.0, 1), ("02_water_healing.jpg", 6.0, -1),
         ("01_welcome.jpg", 6.0, 1), ("04_fire_training.jpg", 6.0, -1)]
VO_DELAY = 0.6
captions = [  # (start, end, text) in voiceover time
    (0.0, 2.3, "Earth was meant to awaken us..."),
    (2.4, 4.1, "not imprison us."),
    (4.2, 7.2, "Beyond the stars,\nthere is a realm"),
    (7.2, 10.3, "where every child is raised\nlike the god or goddess\nthey truly are..."),
    (10.5, 13.0, "where every woman\nis free to rise,"),
    (13.0, 15.6, "to heal, and to\nremember her power."),
    (15.9, 18.6, "Your chains were never\nmeant to hold you."),
]
total = sum(d for _, d, _ in shots) - XF * (len(shots) - 1)
title_start = VO_DELAY + 18.7

cmd = ["ffmpeg", "-y", "-hide_banner", "-loglevel", "error"]
for f, d, _ in shots:
    cmd += ["-loop", "1", "-framerate", str(FPS), "-t", str(d), "-i", f"{OUT}/stills/{f}"]
cmd += ["-i", f"{OUT}/audio/veyra_vo.mp3"]

fc = []
for i, (f, d, dirn) in enumerate(shots):
    # scale to fill height, slight zoom, pan across width
    x = f"(iw-{W})*(t/{d})" if dirn > 0 else f"(iw-{W})*(1-t/{d})"
    fc.append(f"[{i}:v]scale=-2:{int(H*1.06)},crop={W}:{H}:'{x}':'(ih-{H})/2',setsar=1,fps={FPS},format=yuv420p[v{i}]")
prev, off = "v0", 0.0
for i in range(1, len(shots)):
    off += shots[i-1][1] - XF
    fc.append(f"[{prev}][v{i}]xfade=transition=fade:duration={XF}:offset={off:.2f}[x{i}]")
    prev = f"x{i}"
# soft vignette + bottom gradient for caption legibility
grad = ",".join(f"drawbox=x=0:y={H-760+i*40}:w={W}:h={760-i*40}:color=black@0.035:t=fill" for i in range(19))
fc.append(f"[{prev}]vignette=PI/5,{grad}[base]")
os.makedirs(f"{OUT}/tmp", exist_ok=True)
draw = "[base]"
for k, (s, e, t) in enumerate(captions):
    tf = f"{OUT}/tmp/cap{k}.txt"; open(tf, "w").write(t)
    s2, e2 = s + VO_DELAY, e + VO_DELAY
    alpha = f"if(lt(t,{s2}+0.25),(t-{s2})/0.25,if(gt(t,{e2}-0.25),({e2}-t)/0.25,1))"
    draw += (f"drawtext=fontfile={FONT}:textfile={tf}:fontsize=52:fontcolor=white:line_spacing=16:"
             f"borderw=3:bordercolor=0x2a0a4a:shadowx=0:shadowy=4:shadowcolor=black@0.6:"
             f"x=(w-text_w)/2:y=h-560:enable='between(t,{s2},{e2})':alpha='{alpha}',")
open(f"{OUT}/tmp/title.txt", "w").write("ASCEND")
open(f"{OUT}/tmp/tag.txt", "w").write("The universe was never\nmeant to be a prison.")
ta = f"min(1,(t-{title_start})/0.6)"
draw += (f"drawtext=fontfile={FONT}:textfile={OUT}/tmp/title.txt:fontsize=170:fontcolor=0xF6D77A:"
         f"borderw=4:bordercolor=0x3b0f63:x=(w-text_w)/2:y=(h-text_h)/2-60:enable='gte(t,{title_start})':alpha='{ta}',"
         f"drawtext=fontfile={FONT_R}:textfile={OUT}/tmp/tag.txt:fontsize=46:line_spacing=12:fontcolor=white:"
         f"borderw=2:bordercolor=0x3b0f63:x=(w-text_w)/2:y=(h)/2+90:enable='gte(t,{title_start}+0.4)':alpha='min(1,(t-{title_start}-0.4)/0.6)',"
         f"fade=t=in:st=0:d=0.5,fade=t=out:st={total-0.6:.2f}:d=0.6[vout]")
fc.append(draw)
n = len(shots)
fc.append(f"[{n}:a]adelay={int(VO_DELAY*1000)}|{int(VO_DELAY*1000)},apad,atrim=0:{total:.2f},afade=t=out:st={total-0.8:.2f}:d=0.8[aout]")
out = f"{OUT}/ASCEND_picture_reel_9x16.mp4"
cmd += ["-filter_complex", ";".join(fc), "-map", "[vout]", "-map", "[aout]",
        "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-t", f"{total:.2f}", out]
subprocess.run(cmd, check=True)
print(out, total)
