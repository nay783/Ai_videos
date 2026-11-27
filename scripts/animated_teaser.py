"""Cut the animated clips into a narrated teaser (16:9 and 9:16 blur-fill), with captions + ASCEND title."""
import subprocess, os
OUT = "/home/user/Ai_videos/output"
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
FONT_R = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
clips = ["03_stars", "02_water_healing", "01_welcome", "04_fire_training"]
XF, CL, VO_DELAY, FPS = 0.5, 5.0, 0.4, 30
total = CL * len(clips) - XF * (len(clips) - 1) + 1.6   # hold last frame for title
captions = [
    (0.0, 2.3, "Earth was meant to awaken us..."), (2.4, 4.1, "not imprison us."),
    (4.2, 7.2, "Beyond the stars, there is a realm"),
    (7.2, 10.3, "where every child is raised like the god\nor goddess they truly are..."),
    (10.5, 13.0, "where every woman is free to rise,"),
    (13.0, 15.6, "to heal, and to remember her power."),
    (15.9, 18.6, "Your chains were never meant to hold you."),
]
title_start = VO_DELAY + 18.7
os.makedirs(f"{OUT}/tmp", exist_ok=True)

def build(fmt):
    W, H = (1920, 1080) if fmt == "16x9" else (1080, 1920)
    cmd = ["ffmpeg", "-y", "-hide_banner", "-loglevel", "error"]
    for c in clips: cmd += ["-i", f"{OUT}/clips/{c}.mp4"]
    cmd += ["-i", f"{OUT}/audio/veyra_vo.mp3"]
    fc = []
    for i in range(len(clips)):
        pre = f"[{i}:v]trim=0:{CL},setpts=PTS-STARTPTS,fps={FPS},"
        if i == len(clips) - 1: pre += f"tpad=stop_mode=clone:stop_duration=1.6,"
        if fmt == "16x9":
            fc.append(pre + f"scale={W}:{H}:flags=lanczos,setsar=1,format=yuv420p[v{i}]")
        else:
            fc.append(pre + f"split[a{i}][b{i}];[a{i}]scale=-2:{H},crop={W}:{H},boxblur=30:2,eq=brightness=-0.12[bg{i}];"
                      f"[b{i}]scale={W}:-2:flags=lanczos[fg{i}];[bg{i}][fg{i}]overlay=0:(H-h)/2-120,setsar=1,format=yuv420p[v{i}]")
        fc.append(f"[{i}:a]atrim=0:{CL},asetpts=PTS-STARTPTS,volume=0.28[ca{i}]")
    prev, aprev, off = "v0", "ca0", 0.0
    for i in range(1, len(clips)):
        off += CL - XF
        fc.append(f"[{prev}][v{i}]xfade=transition=fade:duration={XF}:offset={off:.2f}[x{i}]")
        fc.append(f"[{aprev}][ca{i}]acrossfade=d={XF}[ax{i}]")
        prev, aprev = f"x{i}", f"ax{i}"
    fs, cy = (50, "h-170") if fmt == "16x9" else (50, "h-520")
    draw = f"[{prev}]"
    for k, (s, e, t) in enumerate(captions):
        if fmt == "9x16": t = t.replace("Beyond the stars, ", "Beyond the stars,\n").replace("free to rise,", "free\nto rise,").replace("never meant", "never\nmeant").replace("to remember", "to\nremember").replace("raised like the god\nor goddess", "raised\nlike the god or goddess\n").replace("goddess\n they", "goddess\nthey")
        tf = f"{OUT}/tmp/t{fmt}{k}.txt"; open(tf, "w").write(t)
        s2, e2 = s + VO_DELAY, e + VO_DELAY
        al = f"if(lt(t,{s2}+0.25),(t-{s2})/0.25,if(gt(t,{e2}-0.25),({e2}-t)/0.25,1))"
        draw += (f"drawtext=fontfile={FONT}:textfile={tf}:fontsize={fs}:fontcolor=white:line_spacing=14:borderw=3:"
                 f"bordercolor=0x2a0a4a:shadowy=4:shadowcolor=black@0.6:x=(w-text_w)/2:y={cy}-text_h/2:"
                 f"enable='between(t,{s2},{e2})':alpha='{al}',")
    open(f"{OUT}/tmp/title.txt", "w").write("ASCEND")
    tag = "The universe was never meant to be a prison." if fmt == "16x9" else "The universe was never\nmeant to be a prison."
    open(f"{OUT}/tmp/tag{fmt}.txt", "w").write(tag)
    draw += (f"drawbox=x=0:y=0:w=iw:h=ih:color=black@0.45:t=fill:enable='gte(t,{title_start})',"
             f"drawtext=fontfile={FONT}:textfile={OUT}/tmp/title.txt:fontsize=170:fontcolor=0xF6D77A:borderw=4:bordercolor=0x3b0f63:"
             f"x=(w-text_w)/2:y=(h-text_h)/2-60:enable='gte(t,{title_start})':alpha='min(1,(t-{title_start})/0.6)',"
             f"drawtext=fontfile={FONT_R}:textfile={OUT}/tmp/tag{fmt}.txt:fontsize=46:line_spacing=12:fontcolor=white:borderw=2:bordercolor=0x3b0f63:"
             f"x=(w-text_w)/2:y=h/2+90:enable='gte(t,{title_start}+0.4)':alpha='min(1,(t-{title_start}-0.4)/0.6)',"
             f"fade=t=in:st=0:d=0.4,fade=t=out:st={total-0.7:.2f}:d=0.7[vout]")
    fc.append(draw)
    n = len(clips)
    fc.append(f"[{n}:a]adelay={int(VO_DELAY*1000)}|{int(VO_DELAY*1000)},volume=1.35[vo]")
    fc.append(f"[{aprev}]apad[bed];[bed][vo]amix=inputs=2:duration=longest:normalize=0,atrim=0:{total:.2f},afade=t=out:st={total-0.9:.2f}:d=0.9[aout]")
    out = f"{OUT}/ASCEND_animated_teaser_{fmt}.mp4"
    cmd += ["-filter_complex", ";".join(fc), "-map", "[vout]", "-map", "[aout]", "-c:v", "libx264", "-preset", "medium",
            "-crf", "19", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-t", f"{total:.2f}", out]
    subprocess.run(cmd, check=True); print(out)

for f in ("16x9", "9x16"): build(f)
