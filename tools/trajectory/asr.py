from faster_whisper import WhisperModel
m=WhisperModel('small.en',device='cpu',compute_type='int8',cpu_threads=2)
s,_=m.transcribe(__import__('numpy').frombuffer(open('r16.wav','rb').read()[44:],'i2').astype('f4')/32768,word_timestamps=True,beam_size=5,condition_on_previous_text=False,vad_filter=False,initial_prompt='Apollo 11 lunar landing radio. Eagle, Houston. 750, coming down at 23. 540 feet, down at 15. Forward. Lights on. Contact light. Shutdown.')
for x in s:
    print(f'{x.words[0].start:6.1f}-{x.words[-1].end:6.1f} {x.avg_logprob:.2f} | '+' '.join(f'{w.word.strip()}@{w.start:.1f}' for w in x.words),flush=True)
