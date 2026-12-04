import math,random,wave,struct,pathlib
out=pathlib.Path('E:/ArabianRunner/SourceAssets/Audio');out.mkdir(exist_ok=True);rate=22050;duration=32;n=rate*duration;rng=random.Random(5232)
wind=[];low=0;slow=0
for i in range(n):
 t=i/rate;x=rng.uniform(-1,1);low+=.12*(x-low);slow+=.008*(x-slow);gust=.38+.12*math.sin(t*.31)+.07*math.sin(t*1.1);wind.append((low-slow)*gust)
fade=rate//2
for i in range(fade):
 f=i/fade;wind[n-fade+i]=wind[n-fade+i]*(1-f)+wind[i]*f
with wave.open(str(out/'DesertWind.wav'),'wb') as w:
 w.setnchannels(1);w.setsampwidth(2);w.setframerate(rate);w.writeframes(b''.join(struct.pack('<h',int(max(-1,min(1,v))*26000)) for v in wind))
birds=[[0.,0.] for _ in range(n)]
for start,pan in [(2.1,-.6),(8.5,.75),(15.8,-.3),(24.2,.5),(28.4,-.8)]:
 for note in range(3):
  base=int((start+note*.21)*rate);length=int(.16*rate);phase=0
  for j in range(length):
   t=j/rate;f=j/length;frequency=2450+1400*math.sin(f*math.pi)+180*math.sin(t*math.tau*32);phase+=math.tau*frequency/rate;v=math.sin(phase)*math.sin(math.pi*f)**2*.07
   if base+j<n:
    birds[base+j][0]+=v*(1-pan)*.5;birds[base+j][1]+=v*(1+pan)*.5
with wave.open(str(out/'DistantDesertBirds.wav'),'wb') as w:
 w.setnchannels(2);w.setsampwidth(2);w.setframerate(rate);w.writeframes(b''.join(struct.pack('<hh',int(a*30000),int(b*30000)) for a,b in birds))
print('Created original wind and distant bird ambience on E:')
