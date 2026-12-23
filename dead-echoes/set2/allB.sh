set -e
cd projB
npx -y hyperframes render . -q looks -f 30 -w 4 --sdr -o ../w2/preview50.mp4 > ../w2/render50.log 2>&1
cd ..; ffmpeg -v error -y -i w2/preview50.mp4 -vf hqdn3d=1.5:1.5:4:4 -c:v libx264 -preset veryfast -crf 25 -maxrate 5M -bufsize 10M -pix_fmt yuv420p -c:a aac -b:a 160k -movflags +faststart out/DeadEchoes_baru_1minit_seram_v6.mp4
echo ALLDONE
