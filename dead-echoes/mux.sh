cd seg; ls *.mp4 | sed "s/.*/file '&'/" > v.txt; ls *.wav | sed "s/.*/file '&'/" > a.txt
ffmpeg -v error -y -f concat -i a.txt -af "highpass=f=85,afftdn=nr=8:nf=-42,equalizer=f=3000:t=q:w=1.2:g=2,acompressor=threshold=-20dB:ratio=2.5:attack=8:release=150,loudnorm=I=-15.5:TP=-2:LRA=8,aresample=48000" -ac 2 ../proj/assets/voice.wav &
ffmpeg -v error -y -f concat -i v.txt -vf "curves=all='0/0 0.5/0.45 0.85/0.76 1/0.93',tpad=stop_mode=clone:stop_duration=0.6" -c:v libx264 -preset veryfast -crf 17 -g 15 -pix_fmt yuv420p -movflags +faststart ../proj/assets/base.mp4 & wait; echo done
