"""ASCEND 30s pitch trailer: new shots + existing clips, voiceover, captions, title card. Outputs 16:9 and 9:16."""
import subprocess, os
R = "/home/user/Ai_videos/output"; P = f"{R}/pitch"
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"; FONT_R = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
FPS, XF, VO_DELAY, TITLE = 30, 0.4, 0.3, 3.5
# (file, start offset, length)
shots = [(f"{P}/shot1_earth.mp4", 0, 5.0), (f"{P}/shot2_ascension.mp4", 0, 7.0),
         (f"{R}/clips/03_stars.mp4", 1.5, 3.0), (f"{R}/clips/02_water_healing.mp4", 1.0, 3.0),
         (f"{R}/clips/04_fire_training.mp4", 1.5, 2.5), (f"{R}/clips/01_welcome.mp4", 1.0, 3.5),
         (f"{P}/shot3_return.mp4", 0, 6.0)]
caps = [(0.0, 1.9, "Earth was meant to awaken us..."), (2.4, 3.5, "not imprison us."),
        (4.1, 5.9, "If you have ever felt chained..."), (6.26, 8.2, "by fear, by silence,"),
        (8.59, 10.25, "by who the world told you to be..."), (10.67, 11.4, "know this."),
        (11.77, 16.35, "There is a realm where every child is raised\nlike the god or goddess they truly are..."),
        (16.75, 21.25, "where every woman is free to rise, to heal,\nand to remember her power."),
        (21.8, 23.85, "Your chains were never meant to hold you."), (24.35, 25.9, "Time to return to Earth.")]
body = sum(l for _, _, l in shots) - XF * (len(shots) - 1)
total = body + TITLE
os.makedirs(f"{R}/tmp", exist_ok=True)

def wrap9(t):
    import textwrap
    return "\n".join(textwrap.wrap(t.replace("\n", " "), 24))

def build(fmt):
    W, H = (1920, 1080) if fmt == "16x9" else (1080, 1920)
    cmd = ["ffmpeg", "-y", "-hide_banner", "-loglevel", "error"]
    for f, ss, l in shots: cmd += ["-ss", str(ss), "-t", str(l), "-i", f]
    cmd += ["-i", f"{P}/pitch_vo.mp3"]
    fc = []
    for i, (f, ss, l) in enumerate(shots):
        pre = f"[{i}:v]setpts=PTS-STARTPTS,fps={FPS},scale=1280:720,"
        if i == len(shots) - 1: pre += f"tpad=stop_mode=clone:stop_duration={TITLE},"
        if fmt == "16x9":
            fc.append(pre + f"scale={W}:{H}:flags=lanczos,setsar=1,format=yuv420p[v{i}]")
        else:
            fc.append(pre + f"split[a{i}][b{i}];[a{i}]scale=-2:{H},crop={W}:{H},boxblur=30:2,eq=brightness=-0.15[bg{i}];"
                      f"[b{i}]scale={W}:-2:flags=lanczos[fg{i}];[bg{i}][fg{i}]overlay=0:(H-h)/2-140,setsar=1,format=yuv420p[v{i}]")
        fc.append(f"[{i}:a]asetpts=PTS-STARTPTS,aresample=48000,volume=0.3[ca{i}]")
    prev, aprev, off = "v0", "ca0", 0.0
    for i in range(1, len(shots)):
        off += shots[i-1][2] - XF
        fc.append(f"[{prev}][v{i}]xfade=transition=fade:duration={XF}:offset={off:.2f}[x{i}]")
        fc.append(f"[{aprev}][ca{i}]acrossfade=d={XF}[ax{i}]")
        prev, aprev = f"x{i}", f"ax{i}"
    fs, cy = (48, "h-150") if fmt == "16x9" else (50, "h-500")
    d = f"[{prev}]"
    for k, (s, e, t) in enumerate(caps):
        if fmt == "9x16": t = wrap9(t)
        tf = f"{R}/tmp/p{fmt}{k}.txt"; open(tf, "w").write(t)
        s2, e2 = s + VO_DELAY, e + VO_DELAY
        al = f"if(lt(t,{s2}+0.2),(t-{s2})/0.2,if(gt(t,{e2}-0.2),({e2}-t)/0.2,1))"
        d += (f"drawtext=fontfile={FONT}:textfile={tf}:fontsize={fs}:fontcolor=white:line_spacing=14:borderw=3:"
              f"bordercolor=0x2a0a4a:shadowy=4:shadowcolor=black@0.6:x=(w-text_w)/2:y={cy}-text_h/2:"
              f"enable='between(t,{s2},{e2})':alpha='{al}',")
    ts = body
    open(f"{R}/tmp/title.txt", "w").write("ASCEND")
    tag = "The universe was never meant to be a prison." if fmt == "16x9" else "The universe was never\nmeant to be a prison."
    open(f"{R}/tmp/ptag{fmt}.txt", "w").write(tag)
    d += "".join(f"drawbox=x=0:y=0:w=iw:h=ih:color=0x1a0630@0.4:t=fill:enable='gte(t,{ts+k*0.25:.2f})'," for k in range(4))
    d += (
          f"drawtext=fontfile={FONT}:textfile={R}/tmp/title.txt:fontsize=180:fontcolor=0xF6D77A:borderw=4:bordercolor=0x3b0f63:"
          f"x=(w-text_w)/2:y=(h-text_h)/2-60:enable='gte(t,{ts})':alpha='min(1,(t-{ts})/0.7)',"
          f"drawtext=fontfile={FONT_R}:textfile={R}/tmp/ptag{fmt}.txt:fontsize=46:line_spacing=12:fontcolor=white:borderw=2:bordercolor=0x3b0f63:"
          f"x=(w-text_w)/2:y=h/2+100:enable='gte(t,{ts}+0.6)':alpha='min(1,(t-{ts}-0.6)/0.7)',"
          f"fade=t=in:st=0:d=0.5,fade=t=out:st={total-0.8:.2f}:d=0.8[vout]")
    fc.append(d)
    n = len(shots)
    fc.append(f"[{n}:a]adelay={int(VO_DELAY*1000)}|{int(VO_DELAY*1000)},volume=1.4[vo]")
    fc.append(f"[{aprev}]apad[bed];[bed][vo]amix=inputs=2:duration=longest:normalize=0,atrim=0:{total:.2f},afade=t=out:st={total-1:.2f}:d=1[aout]")
    out = f"{R}/ASCEND_pitch_trailer_{fmt}.mp4"
    cmd += ["-filter_complex", ";".join(fc), "-map", "[vout]", "-map", "[aout]", "-c:v", "libx264", "-preset", "medium",
            "-crf", "18", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-t", f"{total:.2f}", out]
    subprocess.run(cmd, check=True); print(out, round(total, 2))

for f in ("16x9", "9x16"): build(f)
