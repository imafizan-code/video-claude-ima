"""Placeholder VO (gTTS, pitched down) for scenes with no recorded voice.
Each block = list of (spoken_text, subtitle_text). Writes vo/<name>.m4a and cues json."""
import json, os, subprocess, sys
from gtts import gTTS
OUT = sys.argv[1]
os.makedirs(OUT, exist_ok=True)
BLOCKS = {
    "hook": [("Berbaloi ke ShopeePay App?", "Berbaloi ke ShopeePay App?")],
    "s1a": [("Berbaloiii!", "Berbaloiii!"),
            ("Korang boleh Scan DuitNow QR anywhere with ShopeePay.", "Korang boleh Scan DuitNow QR anywhere with ShopeePay.")],
    "s1b": [("Tapi tahu tak,", "Tapi tahu tak,"),
            ("setiap DuitNow QR payment korang", "setiap DuitNow QR payment korang"),
            ("boleh dapat up to dua puluh ribu coins,", "boleh dapat up to 20K coins,"),
            ("bersamaan sehingga R M dua ratus!", "bersamaan sehingga RM200!")],
    "s1c": [("Coins yang korang kumpul boleh guna untuk next payment", "Coins yang korang kumpul boleh guna untuk next payment"),
            ("dan redeem rewards.", "dan redeem rewards."),
            ("More rewards your way!", "MORE rewards your way!")],
    "s2a": [("Kalau belum dapat gaji lagi,", "Kalau belum dapat gaji lagi,"),
            ("korang boleh bayar dengan S Pay Later", "korang boleh bayar dengan SPayLater"),
            ("via ShopeePay App dulu!", "via ShopeePay App dulu!")],
    "s2b": [("Bestnya, split payment kepada tiga bulan dengan sifar peratus.", "Bestnya, split payment kepada 3 bulan dengan 0%."),
            ("Senang nak manage cash flow.", "Senang nak manage cash flow."),
            ("Bayaran lebih fleksibel.", "Bayaran lebih fleksibel."),
            ("Atur ikut cara anda!", "Atur ikut cara anda!")],
}
GAP = 0.12
cues = {}
for name, parts in BLOCKS.items():
    pieces, t, cl = [], 0.0, []
    for k, (say, sub) in enumerate(parts):
        mp3 = os.path.join(OUT, f"_{name}_{k}.mp3")
        gTTS(say, lang="ms").save(mp3)
        wav = mp3[:-4] + ".wav"
        # pitch down ~15% (placeholder male-ish), speed up, trim silence at both ends
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", mp3, "-af",
                        "asetrate=24000*0.86,aresample=48000,atempo=1.5,"
                        "silenceremove=start_periods=1:start_threshold=-45dB,areverse,"
                        "silenceremove=start_periods=1:start_threshold=-45dB,areverse",
                        "-ac", "1", wav], check=True)
        d = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", wav]))
        cl.append((round(t, 2), sub))
        pieces.append(wav)
        t += d + GAP
    lst = os.path.join(OUT, f"_{name}.txt")
    with open(lst, "w") as f:
        for p in pieces:
            f.write(f"file '{os.path.abspath(p)}'\n")
            f.write(f"file '{os.path.abspath(os.path.join(OUT, '_gap.wav'))}'\n")
    if not os.path.exists(os.path.join(OUT, "_gap.wav")):
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i", "anullsrc=r=48000:cl=mono", "-t", str(GAP),
                        os.path.join(OUT, "_gap.wav")], check=True)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", lst,
                    "-c:a", "aac", "-b:a", "192k", os.path.join(OUT, f"{name}.m4a")], check=True)
    cues[name] = cl
    print(name, round(t, 2), cl)
json.dump(cues, open(os.path.join(OUT, "cues.json"), "w"), indent=1)
