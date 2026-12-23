i=$1; read n a f z < <(python3 -c "
import json;e=json.load(open('w2/edl.json'))[$i];print(e['n'],round(e['a'],4),e['f'],e['z'])")
GM=0.86; case $n in 2533) O=170;; 2526) O=110;; 2516) O=60;; 2508) O=40;; *) O=0;; esac
d=$(python3 -c "print($f/30)")
TM="zscale=t=linear:npl=850,format=gbrpf32le,zscale=p=bt709,tonemap=mobius:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv420p"
Z=$(python3 -c "w=int(1080*$z)//2*2;h=int(1920*$z)//2*2;print(f'scale={w}:{h}:flags=lanczos,crop=1080:1920:(iw-1080)/2:ih-1920,pad=1080:{1920+$O}:0:$O:black,crop=1080:1920:0:0')")
ffmpeg -v error -y -threads 2 -ss $a -i src2/IMG_$n.MOV -t $d -vf "fps=30,$TM,$Z,eq=saturation=0.92:gamma=$GM" -frames:v $f -an -c:v libx264 -preset veryfast -crf 16 -g 15 segB/$(printf %02d $i).mp4
A=src2/IMG_$n.MOV; [ $n = 2533 ] && A=w2/fixA.wav
ffmpeg -v error -y -ss $a -i $A -t $d -vn -ac 1 -ar 48000 -af "afade=t=in:d=0.012,afade=t=out:st=$(python3 -c "print($d-.02)"):d=0.02,apad=whole_dur=$d" segB/$(printf %02d $i).wav
