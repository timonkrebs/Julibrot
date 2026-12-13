# Clips einlesen (ffmpeg → rohes RGB), als .npy ablegen; Kontaktbogen
import subprocess, sys, numpy as np
from PIL import Image
IN = '/home/claude/fhnw_in'
def read(name, w=1920, h=1080):
    p = subprocess.run(['ffmpeg', '-v', 'error', '-i', f'{IN}/{name}.mp4', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True, check=True)
    return np.frombuffer(p.stdout, np.uint8).reshape(-1, h, w, 3)
if __name__ == '__main__':
    names = ['7df18996', 'e91484c7', 'e4d2e0eb', '6c2cacf9']
    rows = []
    for n in names:
        v = read(n); print(n, v.shape, 'mean', v.mean().round(2), 'diff first/last', np.abs(v[0].astype(int) - v[-1].astype(int)).mean().round(3), 'diff 0/75', np.abs(v[0].astype(int) - v[75].astype(int)).mean().round(3), 'diff 0/1', np.abs(v[0].astype(int) - v[1].astype(int)).mean().round(3))
        np.save(f'/home/claude/fhnw/{n}.npy', v)
        rows.append(np.concatenate([np.asarray(Image.fromarray(v[i]).resize((384, 216))) for i in (0, 37, 75, 112, 149)], axis=1))
    Image.fromarray(np.concatenate(rows, axis=0)).save('/home/claude/fhnw/contact.png')
