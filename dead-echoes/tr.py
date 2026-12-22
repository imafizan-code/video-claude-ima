import sys,json,wave,numpy as np
def ld(p):
    w=wave.open(p);return np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float32)/32768
from faster_whisper import WhisperModel
m=WhisperModel('large-v3',device='cpu',compute_type='int8',cpu_threads=2)
for n in sys.argv[1:]:
    s,i=m.transcribe(ld(f'work/wav/{n}.wav'),language=None if 'Clip' in n else 'ms',word_timestamps=True,condition_on_previous_text=False,beam_size=5)
    r=[dict(s=x.start,e=x.end,t=x.text,w=[[w.start,w.end,w.word] for w in x.words]) for x in s]
    json.dump(r,open(f'work/{n}.json','w'),ensure_ascii=False)
    print('##',n,i.language)
    for x in r: print(f"{x['s']:.2f}-{x['e']:.2f} {x['t']}",flush=True)
