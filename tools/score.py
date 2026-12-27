"""Project 02 — original music by code (MIDI composed here → FluidSynth + FluidR3 GM soundfont (MIT) → mastered WAV).
Every cue is generated from its own key, tempo, progression and instrumentation; nothing sampled from other music.
Usage: python score.py <cue> <out.wav> [seconds]   cues: a01 a02 b01 b02 c01 c02"""
import random
import subprocess
import sys
from pathlib import Path

import mido

SF2 = "/usr/share/sounds/sf2/FluidR3_GM.sf2"
NOTE = {"C": 0, "C#": 1, "D": 2, "D#": 3, "E": 4, "F": 5, "F#": 6, "G": 7, "G#": 8, "A": 9, "A#": 10, "B": 11}


def chord(name, octave=4):
    """'Am', 'F#m', 'Cmaj7', 'G', 'Fmaj7#11' → MIDI notes (root position)."""
    root = name[:2] if len(name) > 1 and name[1] == "#" else name[:1]
    q = name[len(root):]
    r = 12 * (octave + 1) + NOTE[root]
    third = 3 if q.startswith("m") and not q.startswith("maj") else 4
    notes = [r, r + third, r + 7]
    if "maj7" in q:
        notes.append(r + 11)
    elif "7" in q:
        notes.append(r + 10)
    if "#11" in q:
        notes.append(r + 18)
    if "sus2" in q:
        notes[1] = r + 2
    return notes


class Song:
    def __init__(self, bpm):
        self.bpm, self.tpb = bpm, 480
        self.tracks = {}  # ch -> list of (abs_tick, msg)

    def prog(self, ch, program):
        self.tracks.setdefault(ch, []).append((0, mido.Message("program_change", channel=ch, program=program)))

    def cc(self, ch, ctl, val, beat=0):
        self.tracks.setdefault(ch, []).append((int(beat * self.tpb), mido.Message("control_change", channel=ch, control=ctl, value=val)))

    def note(self, ch, n, beat, dur, vel=80):
        t0, t1 = int(beat * self.tpb), int((beat + dur) * self.tpb)
        tr = self.tracks.setdefault(ch, [])
        tr.append((t0, mido.Message("note_on", channel=ch, note=int(n), velocity=max(1, min(127, int(vel))))))
        tr.append((t1, mido.Message("note_off", channel=ch, note=int(n), velocity=0)))

    def save(self, path):
        mf = mido.MidiFile(ticks_per_beat=self.tpb)
        meta = mido.MidiTrack()
        meta.append(mido.MetaMessage("set_tempo", tempo=mido.bpm2tempo(self.bpm), time=0))
        mf.tracks.append(meta)
        for ch, ev in self.tracks.items():
            tr = mido.MidiTrack()
            last = 0
            for t, m in sorted(ev, key=lambda x: (x[0], 0 if x[1].type in ("program_change", "control_change", "note_off") else 1)):
                tr.append(m.copy(time=t - last))
                last = t
            mf.tracks.append(tr)
        mf.save(path)


def pad(s, ch, prog_, chords, bars, vel=52, octave=4, beats=4):
    s.prog(ch, prog_)
    for b in range(bars):
        for n in chord(chords[b % len(chords)], octave):
            s.note(ch, n, b * beats, beats, vel + random.randint(-4, 4))


def arp(s, ch, prog_, chords, bars, step=0.5, vel=64, octave=4, beats=4, pattern=(0, 1, 2, 3, 2, 1), start_bar=0):
    s.prog(ch, prog_)
    for b in range(start_bar, bars):
        c = chord(chords[b % len(chords)], octave)
        c = c + [c[0] + 12, c[1] + 12]
        for k in range(int(beats / step)):
            s.note(ch, c[pattern[k % len(pattern)] % len(c)], b * beats + k * step, step * 1.6, vel + random.randint(-8, 6) + (6 if k == 0 else 0))


def bass(s, ch, prog_, chords, bars, step=1.0, vel=70, beats=4, start_bar=0):
    s.prog(ch, prog_)
    for b in range(start_bar, bars):
        r = chord(chords[b % len(chords)], 2)[0]
        for k in range(int(beats / step)):
            s.note(ch, r, b * beats + k * step, step * 0.9, vel)


def drums(s, bars, kick=(0, 2), hat=0.5, snare=(1, 3), vel=60, start_bar=0, beats=4):
    for b in range(start_bar, bars):
        for k in kick:
            s.note(9, 36, b * beats + k, 0.2, vel + 10)
        for k in snare:
            s.note(9, 38 if vel > 50 else 37, b * beats + k, 0.2, vel - 8)
        if hat:
            for k in range(int(beats / hat)):
                s.note(9, 42, b * beats + k * hat, 0.1, vel - 22 + (8 if k % 2 == 0 else 0))


def melody(s, ch, prog_, notes, vel=78):
    """notes: list of (midi, beat, dur)."""
    s.prog(ch, prog_)
    for n, b, d in notes:
        s.note(ch, n, b, d, vel + random.randint(-6, 6))


def cue(name, seconds):
    random.seed(name)
    if name == "a01":  # Mediterranean warmth: D major, nylon guitar + piano + strings, light shaker
        s = Song(84)
        bars = int(seconds * 84 / 60 / 4) + 2
        ch = ["D", "A", "Bm", "G"]
        pad(s, 0, 48, ch, bars, 46)                                   # strings
        arp(s, 1, 24, ch, bars, 0.5, 62, 3, pattern=(0, 2, 1, 2, 3, 2, 1, 2))   # nylon guitar
        arp(s, 2, 0, ch, bars, 1.0, 58, 5, pattern=(0, 2, 3, 1), start_bar=2)   # piano sparkle
        bass(s, 3, 32, ch, bars, 2.0, 62, start_bar=2)
        for b in range(4, bars):
            s.note(9, 70, b * 4 + 1, 0.1, 34)
            s.note(9, 70, b * 4 + 3, 0.1, 34)
    elif name == "a02":  # Alpine air: F#m, celesta + choir + strings, slow
        s = Song(70)
        bars = int(seconds * 70 / 60 / 4) + 2
        ch = ["F#m", "D", "A", "Esus2"]
        pad(s, 0, 52, ch, bars, 44, 4)                                # choir aahs
        pad(s, 1, 49, ch, bars, 40, 3)                                # slow strings
        arp(s, 2, 8, ch, bars, 0.5, 56, 5, pattern=(0, 2, 3, 2, 1, 3, 2, 0))    # celesta
        melody(s, 3, 73, [(78, 16, 2), (76, 18, 2), (73, 20, 4), (71, 26, 2), (73, 28, 4)], 60)  # flute
    elif name == "b01":  # Vertical city: Em pulse, synth bass + arp + drums
        s = Song(112)
        bars = int(seconds * 112 / 60 / 4) + 2
        ch = ["Em", "C", "G", "D"]
        pad(s, 0, 89, ch, bars, 42, 4)                                # warm pad
        bass(s, 1, 38, ch, bars, 0.5, 72)                             # synth bass 8ths
        arp(s, 2, 81, ch, bars, 0.25, 50, 5, pattern=(0, 1, 2, 3), start_bar=2)  # saw arp 16ths
        drums(s, bars, kick=(0, 1.5, 2), hat=0.5, snare=(1, 3), vel=58, start_bar=4)
    elif name == "b02":  # Starlight: C lydian wonder, harp + music box + strings
        s = Song(64)
        bars = int(seconds * 64 / 60 / 4) + 2
        ch = ["Cmaj7", "Fmaj7#11", "Am7", "G"]
        pad(s, 0, 48, ch, bars, 40, 4)
        arp(s, 1, 46, ch, bars, 0.5, 60, 4, pattern=(0, 1, 2, 3, 4, 3, 2, 1))   # harp
        arp(s, 2, 10, ch, bars, 1.0, 50, 6, pattern=(3, 2, 0, 1), start_bar=2)  # music box stars
    elif name == "c01":  # Time: A minor solo piano + clock + cello
        s = Song(60)
        bars = int(seconds * 60 / 60 / 4) + 2
        ch = ["Am", "F", "C", "E"]
        arp(s, 0, 0, ch, bars, 0.5, 54, 4, pattern=(0, 1, 2, 1))
        pad(s, 1, 42, ch, bars, 46, 2)
        s.prog(2, 115)
        for k in range(bars * 8):                                     # tick-tock (woodblock)
            s.note(2, 76 if k % 2 == 0 else 77, k * 0.5, 0.1, 40)
        melody(s, 3, 0, [(76, 8, 2), (74, 10, 1), (72, 11, 1), (71, 12, 4), (72, 16, 2), (74, 18, 2), (69, 20, 4)], 70)
    elif name == "c02":  # Nobody saw the beginning: Dm ostinato → F major lift, timpani
        s = Song(92)
        bars = int(seconds * 92 / 60 / 4) + 2
        half = bars // 2
        ch1, ch2 = ["Dm", "Bb" if False else "A#", "F", "C"], ["F", "C", "Dm", "A#"]
        s.prog(0, 48)
        for b in range(bars):
            c = chord((ch1 if b < half else ch2)[b % 4], 3)
            for k in range(8):
                s.note(0, c[k % 3] + (12 if k % 4 == 3 else 0), b * 4 + k * 0.5, 0.45, 50 + b * 2)
        pad(s, 1, 49, ch1[:2] * 0 + ch1, half, 40, 4)
        pad(s, 2, 52, ch2, bars, 0, 4) if False else None
        s.prog(3, 47)
        for b in range(2, bars, 2):
            s.note(3, 38, b * 4, 1.0, 60 + b * 3)
        melody(s, 4, 0, [(74, half * 4 + 0, 2), (77, half * 4 + 2, 2), (81, half * 4 + 4, 4), (79, half * 4 + 8, 2), (77, half * 4 + 10, 6)], 80)
        pad(s, 5, 48, ch2, bars, 48, 4)
    else:
        raise SystemExit(__doc__)
    return s


def render(name, out, seconds=40):
    out = Path(out)
    mid = out.with_suffix(".mid")
    cue(name, seconds).save(mid)
    raw = out.with_suffix(".raw.wav")
    subprocess.run(["fluidsynth", "-ni", "-g", "0.7", "-r", "48000", "-R", "1", "-C", "1", "-F", str(raw), SF2, str(mid)],
                   check=True, capture_output=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(raw), "-t", str(seconds),
                    "-af", f"aecho=0.8:0.6:60|120:0.25|0.15,afade=t=in:d=0.6,afade=t=out:st={seconds - 2.5}:d=2.5,loudnorm=I=-18:TP=-2",
                    "-ar", "48000", "-ac", "2", str(out)], check=True)
    raw.unlink(missing_ok=True)
    return out


if __name__ == "__main__":
    print(render(sys.argv[1], sys.argv[2], float(sys.argv[3]) if len(sys.argv) > 3 else 40))
