#!/bin/bash
# comparison compilation V2 → V3 (owner review only; cards with labels)
cd /home/user/Vicecrypta-/projects/p02; W=v3/cmp; mkdir -p $W; rm -f $W/*.mp4 $W/list.txt
F=/home/user/Vicecrypta-/projects/p02/fonts/Montserrat.ttf; G=/home/user/Vicecrypta-/projects/p02/fonts/CormorantGaramond.ttf
card(){ ffmpeg -v error -y -f lavfi -i color=c=0x0B0B0C:s=1080x1920:d=1.3:r=30 -f lavfi -i anullsrc=r=48000:cl=stereo -t 1.3 \
  -vf "drawtext=fontfile=$F:text='$1':fontsize=40:fontcolor=0xC8A96A:x=(w-text_w)/2:y=860,drawtext=fontfile=$G:text='$2':fontsize=76:fontcolor=0xF6F1E7:x=(w-text_w)/2:y=930" \
  -c:v libx264 -crf 20 -pix_fmt yuv420p -c:a aac -ar 48000 -shortest $W/$3.mp4; echo "file '$PWD/$W/$3.mp4'" >> $W/list.txt; }
norm(){ ffmpeg -v error -y -i $1 -vf "scale=1080:1920,fps=30,format=yuv420p" -c:v libx264 -crf 20 -c:a aac -ar 48000 -ac 2 $W/$2.mp4; echo "file '$PWD/$W/$2.mp4'" >> $W/list.txt; }
i=0
for pair in "A01:V3_01:Monaco Lifestyle" "A02:V3_02:Après-Ski Experience" "A03:V3_03:Dream Garage" "A04:V3_04:Mediterranean Summer"; do
  IFS=: read a b t <<< "$pair"; i=$((i+1))
  card "V2 · $a (before)" "$t" c${i}a; norm renders/v2/$a.mp4 v${i}a
  card "V3 · $b (new)" "$t" c${i}b; norm renders/v3/$b.mp4 v${i}b
done
ffmpeg -v error -y -f concat -safe 0 -i $W/list.txt -c:v libx264 -crf 23 -preset fast -maxrate 6M -bufsize 12M -c:a aac -b:a 192k -movflags +faststart renders/v3/P02_V3_comparativa_V2_vs_V3.mp4
echo done
