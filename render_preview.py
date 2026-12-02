"""Render the checked-in CLI result as a shareable PNG; requires Pillow."""
import json
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont

report=json.loads(Path('demo-result.json').read_text())
assert report['status']=='FAIL' and len(report['new_retry_debt'])==2
i=Image.new('RGB',(1200,675),'#101921')
d=ImageDraw.Draw(i)
fonts=Path('/usr/share/fonts/truetype/dejavu')
def text(x,y,s,n,c='#f5f6f3',font='Sans'):
 f=ImageFont.truetype(str(fonts/('DejaVu'+font+'.ttf')),n)
 d.text((x,y),s,fill=c,font=f,anchor='lt')
text(54,44,'MOBILE VERIFICATION  /  SYNTHETIC CI RUN',20,'#addcc8','SansMono-Bold')
text(51,98,'Retry Debt Gate',61,font='Sans-Bold')
text(54,171,'Every run went green. The release still failed.',30,'#cfdbdf')
for x,title,val,ink in [(54,'MATCHED RUNS',str(report['matched_comparable']),'#ebf6ee'),(425,'NEW RETRY DEBT',str(len(report['new_retry_debt'])),'#ead6a7'),(796,'BUDGET',str(report['budget']),'#ebf6ee')]:
 d.rounded_rectangle((x,235,x+350,397),17,fill='#1e2b31',outline='#526867',width=2)
 text(x+18,261,title,19,'#bbd0cb','SansMono-Bold')
 text(x+18,302,val,62,ink,'Sans-Bold')
d.rounded_rectangle((54,428,1146,575),17,fill='#3a2a2b',outline='#805a58',width=2)
text(79,453,'FAIL  /  CHECKOUT NEEDS NEW RETRIES',25,'#ffc1b9','SansMono-Bold')
text(80,506,'iOS · iPhone 16    +    Android · Pixel 9',30,font='Sans-Bold')
text(55,619,'OFFLINE PROTOTYPE INSPIRED BY REVYL  /  NO LIVE REVYL DATA',17,'#addcc8','SansMono')
i.save('demo.png',optimize=True)
