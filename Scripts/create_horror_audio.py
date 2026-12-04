import math,wave,array,random,pathlib
out=pathlib.Path('E:/ArabianRunner/SourceAssets/Audio');rate=24000
for name,duration in [('JinnBreath',12),('JinnLunge',2.4)]:
 rng=random.Random(743);pcm=array.array('h');low=0;last=0
 for i in range(int(rate*duration)):
  t=i/rate;noise=rng.uniform(-1,1);low=low*.94+noise*.06
  if name=='JinnBreath':
   env=(.5-.5*math.cos(math.tau*t/3))**2;fade=math.sin(math.pi*t/duration)**.5;v=(low*.7+math.sin(math.tau*48*t)*.055+math.sin(math.tau*97*t)*.03)*env*fade
  else:
   env=min(1,t/.15)*math.exp(-t*1.8);phase=math.tau*(64*t-4*t*t);v=(low*.65+math.sin(phase)*.13+math.sin(phase*2)*.04)*env
  pcm.append(int(max(-1,min(1,v))*.8*32767))
 with wave.open(str(out/(name+'.wav')),'wb') as w:w.setnchannels(1);w.setsampwidth(2);w.setframerate(rate);w.writeframes(pcm.tobytes())
print('Original jinn breathing and lunge authored')
