# bg + matte + person for one range: comp.sh start count
s=$1;n=$2;p=$(printf %05d $s);ss=$(python3 -c "print(f'{$s/30:.4f}')")
python3 bg.py $s $n w3/m/bg$p.mp4
ffmpeg -v error -y -threads 1 -i w3/m/bg$p.mp4 -ss $ss -i projB/assets/base.mp4 -i w3/m/$p.mkv -filter_complex_threads 1 -filter_complex "[0]scale=1080:1920:flags=bicubic,gblur=1.2,format=gbrp[b];[1]colorbalance=rs=-.03:bs=.03:rm=-.02:bm=.02,format=gbrp[f];[2]format=gray,scale=1080:1920:flags=bicubic,erosion,erosion,gblur=1.6,format=gbrp[m];[b][f][m]maskedmerge,format=yuv420p[o]" -map "[o]" -frames:v $n -r 30 -c:v libx264 -preset veryfast -crf 17 -g 15 w3/m/out$p.mp4
