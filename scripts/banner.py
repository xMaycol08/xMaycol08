# Banner "profile.sh --live": retrato en puntos (dither) + panel SYSTEM.INFO
# Uso: pip install opencv-python numpy  &&  python scripts/banner.py foto_sin_fondo.png assets/banner.svg [points.json]
import sys, cv2, numpy as np
src, out = sys.argv[1], sys.argv[2]
W,H=1200,560; PINK='#ff2d6f'; CY='#5eead4'
mono="ui-monospace,SFMono-Regular,Consolas,'Liberation Mono',Menlo,monospace"
# ---------- puntos del retrato ----------
im=cv2.imread(src,cv2.IMREAD_UNCHANGED)
a=im[...,3]; ys,xs=np.where(a>20); im=im[ys.min():ys.max(),xs.min():xs.max()]
# panel interior ~ 380 x 400 ; ajustar retrato (cabeza a brazos)
im=im[:int(im.shape[0]*0.60)]
PW,PH=360,380
s=min(PW/im.shape[1],PH/im.shape[0]); im=cv2.resize(im,None,fx=s,fy=s,interpolation=cv2.INTER_AREA)
g=cv2.cvtColor(im[...,:3],cv2.COLOR_BGR2GRAY).astype(np.float32)/255; al=im[...,3]>110
g=np.clip((g-0.15)*1.5,0,1)**1.1
STEP=2
# tono fiel: contraste local (CLAHE) + Floyd-Steinberg -> retrato positivo sobre fondo oscuro
g8=(np.clip(g,0,1)*255).astype(np.uint8)
g8=cv2.createCLAHE(clipLimit=2.2,tileGridSize=(6,6)).apply(cv2.cvtColor(im[...,:3],cv2.COLOR_BGR2GRAY))
gs=cv2.resize(g8,None,fx=1/STEP,fy=1/STEP,interpolation=cv2.INTER_AREA).astype(np.float32)/255
ms=cv2.resize(al.astype(np.uint8),None,fx=1/STEP,fy=1/STEP,interpolation=cv2.INTER_NEAREST)>0
gs=np.clip((gs-0.08)/0.85,0,1)**1.15
h,w=gs.shape; e=np.where(ms,gs,0).astype(np.float32); pts=np.zeros((h,w),bool); lvl=np.zeros((h,w),np.float32)
for y in range(h):
    for x in range(w):
        o=e[y,x]; n=1.0 if o>0.5 else 0.0; err=o-n
        if ms[y,x] and n: pts[y,x]=True
        if x+1<w: e[y,x+1]+=err*7/16
        if y+1<h:
            if x>0: e[y+1,x-1]+=err*3/16
            e[y+1,x]+=err*5/16
            if x+1<w: e[y+1,x+1]+=err/16
cnt=cv2.morphologyEx(ms.astype(np.uint8),cv2.MORPH_GRADIENT,np.ones((2,2),np.uint8))>0
pts|=cnt
rng=np.random.default_rng(8)
# rejilla 'serpentina': por filas alternando dirección
ox=(380-w*STEP)/2+14; oy=(420-h*STEP)/2+6
groups=36; rows=np.array_split(np.arange(h),groups); paths=[]; N=0
for gi,rr in enumerate(rows):
    d=[]
    for y in rr:
        xs_=np.where(pts[y])[0]
        if y%2: xs_=xs_[::-1]
        for x in xs_: d.append(f"M{ox+x*STEP:.0f} {oy+y*STEP:.0f}h0"); N+=1
    paths.append((gi,''.join(d)))
import json
ser=[]
for y in range(h):
    xs_=np.where(pts[y])[0]
    if y%2: xs_=xs_[::-1]
    ser+= [[int(x),int(y)] for x in xs_]
if len(sys.argv)>3: json.dump({'w':int(w),'h':int(h),'p':ser},open(sys.argv[3],'w'),separators=(',',':'))
dots=''.join(f'<path class="g" style="animation-delay:{0.25+gi*0.07:.2f}s" d="{d}"/>' for gi,d in paths)
# ---------- SYSTEM.INFO ----------
rows_info=[("Subject","Maycol Celi"),("Role","Software Engineering Student"),("Origin","Ecuador"),
("Education","ESPE · Ingeniería de Software"),("Status","Building + Testing + Learning"),
("ToolChain","VS Code · Claude Code · Git"),("Core.Lang","Java · C++ · Python · JS/TS"),
("Core.Mobile","Android (Java/XML) · Flutter"),("Core.AI","RAG · LangGraph · Ollama"),("Core.Backend","Node.js · Express · FastAPI"),
("Core.Database","PostgreSQL · SQL Server · Supabase"),("Core.QA","Jest · Playwright · SonarQube · ZAP"),
("Core.Data","Pentaho · Power BI · DWH"),("Grid.GitHub","xMaycol08"),("Grid.Web","xmaycol08.github.io")]
X0,X1=470,1160; y0=160; cw=7.8; info=''
for i,(k,v) in enumerate(rows_info):
    y=y0+i*23; dl=0.4+i*0.09
    x_a=X0+16+len(k)*cw+10; x_b=X1-16-len(v)*cw-10
    info+=f'''<g class="row" style="animation-delay:{dl:.2f}s"><text x="{X0+16}" y="{y}" class="k">{k}</text><line x1="{x_a:.0f}" y1="{y-4}" x2="{x_b:.0f}" y2="{y-4}" class="dot"/><text x="{X1-16}" y="{y}" class="v" text-anchor="end">{v}</text></g>'''
svg=f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="profile.sh --live — Maycol Celi, Software Engineering student at ESPE">
<style>
text{{font-family:{mono}}}
.k{{fill:#8b949e;font-size:13px}} .v{{fill:#e6edf3;font-size:13px}} .dot{{stroke:#30363d;stroke-width:1.2;stroke-dasharray:1 4}}
.h{{fill:{CY};font-size:12px;font-weight:700;letter-spacing:1px}} .s{{fill:#6e7681;font-size:10px}}
.g{{stroke:#ffd6e2;stroke-width:1.55;stroke-linecap:round;fill:none;opacity:0;animation:draw 12s linear infinite}}
@keyframes draw{{0%{{opacity:0}}4%{{opacity:.95}}80%{{opacity:.95}}88%{{opacity:0}}100%{{opacity:0}}}}
.row{{opacity:0;animation:fin .5s ease-out forwards}}
@keyframes fin{{from{{opacity:0;transform:translateX(6px)}}to{{opacity:1;transform:none}}}}
.live{{animation:bl 1.4s steps(1) infinite}} @keyframes bl{{50%{{opacity:.15}}}}
.scan{{animation:sc 4s linear infinite}} @keyframes sc{{from{{transform:translateY(0)}}to{{transform:translateY(400px)}}}}
</style>
<defs><linearGradient id="sg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{PINK}" stop-opacity="0"/><stop offset="1" stop-color="{PINK}" stop-opacity=".10"/></linearGradient>
<clipPath id="vm"><rect x="38" y="122" width="384" height="400" rx="6"/></clipPath></defs>
<rect x="1" y="1" width="{W-2}" height="{H-2}" rx="14" fill="#0d1117" stroke="#30363d" stroke-width="1.5"/>
<path d="M1 15a14 14 0 0 1 14-14h{W-30}a14 14 0 0 1 14 14v41H1z" fill="#161b22"/><line x1="1" y1="56" x2="{W-1}" y2="56" stroke="#30363d"/>
<circle cx="30" cy="28" r="6.5" fill="#ff5f57"/><circle cx="52" cy="28" r="6.5" fill="#febc2e"/><circle cx="74" cy="28" r="6.5" fill="#28c840"/>
<text x="{W/2}" y="33" text-anchor="middle" fill="#8b949e" font-size="13">profile.sh --live</text>
<!-- VISUAL.MAP -->
<rect x="24" y="76" width="412" height="464" rx="8" fill="#0b0f17" stroke="#30363d"/>
<text x="40" y="101" class="h">VISUAL.MAP</text><text x="420" y="101" text-anchor="end" class="s">{PW}×{PH} / 1-BIT</text>
<line x1="24" y1="112" x2="436" y2="112" stroke="#21262d"/>
<path d="M44 128v12M44 128h12M416 128v12M416 128h-12M44 514v-12M44 514h12M416 514v-12M416 514h-12" stroke="#6e7681" fill="none"/>
<g clip-path="url(#vm)"><g transform="translate(24,110)">{dots}</g><rect class="scan" x="38" y="80" width="384" height="42" fill="url(#sg)"/></g>
<text x="40" y="532" class="s">PTS {N} · FS/SERPENTINE</text><text x="420" y="532" text-anchor="end" class="s" fill="{PINK}">ESPE · EC</text>
<!-- SYSTEM.INFO -->
<rect x="{X0-14}" y="76" width="{X1-X0+28}" height="464" rx="8" fill="#0b0f17" stroke="#30363d"/>
<text x="{X0+2}" y="101" class="h">SYSTEM.INFO</text>
<circle class="live" cx="{X1-150}" cy="97" r="3.5" fill="#ff4d4f"/><text x="{X1-140}" y="101" class="s" fill="#ff4d4f" font-weight="700">LIVE</text>
<rect x="{X1-100}" y="85" width="100" height="22" rx="11" fill="#2a0f19" stroke="{PINK}" stroke-opacity=".5"/><text x="{X1-50}" y="100" text-anchor="middle" font-size="12" font-weight="700" fill="{PINK}">@xMaycol08</text>
<line x1="{X0-14}" y1="112" x2="{X1+14}" y2="112" stroke="#21262d"/>
{info}
<line x1="{X0-14}" y1="510" x2="{X1+14}" y2="510" stroke="#21262d"/>
<text x="{X0+2}" y="530" class="s" fill="#3fb950">● ALL SYSTEMS NOMINAL</text><text x="{X1}" y="530" text-anchor="end" class="s">UTC-5 · EC NODE</text>
</svg>'''
open(out,'w').write(svg); print('points',N,'bytes',len(svg))
