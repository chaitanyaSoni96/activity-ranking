import pypdf,re
r=pypdf.PdfReader('dl_pdf/t.pdf');print(len(r.pages))
T=[p.extract_text() or '' for p in r.pages]
open('dl_pdf/t.txt','w').write('\n\f'.join(T))
for i,t in enumerate(T):
    if re.search(r'offshore|onshore',t,re.I): print(i,len(re.findall(r'offshore|onshore',t,re.I)))
