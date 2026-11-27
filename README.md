# ASCEND — AI anime free-value content

Test batch of free-value videos for the ASCEND anime series (women's empowerment coaching).

## Output (`output/`)
| File | Format | What it is |
|---|---|---|
| **`ASCEND_pitch_trailer_16x9.mp4`** | 16:9, 31s | **Client pitch trailer**: Earth rescue → ascension → celestial worlds → return → ASCEND title, with Veyra voiceover + captions |
| **`ASCEND_pitch_trailer_9x16.mp4`** | 9:16, 31s | Same pitch trailer, vertical |
| `pitch/` | | New shots, keyframes (incl. Veyra character design), pitch voiceover |
| `ASCEND_divine_heirs_reel_9x16.mp4` | 9:16, 10s | Fully AI-generated scene "The Realm of Divine Heirs" (Higgsfield Seedance 2.5, client art as style reference) |
| `ASCEND_animated_teaser_16x9.mp4` | 16:9, 20s | The 4 concept images animated + Veyra voiceover + captions + ASCEND title |
| `ASCEND_animated_teaser_9x16.mp4` | 9:16, 20s | Same teaser, vertical (blurred-fill) for Reels/TikTok |
| `ASCEND_picture_reel_9x16.mp4` | 9:16, 22s | "Picture mode": slow pans over the stills + voiceover + captions (no video credits) |
| `clips/*.mp4` | 16:9, 5s each | Raw animated clips of each concept image |
| `audio/veyra_vo.mp3` | 19.7s | Voiceover (ElevenLabs v4, "Nina's voice") |

## Rebuild edits
```bash
python3 scripts/picture_reel.py      # picture-mode reel
python3 scripts/animated_teaser.py   # narrated animated teaser (16:9 + 9:16)
python3 scripts/pitch_trailer.py     # 30s client pitch trailer (16:9 + 9:16)
```
Requires ffmpeg.
