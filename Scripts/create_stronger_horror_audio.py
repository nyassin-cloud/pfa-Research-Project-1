import math,wave,array,random,pathlib
out=pathlib.Path('E:/ArabianRunner/SourceAssets/Audio');rate=24000
for name,duration,target in [('JinnBreath',12,.5),('JinnLunge',2.4,.65),('FearPulse',12,.65)]:
 rng=random.Random(743);vals=[];low=0;fast=0
 for i in range(int(rate*duration)):
  t=i/rate;noise=rng.uniform(-1,1);low=low*.94+noise*.06;fast=fast*.6+noise*.4
  if name=='JinnBreath':
   env=(.5-.5*math.cos(math.tau*t/3))**2;v=((fast-low)*.32+low*.65+math.sin(math.tau*48*t)*.08+math.sin(math.tau*97*t)*.035)*env*math.sin(math.pi*t/duration)**.3
  elif name=='JinnLunge':
   env=min(1,t/.1)*math.exp(-t*1.8);phase=math.tau*(64*t-4*t*t);v=(low*.65+(fast-low)*.12+math.sin(phase)*.17+math.sin(phase*2)*.065)*env
  else:
   v=0
   for offset,weight in [(0,1),(.19,.65)]:
    q=(t-offset)%.75
    if q<.16:v+=weight*math.sin(math.tau*(61*q-40*q*q))*math.exp(-q*32)*(1-math.exp(-q*500))
  vals.append(v)
 peak=max(abs(v) for v in vals);pcm=array.array('h',(int(v/peak*target*32767) for v in vals))
 with wave.open(str(out/(name+'.wav')),'wb') as w:w.setnchannels(1);w.setsampwidth(2);w.setframerate(rate);w.writeframes(pcm.tobytes())
print('Stronger creature mix and heartbeat authored')
