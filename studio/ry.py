import asyncio,sys,subprocess,base64,json
from playwright.async_api import async_playwright
FPS=30;PAGE='file:///home/claude/hrp-media/studio/yt_frozen.html'
TL=json.load(open('/home/claude/yt/timeline.json'));DUR=TL[-1]['end']+2.2
mode=sys.argv[1]
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--allow-file-access-from-files'])
    pg=await b.new_page(viewport={'width':1920,'height':1080})
    pg.on('console',lambda m:print('CONSOLE',m.text)); pg.on('pageerror',lambda e:print('ERR',e))
    await pg.goto(PAGE);await pg.evaluate("Promise.all([...document.fonts].map(f=>f.load()))");await pg.wait_for_timeout(400)
    await pg.evaluate(f"setTL({json.dumps(TL)})")
    if mode=='stills':
      for t in sys.argv[2:]:
        d=await pg.evaluate(f"(draw({t}),document.getElementById('c').toDataURL('image/jpeg',.8))")
        open(f'/tmp/ys_{float(t):07.2f}.jpg','wb').write(base64.b64decode(d.split(',')[1]))
      return
    ff=subprocess.Popen(['ffmpeg','-v','error','-y','-f','image2pipe','-framerate',str(FPS),'-c:v','mjpeg','-i','-','-c:v','libx264','-preset','veryfast','-crf','18','-pix_fmt','yuv420p','/home/claude/yt/video_noaudio.mp4'],stdin=subprocess.PIPE)
    for i in range(int(FPS*DUR)):
      d=await pg.evaluate(f"(draw({i/FPS}),document.getElementById('c').toDataURL('image/jpeg',.93))")
      ff.stdin.write(base64.b64decode(d.split(',')[1]))
    ff.stdin.close();ff.wait();print('frames',int(FPS*DUR),'dur',DUR)
asyncio.run(main())
