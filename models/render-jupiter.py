"""Prepare the Jupiter cloud texture, poster, rings, and starfield for the site.

python3 models/render-jupiter.py /path/to/PIA07782.jpg
PIA07782: https://science.nasa.gov/photojournal/cassinis-best-maps-of-jupiter-cylindrical-map/
Cloud map credit: NASA/JPL/Space Science Institute
"""
from pathlib import Path
import subprocess
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageEnhance

checkout = Path(__file__).resolve().parent.parent
output = checkout / 'public/media/jupiter'
output.mkdir(parents=True, exist_ok=True)
source = Image.open(sys.argv[1]).convert('RGB')
source = source.crop((0, 0, source.width - 1, source.height - 1))
source = source.resize((2048, 1024), Image.Resampling.LANCZOS)
source = ImageEnhance.Color(source).enhance(1.21)
source.save(output / 'cassini-map.webp', quality=91, method=6)

with Image.open(output / 'cassini-map.webp') as compressed:
    texture = compressed.convert('RGBA')

renderer = """
import { createJupiterGlobe } from './src/jupiter-globe.js'
const chunks = []
for await (const chunk of process.stdin) chunks.push(chunk)
const input = Buffer.concat(chunks)
const map = new Uint8ClampedArray(input.buffer, input.byteOffset, input.length)
const size = Number(process.argv[1])
const result = new Uint8ClampedArray(size * size * 4)
createJupiterGlobe(size, 2048, 1024, map, result).draw(0)
process.stdout.write(Buffer.from(result))
"""
size = 1000
result = subprocess.run(
    ['node', '--input-type=module', '-e', renderer, str(size)],
    input=texture.tobytes(), cwd=checkout, check=True, stdout=subprocess.PIPE,
).stdout
poster = Image.frombytes('RGBA', (size, size), result)
poster.save(output / 'jupiter-poster.webp', quality=93, method=6)

width, height = 1560, 858
yy, xx = np.mgrid[0:height, 0:width].astype(np.float32)
x = (xx + .5) / width * 5.6 - 2.8
y = (1 - (yy + .5) / height) * 3.08 - 1.54
roll, elevation = .18, .20
u = x * np.cos(roll) + y * np.sin(roll)
v = (-x * np.sin(roll) + y * np.cos(roll)) / np.sin(elevation)
depth = -v * np.cos(elevation)
radius = np.sqrt(u*u + v*v)

def band(center, softness):
    return np.exp(-((radius-center)/softness)**2)

dust = np.maximum(0, .52 + .20*np.sin(167*radius) + .12*np.cos(489*radius))
main = (band(1.768, .027)*.34 + band(1.695, .064)*.21 + band(1.80,.009)*.13) * dust
halo = band(1.48, .14)*.069*dust
gossamer = (band(1.92,.115)*.065 + band(2.23,.2)*.043 + band(2.46,.08)*.017)*dust
radians = np.arctan2(v,u)
glare = .65 + .32*np.cos(radians-.62) + .09*np.cos(2*radians+1.)
behind_shadow = (u > .77) & (np.abs(v + .13) < .47)
alpha = np.clip((main+halo+gossamer)*glare*np.where(behind_shadow,.31,1.),0,1)
warm = np.clip(.52 + .37*np.cos(radians+.41), 0, 1)
ring = np.stack((179+67*warm,181+30*warm,199-27*warm,alpha*255),-1)
for filename, side in (('rings-back', depth < 0), ('rings-front', depth >= 0)):
    pixels = ring.copy()
    pixels[:,:,3] *= side
    Image.fromarray(np.uint8(pixels), 'RGBA').save(output / f'{filename}.webp', quality=91, method=6)

rng = np.random.default_rng(191)
w,h = 1680,1000
sy,sx = np.mgrid[0:h,0:w].astype(np.float32)
sx /= w
sy /= h
bend = sy - .73 + .48*sx + .065*np.sin(sx*7)
mist = np.exp(-(bend/.155)**2) * np.exp(-((sx-.65)/.39)**2)
wide = np.exp(-((sx-.73)/.42)**2 - ((sy-.47)/.55)**2)
grain = np.zeros((h,w),dtype=np.float32)
for frequency, strength in ((15, 2.1), (36, 1.5), (94, .98), (242, .54)):
    raw=rng.integers(0,255,(max(2,frequency//2),frequency),dtype=np.uint8)
    blown=Image.fromarray(raw).resize((w,h),Image.Resampling.BICUBIC)
    grain+=(np.asarray(blown,dtype=np.float32)/255-.5)*strength
veins = np.clip(.2+grain*.35,0,.77)*mist
z = rng.uniform(-.95,.95,(h,w))
rgb = np.stack((6+wide*7+mist*3+veins*19+z,
                7+wide*8+mist*5+veins*20+z,
                12+wide*13+mist*14+veins*25+z),-1)
space=Image.fromarray(np.uint8(np.clip(rgb,0,255)),'RGB')
stars=ImageDraw.Draw(space)
for num in range(1180):
    px,py = rng.integers(0,(w,h))
    brightness=int(25+148*rng.power(.36))
    cool=rng.uniform(-12,19)
    if num < 22:
        glow = space.getpixel((px,py))
        stars.line((px-2,py,px+2,py),fill=tuple(min(255,c+21) for c in glow))
        stars.line((px,py-2,px,py+2),fill=tuple(min(255,c+19) for c in glow))
    stars.point((px,py),fill=(brightness,brightness,min(255,max(0,round(brightness+cool)))))
space.save(output/'deep-space.webp',quality=87,method=6)

# Open Graph preview of the opening lighting and ring geometry.
art = space.resize((1200,630),Image.Resampling.LANCZOS).convert('RGBA')
ring_size = (1158,637)
def overlay_ring(name):
    ring = Image.open(output / f'{name}.webp').convert('RGBA')
    ring = ring.resize(ring_size, Image.Resampling.LANCZOS)
    art.alpha_composite(ring,(165,-2))
overlay_ring('rings-back')
art.alpha_composite(poster.resize((432,432),Image.Resampling.LANCZOS),(525,99))
overlay_ring('rings-front')
art.convert('RGB').save(output/'share.webp',quality=89,method=6)
