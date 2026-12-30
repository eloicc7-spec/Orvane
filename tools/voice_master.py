"""Narration master: python voice_master.py in.wav out.wav seconds — gentle low-shelf, de-harsh, compression, short dark room; no music. Loudness −16 LUFS."""
import subprocess, sys
i, o, T = sys.argv[1:]
f = f"[0:a]highpass=f=55,equalizer=f=120:t=q:w=.9:g=3.5,equalizer=f=320:t=q:w=1.1:g=-2,equalizer=f=3200:t=q:w=1.2:g=1.5,equalizer=f=7200:t=q:w=1.6:g=-3,acompressor=threshold=-22dB:ratio=3:attack=8:release=160:makeup=4,asplit[d][s];[s]highpass=f=180,lowpass=f=3200,aecho=.6:.5:31|53|79|113:.28|.22|.16|.10,volume=.28[w];[d][w]amix=inputs=2:normalize=0,loudnorm=I=-16:TP=-1.5:LRA=9,apad,atrim=0:{T},aresample=48000,pan=stereo|c0=c0|c1=c0[a]"
subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", i, "-filter_complex", f, "-map", "[a]", o], check=True)
