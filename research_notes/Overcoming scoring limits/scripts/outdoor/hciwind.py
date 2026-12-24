import re,html
h=open('outdoor-bands/dl/hci.html',errors='ignore').read()
for t in re.findall(r'<table.*?</table>',h,flags=re.S):
    x=re.sub(r'\s+',' ',html.unescape(re.sub(r'<[^>]+>','|',t)));x=re.sub(r'(\| ?)+','|',x)
    if re.search('wind|Wind',x): print(x[:3000]);print('---')
