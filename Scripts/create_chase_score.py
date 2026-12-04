"""Original quiet Hijaz-inspired oud/ney score; no external recordings."""
import math,wave,array,pathlib
rate=24000;duration=53.3333333333;n=int(rate*duration)
left=array.array('f',[0])*n;right=array.array('f',[0])*n
def note(start,midi,length,volume,pan=0,ney=False):
 f=440*2**((midi-69)/12);count=int(length*rate);offset=int(start*rate)
 for j in range(count):
  t=j/rate
  if ney:
   env=min(1,t/.6)*min(1,(length-t)/.8);phase=math.tau*f*t+.025*math.sin(math.tau*4.1*t)
   v=(math.sin(phase)+.16*math.sin(phase*2)+.035*math.sin(phase*3))*env*volume
  else:
   env=(1-math.exp(-t*110))*math.exp(-t*1.8);phase=math.tau*f*t
   v=(math.sin(phase)+.34*math.sin(phase*2)+.13*math.sin(phase*3)+.045*math.sin(phase*5))*env*volume
  k=(offset+j)%n;left[k]+=v*(1-pan)*.5;right[k]+=v*(1+pan)*.5
# Original 144 BPM Hijaz chase ostinato, low frame-drum pulse and tense drone.
beat=60/144
pattern=[50,57,62,63,66,63,57,54]
for step in range(256):
 start=step*beat/2
 note(start,pattern[step%8]+(12 if step%32>=24 else 0),.24,.065,(-.22 if step%2 else .22))
 if step%16==0:note(start,74 if step%32==0 else 75,2*beat,.022,-.15,True)
for hit in range(128):
 start=int(hit*beat*rate)
 for j in range(int(.18*rate)):
  t=j/rate;env=math.exp(-t*25)*(1-math.exp(-t*700));freq=64 if hit%4 in (0,2) else 105
  v=math.sin(math.tau*(freq*t+3*(1-math.exp(-t*28))))*env*(.065 if hit%4==0 else .035)
  k=(start+j)%n;left[k]+=v;right[k]+=v
for i in range(n):
 t=i/rate;v=(math.sin(math.tau*73.125*t)+.2*math.sin(math.tau*110.625*t))*.009*(.6+.4*math.sin(math.tau*t/(beat*4))**2);left[i]+=v;right[i]+=v
# Circular stereo room tails make the loop continuous.
a=array.array('f',left);b=array.array('f',right)
for delay,gain in [(.173,.2),(.319,.16),(.541,.12),(.787,.08)]:
 shift=int(delay*rate)
 for i in range(n):left[(i+shift)%n]+=b[i]*gain;right[(i+shift)%n]+=a[i]*gain
peak=max(max(abs(v) for v in left),max(abs(v) for v in right));pcm=array.array('h')
for a,b in zip(left,right):pcm.append(int(a/peak*.48*32767));pcm.append(int(b/peak*.48*32767))
p=pathlib.Path('E:/ArabianRunner/SourceAssets/Audio/DesertChaseSuspense.wav')
with wave.open(str(p),'wb') as w:w.setnchannels(2);w.setsampwidth(2);w.setframerate(rate);w.writeframes(pcm.tobytes())
print(str(p))

