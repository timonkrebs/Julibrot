#!/bin/bash
# Für jeden Film: Ton herausziehen und mit HQ5 in Stimme und Musik trennen (nacheinander, sonst reicht der Speicher nicht)
for f in "$@"; do
  d=/home/claude/jb/ton/film/$f; mkdir -p $d
  [ -f $d/alt.wav ] || ffmpeg -y -loglevel error -i /home/claude/jb/transfer/filme/$f.mp4 -vn -ac 2 -ar 44100 -c:a pcm_s16le $d/alt.wav
  [ -f $d/hq5_musik.wav ] || python3 /home/claude/jb/ton/src/trennen2.py $f 2>&1 | grep -v -i warn | grep -v "Speicher max" | tail -1
done
echo FERTIG
