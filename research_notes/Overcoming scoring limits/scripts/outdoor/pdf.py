import sys,re
from pypdf import PdfReader
t='\n'.join(p.extract_text() or '' for p in PdfReader(sys.argv[1]).pages)
L=t.split('\n')
for i,l in enumerate(L):
    if re.search(sys.argv[2],l,re.I): print(i,l[:260])
