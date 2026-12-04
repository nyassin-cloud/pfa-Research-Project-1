"""Original quiet Hijaz-inspired oud/ney score; no external recordings."""
import math,wave,array,pathlib
rate=24000;duration=64;n=rate*duration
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
# D Hijaz: D Eb F# G A Bb C. Sparse phrases, no sharp percussion.
for start,midi,length in [(1,50,3),(4,57,2),(6.5,55,3),(10,54,3),(14,51,4),(20,50,4),(24,62,3),(27,63,2),(29,66,3),(33,65,3),(38,63,4),(44,62,4),(51,57,4),(56,54,5)]:note(start,midi,length,.12,math.sin(start)*.25)
for start,midi,length in [(8,62,7),(23,63,6),(36,66,6),(48,63,7),(58,62,6)]:note(start,midi,length,.026,-.2,True)
for i in range(n):
 t=i/rate;v=(math.sin(math.tau*73.41619198*t)+.28*math.sin(math.tau*110*t))*.008*(.8+.2*math.sin(math.tau*t/32));left[i]+=v;right[i]+=v
# Circular stereo room tails make the loop continuous.
a=array.array('f',left);b=array.array('f',right)
for delay,gain in [(.173,.2),(.319,.16),(.541,.12),(.787,.08)]:
 shift=int(delay*rate)
 for i in range(n):left[(i+shift)%n]+=b[i]*gain;right[(i+shift)%n]+=a[i]*gain
peak=max(max(abs(v) for v in left),max(abs(v) for v in right));pcm=array.array('h')
for a,b in zip(left,right):pcm.append(int(a/peak*.32*32767));pcm.append(int(b/peak*.32*32767))
p=pathlib.Path('E:/ArabianRunner/SourceAssets/Audio/EerieDesertScore.wav')
with wave.open(str(p),'wb') as w:w.setnchannels(2);w.setsampwidth(2);w.setframerate(rate);w.writeframes(pcm.tobytes())
print(str(p))
