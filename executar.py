from pathlib import Path
import sys, subprocess, hashlib
from PIL import Image, ImageDraw, ImageFont
from src.rotas import xy, grafo, zonas, pedidos, calcular
subprocess.run([sys.executable, 'src/rotas.py'], check=True)
r = subprocess.run([sys.executable, '-m', 'unittest', 'discover', '-s', 'tests', '-v'], capture_output=True, text=True)
print(r.stderr)
Path('outputs/testes.txt').write_bytes(r.stderr.encode())
r.check_returncode()
cores = ['#006F72', '#AA4519', '#5341A8']

def pos(i):
    x, y = xy[i]
    return (75 + 220 * x, 60 + 145 * y)
for nome in ['mapa', 'plano']:
    im = Image.new('RGB', (1030, 705), 'white')
    d = ImageDraw.Draw(im)
    f = ImageFont.truetype('DejaVuSans.ttf' if sys.platform != 'win32' else 'arial.ttf', 25)
    for a in grafo:
        for b, t in grafo[a].items():
            if a > b:
                continue
            x, y = pos(a)
            u, v = pos(b)
            d.line([x, y, u, v], '#A9BCC7', 5)
            if nome == 'mapa':
                d.text(((x + u) // 2, (y + v) // 2), str(t) if a in grafo[b] else '→ ' + str(t), '#15344B', font=f, anchor='mm', stroke_width=4, stroke_fill='white')
    if nome == 'plano':
        for j, (_, _, _, p) in enumerate(calcular()['A*']):
            d.line([(x + j * 7 - 7, y + j * 7 - 7) for x, y in map(pos, p)], cores[j], 6)
    for i in xy:
        x, y = pos(i)
        cor = next((cores[j] for j, z in enumerate(zonas()) if i in z), '#182E47' if i == 12 else '#E0EAF0')
        d.ellipse((x - 24, y - 24, x + 24, y + 24), cor)
        d.text((x, y), str(i), 'white' if i in pedidos + [12] else '#17334D', font=f, anchor='mm')
    im.save('outputs/' + nome + '.png')
totais = {k: sum((r[0] for r in rs)) for k, rs in calcular().items()}
im = Image.new('RGB', (1030, 440), 'white')
d = ImageDraw.Draw(im)
d.text((32, 20), 'Tempo total de deslocamento da frota (min)', font=f, fill='#17334D')
for i, (k, v) in enumerate(totais.items()):
    y = 90 + i * 68
    x = 190 + int(730 * v / max(totais.values()))
    d.text((32, y), k, font=f, fill='#17334D')
    d.rounded_rectangle((190, y, x, y + 30), 5, fill='#006F72' if k == 'A*' else '#526D85')
    d.text((x + 14, y), str(v), font=f, fill='#17334D')
im.save('outputs/tempos.png')
for pasta in ['data', 'outputs']:
    itens = sorted(Path(pasta).glob('*'))
    Path('docs/' + pasta + '.sha256').write_bytes(''.join((hashlib.sha256(p.read_bytes()).hexdigest() + '  ' + p.as_posix() + '\n' for p in itens)).encode())
