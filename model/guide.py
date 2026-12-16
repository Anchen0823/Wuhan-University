import json
from pathlib import Path
root=Path(__file__).resolve().parents[1]
data=json.loads((root/'model'/'map.json').read_text('utf8'))
def path(p):
    return 'M'+' '.join(f'{207+x*.064:.1f},{143-y*.06:.1f}' for x,y in p)
svg=['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 380 240"><path fill="#e7e5d9" d="M0 0h380v240H0z"/>',f'<path fill="#a3cbd0" d="{path(data["lake"])} L380,166V0H232Z"/>']
for k,v in enumerate(data['zones'].values()):
    for p in v:svg.append(f'<path fill="{["#8ea985","#80a788","#719984","#81a38d"][k]}" d="{path(p)}Z"/>')
for i,t,n,p in data['roads']:
    if t in ['primary','secondary','tertiary','residential','trunk']:
        svg.append(f'<path d="{path(p)}" stroke="#f9f4e0" stroke-width=".6" fill="none"/>')
svg.append('<path fill="#305b53" d="M20,13l-5 17 5-4 5 4Z"/><text font-family="serif" font-size="10" x="16" y="43">N</text><text x="289" y="84" font-family="serif" fill="#3f777f" font-size="12">东　湖</text></svg>')
(root/'public'/'guide.svg').write_text(''.join(svg),'utf8')
