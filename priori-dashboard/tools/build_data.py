import csv, sys, json, re, os, collections
master, enrol, out = sys.argv[1], sys.argv[2], sys.argv[3]
def rd(f):
    with open(f, encoding='cp1252', errors='replace', newline='') as fh:
        r=csv.reader(fh); h=next(r); return h, list(r)
def num(v):
    v=(v or '').strip().replace(',','').replace('%','')
    if v in ('','-','#VALUE!','#DIV/0!','#N/A'): return None
    try:
        f=float(v); return int(f) if f.is_integer() else round(f,3)
    except: return None
def txt(v):
    v=(v or '').strip(); return None if v in ('','#VALUE!','#N/A') else v

_, M = rd(master); _, E = rd(enrol)
def canon(col):
    c=collections.defaultdict(collections.Counter)
    for r in M: c[r[col].strip().lower()][r[col].strip()]+=1
    return {k:sorted(v.items(), key=lambda x:(x[0].isupper(), -x[1]))[0][0] for k,v in c.items()}
DIVC=canon(4)
E = {r[0].strip(): r for r in E}

ROMAN = ['I','II','III','IV-A','IV-B','V','VI','VII','VIII','IX','X','XI','XII']
def region(v):
    v=v.strip()
    if v.upper()=='MIMAROPA': v='Region IV-B'
    m=re.match(r'(?i)region\s+(.+)', v)
    if m: v='Region '+m.group(1).upper()
    return v
REG_ORDER=['NCR','CAR']+['Region '+x for x in ROMAN]+['NIR','CARAGA','BARMM']
TIERS={'Tier 1':1,'Tier 2':2,'Tier 3':3,'Tier 4':4,'Hold':0}
def tier(v):
    for k,c in TIERS.items():
        if v.startswith(k): return c
    return -1   # formula error in source -> "Under validation"
PKG=collections.OrderedDict()
def idx(lst, v):
    if v not in lst: lst[v]=len(lst)
    return lst[v]
levels, divs, munis, pkgs = {}, {}, {}, {}
regs={r:i for i,r in enumerate(REG_ORDER)}
GR=['K','G1','G2','G3','G4','G5','G6','SNED','G7','G8','G9','G10','G11','G12']

rows=[]; chunks=collections.defaultdict(dict); bad_geo=0
for r in M:
    sid=r[0].strip()
    lat=lon=None
    ll=r[8].replace(' ','').split(',')
    if len(ll)==2:
        a,b=num(ll[0]),num(ll[1])
        if a and b and 4<=a<=21.5 and 116<=b<=127.5: lat,lon=a,b
    if lat is None: bad_geo+=1
    rg=region(r[3]); 
    if rg not in regs: regs[rg]=len(regs)
    pk=txt(r[112]) or 'Under validation'
    t=tier(r[114])
    cl=[num(r[i]) or 0 for i in (13,14,15,16)]
    rows.append([int(sid) if sid.isdigit() else sid, r[1].strip(), lat, lon,
        idx(levels, txt(r[2]) or 'Unspecified'), regs[rg], idx(divs, DIVC[r[4].strip().lower()]), idx(munis, r[6].strip().upper()),
        t, idx(pkgs, pk if t!=-1 else 'Under validation'), num(r[111]) if t!=-1 else None,
        num(r[9]) or 0, num(r[18]), *cl, num(r[98]), 1 if r[20].strip()=='1' else 0])
    e=E.get(sid)
    d={
     'dist':txt(r[5]),'inc':txt(r[7]),
     'rooms':num(r[10]),'req':num(r[11]),'gross':num(r[12]),'net':num(r[18]),'res':txt(r[19]),
     'avg':num(r[21]),'stdr':txt(r[22]),'comp':txt(r[23]),'shift':num(r[26]),'shiftg':num(r[27]),
     'nsbi':num(r[29]),'condO':num(r[30]),'condU':num(r[31]),'maj':num(r[32]),'min':num(r[33]),'mk':num(r[34]),
     'gab':1 if r[35].strip()=='1' else 0,'pwr':num(r[37]),'wat':num(r[38]),'toil':num(r[39]),'toilR':num(r[40]),
     'haz':num(r[41]),'radar':num(r[42]),'evac':num(r[43]),'unrep':num(r[44]),
     'travel':num(r[49]),'trans':num(r[50]),'ip':num(r[53]),'mg':num(r[54]),'rhu':num(r[79]),
     'seats':num(r[81]),'seatdef':num(r[87]),'sned':num(r[66]),
     'pap':{k:num(r[i]) for k,i in [('NewCon',98),('Repair 2A',99),('Gabaldon 2B',100),('WATSAN/Elec 2C',101),('QRF',102),('LMS',103),('Electrification 5A',104),('WATSAN 5B',105),('Furniture',109)]},
     'co':txt(r[113]),
    }
    if e:
        d['g']={GR[i]:[num(e[2+i]) or 0, num(e[19+i]) or 0, txt(e[63+i])] for i in range(14) if (num(e[2+i]) or 0)>0}
    chunks[int(sid)%256 if sid.isdigit() else 'x'][sid]=d

inv=lambda m:[k for k,_ in sorted(m.items(), key=lambda x:x[1])]
meta={'levels':inv(levels),'regions':inv(regs),'divisions':inv(divs),'munis':inv(munis),'packages':inv(pkgs),
      'cols':['id','name','lat','lon','lvl','reg','div','muni','tier','pkg','score','enrol','net','cl23','cl24','cl25','cl26','newcon','noncl'],
      'source':'EFD PRIORI Master Plug-in (4_Master_PRIORI_PlugIn.csv) + Grade-Level Enrolment (2_GradeLevel_Enrolment_Classes.csv)'}
with open(os.path.join(out,'schools.js'),'w',encoding='utf-8') as f:
    f.write('window.PRIORI_META='+json.dumps(meta,separators=(',',':'))+';\nwindow.PRIORI_ROWS='+json.dumps(rows,separators=(',',':'),ensure_ascii=False)+';')
for k,v in chunks.items():
    with open(os.path.join(out,'detail',f'd{k}.js'),'w',encoding='utf-8') as f:
        f.write(f'window.__prioriChunk({json.dumps(k)},'+json.dumps(v,separators=(',',':'),ensure_ascii=False)+');')
print('schools',len(rows),'no-geo',bad_geo,'matched enrol',sum(1 for r in M if r[0].strip() in E))
print('regions',meta['regions']); print('pkgs',meta['packages'])
