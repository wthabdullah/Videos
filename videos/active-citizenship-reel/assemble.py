# python assemble.py FRAMES_DIR MIX.wav OUT.mp4 : averages sub-frames into motion blur, encodes, adds the mix
import sys,glob,os,subprocess,numpy as np
from PIL import Image
from concurrent.futures import ThreadPoolExecutor
d,mix,out=sys.argv[1:4];N=1662
g={i:sorted(glob.glob(f'{d}/{i:04d}_*.jpg')) for i in range(N)};bad=[i for i in g if len(g[i])not in(1,5)]
assert not bad,('incomplete frames',bad[:10])
p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','60','-i','-','-i',mix,'-vf','scale=out_color_matrix=bt709:out_range=tv','-c:v','libx264','-preset','medium','-crf','21','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-b:a','256k','-ar','48000','-shortest','-movflags','+faststart',out],stdin=subprocess.PIPE)
def load(i):
    a=[np.asarray(Image.open(f).convert('RGB'),np.float32) for f in g[i]]
    return (sum(a)/len(a)+.5).astype(np.uint8).tobytes()
with ThreadPoolExecutor(4) as e:
    for s in range(0,N,32):
        for b in e.map(load,range(s,min(N,s+32))):p.stdin.write(b)
p.stdin.close();sys.exit(p.wait())
