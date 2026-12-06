"""Original Countryballs rendering module. 720x1280, 30 fps; eSpeak Turkish offline."""
import argparse,json,math,pathlib,subprocess,tempfile,wave
from PIL import Image,ImageDraw,ImageFont
W,H,FPS=720,1280,30
FONT='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
C={'TR':('#df2338','#ffffff'),'FR':('#244aae','#ffffff','#e83d48'),'DE':('#181c21','#e23c40','#ffc84b'),'IT':('#159c65','#ffffff','#dc3948'),'JP':('#ffffff','#e32e48'),'PL':('#ffffff','#e63859'),'UA':('#2479d7','#ffdf57'),'NL':('#cf3041','#ffffff','#2959ac'),'ID':('#e23447','#ffffff'),'AT':('#dc344a','#ffffff','#dc344a')}
def font(n):return ImageFont.truetype(FONT,int(n))
def run(*args):subprocess.run([str(a) for a in args],check=True)
def center(d,txt,x,y,n,color='#ffffff',maxw=620):
 f=font(n);lines=[];line=''
 for word in txt.split():
  test=(line+' '+word).strip()
  if line and f.getlength(test)>maxw:lines.append(line);line=word
  else:line=test
 lines.append(line)
 for i,l in enumerate(lines):d.text((x,y+(i-(len(lines)-1)/2)*n*1.22),l,font=f,fill=color,anchor='mm')
def star(x,y,r):return [(x+math.cos(-math.pi/2+i*math.pi/5)*r*(1 if i%2==0 else .39),y+math.sin(-math.pi/2+i*math.pi/5)*r*(1 if i%2==0 else .39)) for i in range(10)]
def ball(code,r,blink):
 s=int(r*2+10);q=s/2;r=int(r)-2;im=Image.new('RGBA',(s,s));d=ImageDraw.Draw(im);cs=C[code];d.rectangle((0,0,s,s),fill=cs[0]);mask=Image.new('L',(s,s));ImageDraw.Draw(mask).ellipse((q-r,q-r,q+r,q+r),fill=255)
 if code=='TR':
  d.ellipse((q-r*.70,q-r*.48,q+r*.10,q+r*.32),fill='white');d.ellipse((q-r*.46,q-r*.42,q+r*.15,q+r*.19),fill=cs[0]);d.polygon(star(q+r*.23,q-r*.10,r*.19),fill='white')
 elif code=='JP':d.ellipse((q-r*.36,q-r*.36,q+r*.36,q+r*.36),fill=cs[1])
 elif code in ('FR','IT'):
  for i,c in enumerate(cs):d.rectangle((s*i/3,0,s*(i+1)/3,s),fill=c)
 else:
  for i,c in enumerate(cs):d.rectangle((0,s*i/len(cs),s,(i+1)*s/len(cs)),fill=c)
 im.putalpha(mask);d=ImageDraw.Draw(im);d.arc((q-r+5,q-r+5,q+r-5,q+r-5),10,155,fill='#672f35' if code=='TR' else '#52626c',width=max(3,r//12));d.arc((q-r+6,q-r+6,q+r-6,q+r-6),195,275,fill='#f7b2b9' if code=='TR' else '#dae8e8',width=max(3,r//18));d.ellipse((q-r,q-r,q+r,q+r),outline='#132832',width=max(4,r//20))
 for dx in (-.29,.29):
  x=q+dx*r;y=q+.22*r;ew=r*.19;eh=r*(.03 if blink else .21);d.ellipse((x-ew,y-eh,x+ew,y+eh),fill='white',outline='#142832',width=max(2,r//30))
  if not blink:d.ellipse((x+ew*.12,y-eh*.12,x+ew*.50,y+eh*.40),fill='#132832')
 return im
def base(s,idx,n):
 im=Image.new('RGB',(W,H));d=ImageDraw.Draw(im)
 for y in range(H):
  a=y/H;d.line((0,y,W,y),fill=(int(24-9*a),int(75-37*a),int(90-39*a)))
 for x in range(0,W,72):d.line((x,235,x,925),fill='#315565')
 for y in range(255,925,72):d.line((0,y,W,y),fill='#315565')
 if s['map']=='strait':
  left=[(-10,265),(300,265),(336,335),(292,425),(339,520),(308,590),(350,680),(277,780),(293,900),(-10,900)]
  right=[(365,265),(730,265),(730,900),(359,900),(342,790),(411,690),(368,590),(408,520),(353,425),(403,335)]
  for p,c in ((left,'#a6b987'),(right,'#c4c59b')):d.polygon(p,fill=c,outline='#30483c',width=5)
  if s.get('bridge'):
   for y in (475,690):
    d.line((285,y,425,y+5),fill='#263d46',width=17);d.line((285,y-4,425,y+1),fill='#f4d4a6',width=6)
    for x in (305,405):d.line((x,y-39,x,y+15),fill='#f4dfc6',width=5)
 else:
  for x,y,r in ((145,460,130),(530,580,150),(190,805,90)):
   p=[(x+math.cos(i*math.tau/9)*r*(.8+.17*math.sin(i*6.1)),y+math.sin(i*math.tau/9)*r) for i in range(9)];d.polygon(p,fill='#a9b991',outline='#30483c',width=5)
 d.rounded_rectangle((30,45,W-30,105),radius=28,fill='#0c2d3d');d.ellipse((48,63,70,85),fill='#f5cb64');d.text((86,75),'COUNTRYBALLS  /  TÜRKÇE',font=font(20),anchor='lm',fill='#f5f3e9');d.text((W-50,75),f'{idx+1:02}/{n:02}',font=font(20),anchor='rm',fill='#f5cb64');center(d,s['heading'],W/2,178,43)
 for label in s.get('labels',[]):
  x,y=W*label['x'],H*label['y'];tw=font(20).getlength(label['text'])+24;d.rounded_rectangle((x-tw/2,y-18,x+tw/2,y+18),radius=12,fill='#29463f');center(d,label['text'],x,y,20)
 d.rounded_rectangle((35,936,W-35,1107),radius=24,fill='#0c2d3d',outline='#496c72',width=2);center(d,s['caption'],W/2,1020,35,'#fff5df',W-135);center(d,'ŞEMATİK HARİTA  •  ÖZGÜN ANİMASYON',W/2,1145,17,'#b2cdd0');d.rounded_rectangle((47,1184,W-47,1193),radius=4,fill='#395d68');return im
def draw(bg,s,balls,t,idx,n,duration):
 im=bg.copy();d=ImageDraw.Draw(im)
 if s.get('arrow'):
  y=820;x=230;end=x+min(1,t/1.1)*240;d.line((x,y,end,y),fill='#ffe183',width=12);d.polygon([(end,y-15),(end+23,y),(end,y+15)],fill='#ffe183')
 for i,b in enumerate(s['balls']):
  r=W*b.get('size',.19);x=W*b['x'];ease=1-(1-min(1,t/.6))**3;y=H*b['y']+math.sin(t*3.5+i*1.4)*r*.045+(1-ease)*90
  d.ellipse((x-r*.8,y+r*.82,x+r*.8,y+r*1.04),fill='#46644e');tile=balls[i][int((t+i*1.3)%3.7>3.57)];im.paste(tile,(int(x-tile.width/2),int(y-tile.height/2)),tile)
 d.rounded_rectangle((47,1184,47+(W-94)*(idx+min(1,t/duration))/n,1193),radius=4,fill='#f5cb64');return im
def render(ep,output):
 output=pathlib.Path(output).resolve();output.parent.mkdir(parents=True,exist_ok=True)
 assert 2<=len(ep['scenes'])<=8
 with tempfile.TemporaryDirectory() as tmp:
  tmp=pathlib.Path(tmp);clips=[];n=len(ep['scenes'])
  for i,s in enumerate(ep['scenes']):
   wav=tmp/f'{i}.wav';run('espeak','-v','tr','-s','158','-w',wav,s['speech'])
   with wave.open(str(wav)) as w:duration=w.getnframes()/w.getframerate()+.35
   frames=math.ceil(duration*FPS);duration=frames/FPS;clip=tmp/f'{i}.mp4';bg=base(s,i,n);balls=[[ball(b['flag'],W*b.get('size',.19),blink) for blink in (False,True)] for b in s['balls']]
   p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-i',str(wav),'-af','apad','-t',str(duration),'-c:v','libx264','-threads','2','-preset','veryfast','-crf','21','-pix_fmt','yuv420p','-c:a','aac','-b:a','96k',str(clip)],stdin=subprocess.PIPE)
   try:
    for j in range(frames):p.stdin.write(draw(bg,s,balls,j/FPS,i,n,duration).tobytes())
   finally:p.stdin.close()
   if p.wait()!=0:raise RuntimeError('FFmpeg render failed')
   clips.append(clip)
   if i==0:draw(bg,s,balls,1,i,n,duration).save(output.with_suffix('.jpg'),quality=94)
  lst=tmp/'list.txt';lst.write_text(''.join(f"file '{c}'\n" for c in clips));run('ffmpeg','-y','-f','concat','-safe','0','-i',lst,'-c','copy','-movflags','+faststart',output)
 output.with_suffix('.json').write_text(json.dumps(ep,ensure_ascii=False,indent=2),encoding='utf8')
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('episode',type=pathlib.Path);p.add_argument('--output',default='output/countryballs.mp4');a=p.parse_args();render(json.loads(a.episode.read_text(encoding='utf8')),a.output)
