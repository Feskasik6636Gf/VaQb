"""python3 assemble.py <frames_dir> <voice.mp3> <out.mp4> — планы по timeline.json, субтитры по words.json, звук."""
import json, os, subprocess, sys, glob
D = os.path.dirname(os.path.abspath(__file__))
frames, voice, out = sys.argv[1:4]
STEP = int(os.environ.get('STEP', 2))
tl = json.load(open(f'{D}/timeline.json')); words = json.load(open(f'{D}/words.json'))

def ts(t): return f'{int(t // 3600)}:{int(t % 3600 // 60):02d}:{t % 60:05.2f}'
ws = [(w[0].strip(), w[1], w[2]) for s in words for w in s['w']]
ev = []; i = 0
while i < len(ws):
    grp = ws[i:i + 2]
    if len(grp) == 2 and (len(grp[0][0]) + len(grp[1][0]) > 16 or grp[0][0].endswith(('.', '?', '!', ','))): grp = grp[:1]
    st = grp[0][1]; i += len(grp)
    en = ws[i][1] if i < len(ws) else grp[-1][2]
    ev.append(f"Dialogue: 0,{ts(st)},{ts(max(en, st + 0.13))},C,,0,0,0,,{' '.join(g[0] for g in grp).upper()}")
hdr = """[Script Info]
ScriptType: v4.00+
PlayResX: 1920
PlayResY: 1080

[V4+ Styles]
Format: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding
Style: C,Montserrat ExtraBold,86,&H00FFFFFF,&H00FFFFFF,&H00000000,&H80000000,-1,0,0,0,100,100,0,0,1,8,4,2,40,40,70,1

[Events]
Format: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text
"""
open('subs.ass', 'w').write(hdr + '\n'.join(ev) + '\n')

segs = []
for s in tl:
    seq = sorted(glob.glob(f"{frames}/{s['id']}_*.png"))
    if not seq: continue
    tmp = f"tmp_{s['id']}"; os.makedirs(tmp, exist_ok=True)
    for k, f in enumerate(seq):
        d = f"{tmp}/{k:05d}.png"
        if not os.path.exists(d): os.symlink(os.path.abspath(f), d)
    fn = f"seg_{s['id']}.mp4"
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', str(30 // STEP), '-i', f'{tmp}/%05d.png',
                    '-vf', f"fps=30,tpad=stop_mode=clone:stop_duration=2,trim=end_frame={s['frames']},setpts=N/30/TB,format=yuv420p",
                    '-c:v', 'libx264', '-crf', '14', '-preset', 'fast', '-r', '30', fn], check=True)
    segs.append(fn)
open('list.txt', 'w').write(''.join(f"file '{f}'\n" for f in segs))
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', 'list.txt', '-c', 'copy', 'video_nosub.mp4'], check=True)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', 'video_nosub.mp4', '-i', voice, '-vf', 'subtitles=subs.ass', '-map', '0:v', '-map', '1:a',
                '-c:v', 'libx264', '-crf', '17', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-shortest', out], check=True)
print('done', out)
