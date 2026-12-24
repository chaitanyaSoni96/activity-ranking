import sys,re
from pypdf import PdfReader
t=' '.join((p.extract_text() or '') for p in PdfReader(sys.argv[1]).pages).replace('\n',' ')
for m in list(re.finditer(sys.argv[2],t))[:int(sys.argv[3])]: print('*',t[max(0,m.start()-250):m.end()+300]);print()
