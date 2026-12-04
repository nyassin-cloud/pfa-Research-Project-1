import wave,math,random,struct,pathlib
out=pathlib.Path('E:/ArabianRunner/SourceAssets/Audio');rate=22050;rng=random.Random(831)
for name,duration in [('SandFootstep',.19),('StoneMechanism',.55),('DartRelease',.18),('PendulumCreak',.7)]:
 samples=[];low=0;phase=0
 for i in range(int(rate*duration)):
  t=i/rate;x=rng.uniform(-1,1);low+=.2*(x-low)
  if name=='SandFootstep':v=.65*low*math.exp(-t*24)+.18*math.sin(t*math.tau*68)*math.exp(-t*40)
  elif name=='StoneMechanism':v=(.3*low+.22*math.sin(t*math.tau*213)+.1*math.sin(t*math.tau*867))*math.exp(-t*10)+.3*low*math.exp(-((t-.23)/.035)**2)
  elif name=='DartRelease':phase+=math.tau*(2500-t*9000)/rate;v=(.4*x+.1*math.sin(phase))*math.sin(math.pi*t/duration)**2*math.exp(-t*15)
  else:phase+=math.tau*(170+40*math.sin(t*8))/rate;v=(.2*math.sin(phase)+.22*low)*math.sin(math.pi*t/duration)**2
  samples.append(max(-.95,min(.95,v)))
 with wave.open(str(out/(name+'.wav')),'wb') as w:w.setnchannels(1);w.setsampwidth(2);w.setframerate(rate);w.writeframes(b''.join(struct.pack('<h',int(v*30000)) for v in samples))
print('Created four original gameplay sound effects.')
