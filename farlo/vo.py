"""Voiceover: Kokoro TTS. usage: vo.py model.onnx voices.bin"""
import sys, os, json, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
L=["You dream of getting away.",
"But planning it means forty tabs, ten group chats, and zero tickets.",
"Meet Farlo. Your whole trip, in one app.",
"Tell it where you want to go.",
"Get a day by day plan in seconds.",
"And share it with everyone who's coming.",
"Less planning. More going.",
"Farlo. Go far, go easy."]
k=Kokoro(sys.argv[1],sys.argv[2]); here=os.path.dirname(os.path.abspath(__file__)); d=[]
for i,t in enumerate(L):
    a,sr=k.create(t,voice="af_heart",speed=0.9,lang="en-us")
    n=np.where(np.abs(a)>0.01)[0]; a=a[max(0,n[0]-600):n[-1]+2400]
    sf.write(f"{here}/vo/{i+1}.wav",a,sr); d.append(round(len(a)/sr,2)); print(d[-1],t)
json.dump(d,open(f"{here}/vo/durations.json","w"))
