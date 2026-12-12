from PIL import Image, ImageDraw, ImageFont
from pathlib import Path
import textwrap, uuid
OUT=Path('data/postcards'); OUT.mkdir(parents=True,exist_ok=True)
def create_postcard(message, title='Для Риты ❤️'):
 im=Image.new('RGB',(1080,1350),(255,239,243)); d=ImageDraw.Draw(im)
 d.rounded_rectangle((55,55,1025,1295),radius=55,outline=(224,139,164),width=6)
 candidates=['assets/fonts/DejaVuSans.ttf','/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf']
 font_path=next((x for x in candidates if Path(x).exists()),None)
 title_font=ImageFont.truetype(font_path,58) if font_path else ImageFont.load_default()
 body_font=ImageFont.truetype(font_path,42) if font_path else ImageFont.load_default()
 d.text((540,250),title,font=title_font,fill=(139,54,86),anchor='mm')
 lines=[]
 for para in message.splitlines(): lines.extend(textwrap.wrap(para,34) or [''])
 y=470
 for line in lines[:12]: d.text((540,y),line,font=body_font,fill=(85,55,67),anchor='mm'); y+=70
 d.text((540,1120),'♡  ♡  ♡',font=title_font,fill=(196,91,126),anchor='mm')
 path=OUT/(uuid.uuid4().hex+'.png'); im.save(path); return str(path)
