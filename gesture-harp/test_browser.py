"""Local browser checks; requires Python playwright + chromium. Run from any directory."""
from pathlib import Path
import subprocess,sys,time,urllib.request
from playwright.sync_api import sync_playwright
root=Path(__file__).parent
embedded='--embedded' in sys.argv
server=subprocess.Popen([sys.executable,'-m','http.server','8769','--bind','127.0.0.1','--directory',str(root)],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
try:
 for _ in range(30):
  try:urllib.request.urlopen('http://127.0.0.1:8769/index.html').close();break
  except Exception:time.sleep(.1)
 with sync_playwright() as p:
  browser=p.chromium.launch(executable_path='/usr/bin/chromium',headless=True,args=['--no-sandbox','--autoplay-policy=no-user-gesture-required'])
  context=browser.new_context(viewport={'width':390,'height':844},has_touch=True,is_mobile=True,device_scale_factor=1)
  page=context.new_page();errors=[];page.on('pageerror',lambda e:errors.append(str(e)));
  if embedded:page.set_content((root/'index.html').read_text(),wait_until='domcontentloaded')
  else:page.goto('http://127.0.0.1:8769/index.html');page.evaluate('navigator.serviceWorker.ready')
  page.wait_for_timeout(200)
  assert page.locator('.root').count()==12 and page.locator('.string').count()==5
  assert page.locator('#instrument').input_value()=='guitar'
  assert page.evaluate('S.physicalGuitar && !("mutedSound" in S)')
  print('Default guitar and physical shapes: PASS')
  page.locator('#instrument').select_option('harp')
  assert page.locator('.string').count()==12
  assert page.evaluate('document.documentElement.scrollHeight<=innerHeight+1')
  results=page.evaluate('''()=>{let n=0;for(let root=0;root<12;root++)for(const q of Object.keys(Q)){const c={root,q},expected=pcs(c);for(const mode of ['open','close'])for(const oct of [-1,0,1]){const v=guitarVoicing(c,oct,mode);if(v.length!==5||v.some((x,i)=>!expected.includes(mod(x,12))||i&&x<=v[i-1])||expected.some(x=>!v.some(y=>mod(y,12)===x)))throw Error('guitar '+root+q+mode);n++}for(let range=2;range<=4;range++)for(const oct of [-1,0,1]){const v=harpVoicing(c,range,oct);if(v.length!==range*expected.length||v.some(x=>!expected.includes(mod(x,12))))throw Error('harp '+root+q);n++}}return n}''');print('Voicing cases:',results)
  # Actual ring geometry and outward/re-entry gesture, beginning off-center.
  def geometry():
   assert page.evaluate("""()=>{const p=$('roots').getBoundingClientRect(),g=rootGeometry;return [...padElements.values()].every(b=>{const r=b.getBoundingClientRect(),x=r.x+r.width/2,y=r.y+r.height/2;return Math.abs(r.width-r.height)<.1&&x-g.radius-g.margin>=p.left-.1&&x+g.radius+g.margin<=p.right+.1&&y-g.radius-g.margin>=p.top-.1&&y+g.radius+g.margin<=p.bottom+.1})}""")
  geometry()
  b=page.locator('.root[data-root="0"]').bounding_box();x=b['x']+b['width']/2;y=b['y']+b['height']/2
  radius=page.evaluate('rootGeometry.radius');ring=(radius+b['width']/2)/2
  page.mouse.move(x+6,y+3);page.mouse.down();assert page.evaluate("""()=>{const a=padElements.get(0).getBoundingClientRect(),b=$('wheel').querySelector('.core').getBoundingClientRect();return ['x','y','width','height'].every(k=>Math.abs(a[k]-b[k])<.1)}""")
  page.mouse.move(x-ring,y+ring*.18,steps=4);assert page.locator('#chord').inner_text()=='Cm7'
  page.mouse.move(x-radius-9,y,steps=4);assert page.evaluate('latestHeld().outside&&!latestHeld().returned');assert page.locator('#chord').inner_text()=='Cm7';assert page.evaluate("!$('wheel').classList.contains('alt')&&!$('wheel').classList.contains('outside')&&[...$('wheel').querySelectorAll('.sector')].map(e=>e.textContent).join(',')===MAPS.classic.direct.map(q=>Q[q].s||'maj').join(',')")
  page.mouse.move(x-radius+5,y,steps=4);assert page.locator('#chord').inner_text()=='Cm7♭5';assert page.evaluate('Math.hypot(latestHeld().dx,latestHeld().dy)>latestHeld().inner');page.mouse.up();assert page.locator('#chord').inner_text()=='Cm7♭5'
  # Both maps: alternate cannot activate merely by going back toward the core;
  # outside then annular re-entry activates it, including a direct fast jump.
  assert page.evaluate("""()=>{for(const mode of Object.keys(MAPS)){S.gesture=mode;const m=MAPS[mode];for(let root=0;root<12;root++)for(let i=0;i<m.direct.length;i++){const a=i*2*Math.PI/m.direct.length,inner=20,outer=60,g={root,x:100,y:100,inner,outer,sector:null,exitSector:null,outside:false,returned:false,q:'maj'},go=d=>gestureUpdate(g,100+d*Math.sin(a),100-d*Math.cos(a));if(go(40)!==m.direct[i]||go(0)!=='maj'||g.returned)return false;if(go(70)!==m.direct[i]||!g.outside||g.returned)return false;if(go(56)!==m.back[i]||!g.returned||g.outside)return false;if(go(40)!==m.back[i])return false}}S.gesture='classic';return true}""")
  assert page.evaluate("""()=>{for(const mode of Object.keys(MAPS)){S.gesture=mode;const m=MAPS[mode],g={root:0,x:100,y:100,inner:20,outer:60,sector:null,exitSector:null,outside:false,returned:false,q:'maj'},go=(i,d)=>{const a=i*2*Math.PI/m.direct.length;return gestureUpdate(g,100+d*Math.sin(a),100-d*Math.cos(a))};if(go(1,75)!==m.direct[1]||go(2,80)!==m.direct[2]||g.returned)return false;if(go(2,0)!=='maj'||g.returned||g.outside)return false;if(go(3,80)!==m.direct[3]||go(4,55)!==m.back[4]||!g.returned)return false}S.gesture='classic';return true}""")
  print('Concentric gesture, primary direction outside, alternate only on annular re-entry: PASS')
  assert page.evaluate("""()=>{let muted=0;for(let root=0;root<12;root++)for(const q of Object.keys(Q)){const c={root,q},shape=GUITAR_SHAPES[root+':'+q],expected=pcs(c);if(shape.length!==5||shape.some(([i,f],j)=>i<0||i>5||f< -1||f>15||j&&i<=shape[j-1][0]))return false;for(const oct of [-1,0,1]){const v=physicalGuitarVoicing(c,oct),notes=v.filter(n=>n!==null);if(v.some((n,j)=>n!==(shape[j][1]<0?null:GUITAR_TUNING[shape[j][0]]+shape[j][1]+12*oct))||mod(Math.min(...notes),12)!==root||notes.some(n=>!expected.includes(mod(n,12)))||expected.some(x=>!notes.some(n=>mod(n,12)===x)))return false}if(shape.some(([i,f])=>f<0))muted++}return muted>0}""")
  print('Physical guitar: 504 voicings, standard tuning, root bass and complete tones: PASS')
  page.locator('#sound').click();page.wait_for_timeout(500);assert page.evaluate('ctx.state')=='running';assert page.evaluate('sampleBuffers.size')>=10
  # swipe across full bed, crossing notes even in one pointer move
  r=page.locator('#bed').bounding_box();x=r['x']+r['width']/2;page.mouse.move(x,r['y']+r['height']-12);page.mouse.down();page.mouse.move(x,r['y']+12);page.mouse.up();assert page.evaluate('voices.size')>=14
  page.locator('#mute').click();page.wait_for_timeout(130);assert page.evaluate('voices.size')==0
  page.locator('#instrument').select_option('guitar');assert page.locator('.string').count()==5;page.wait_for_timeout(500);assert page.evaluate("[...sampleBuffers.keys()].filter(x=>x.startsWith('guitar:')).length")>=8
  page.evaluate("setChord(2,'maj')");assert page.locator('.muted-string').count()==1;assert page.evaluate('pitches[0]===null&&S.physicalGuitar')
  page.evaluate('damp()');page.wait_for_timeout(130)
  # Old saved preference must not enable percussion; muted slots create no voice.
  page.evaluate('S.mutedSound=true;hit(0)');assert page.evaluate('voices.size===0')
  page.evaluate('playSlot(null,.7,.5,"guitar")');assert page.evaluate('voices.size===0')
  page.evaluate('fullStrum()');page.wait_for_timeout(160);assert page.evaluate('voices.size===4 && [...voices].every(v=>v.midi!==null)')
  page.evaluate('damp();delete S.mutedSound;S.physicalGuitar=false;sync()');assert page.locator('.muted-string').count()==0;assert page.evaluate('pitches.every(Number.isFinite)');page.evaluate('S.physicalGuitar=true;sync()');assert page.locator('.muted-string').count()==1
  assert page.evaluate("[1,2,3,4,5].map(x=>strumInterval('guitar',x)).every((v,i,a)=>i===0||v<a[i-1])")
  page.locator('#strumSpeed').select_option('1');assert page.evaluate('S.strumSpeed===1');page.locator('#strum').click();assert page.evaluate('scheduled.size>=3');page.locator('#mute').click();assert page.evaluate('scheduled.size===0');page.locator('#strumSpeed').select_option('5');assert page.evaluate('S.strumSpeed===5');page.locator('#strumSpeed').select_option('3');print('Silent muted slots, optional virtual voicings, speed and strum button: PASS')
  page.locator('#settings').click();page.locator('.field select').first.select_option('cardinal');page.locator('#close').click();b=page.locator('.root[data-root="7"]').bounding_box();x=b['x']+b['width']/2;y=b['y']+b['height']/2;page.mouse.move(x,y);page.mouse.down();page.mouse.move(x,y-ring,steps=4);assert page.locator('#chord').inner_text()=='Gm';page.mouse.up();
  page.locator('#latch').click();b=page.locator('.root[data-root="2"]').bounding_box();x=b['x']+b['width']/2;y=b['y']+b['height']/2;page.mouse.move(x,y);page.mouse.down();assert page.locator('#chord').inner_text()=='D';page.mouse.up();assert page.locator('#chord').inner_text()=='Gm'
  page.locator('#latch').click();page.locator('#instrument').select_option('harp');
  # Independent simultaneous touch pointers using Chromium DevTools input events.
  client=context.new_cdp_session(page)
  b=page.locator('.root[data-root="5"]').bounding_box();r=page.locator('#bed').bounding_box();a={'x':b['x']+b['width']/2,'y':b['y']+b['height']/2,'id':1};z={'x':r['x']+r['width']/2,'y':r['y']+r['height']-12,'id':2}
  def touch(kind,pts):client.send('Input.dispatchTouchEvent',{'type':kind,'touchPoints':pts})
  touch('touchStart',[a]);touch('touchStart',[a,z]);assert page.evaluate('held.size===1&&strummers.size===1');a={**a,'y':a['y']-ring};z={**z,'y':r['y']+12};touch('touchMove',[a,z]);assert page.locator('#chord').inner_text()=='Fm';assert page.evaluate('voices.size')>=10;touch('touchEnd',[]);assert page.evaluate('held.size===0&&strummers.size===0');print('Two-finger chord + strum: PASS')
  page.screenshot(path='/mnt/data/gesture-harp-v1.2.2-preview.png');
  b=page.locator('.root[data-root="0"]').bounding_box();x=b['x']+b['width']/2;y=b['y']+b['height']/2;page.mouse.move(x,y);page.mouse.down();page.mouse.move(x,y-radius-8);page.mouse.move(x,y-radius+5);page.screenshot(path='/mnt/data/gesture-harp-v1.2.2-wheel.png');page.mouse.up();
  page.set_viewport_size({'width':844,'height':390});page.wait_for_timeout(100);assert page.locator('#bed').evaluate("el=>el.classList.contains('vertical')");assert page.evaluate('document.documentElement.scrollHeight<=innerHeight+1');geometry();page.screenshot(path='/mnt/data/gesture-harp-v1.2.2-landscape.png')
  for width,height in [(320,568),(360,640),(430,932),(568,320),(667,375),(1024,768),(768,1024)]:
   page.set_viewport_size({'width':width,'height':height});page.wait_for_timeout(70);geometry();assert page.evaluate('document.documentElement.scrollHeight<=innerHeight+1');assert page.evaluate("$('bed').clientWidth/$('stage').clientWidth<.33");page.evaluate("S.hand='left';sync()");geometry();page.evaluate("S.hand='right';sync()")
  print('Wheel margins and circular pads: PASS across 9 viewports, mirrored layout')
  # verify cached navigation and retained settings offline
  if not embedded:
   context.set_offline(True);page.reload();assert page.locator('.root').count()==12;assert page.evaluate('S.gesture')=='cardinal'
  assert not errors,errors
  print('PASS: pointer gestures, latch, swipe crossing, sample decoding, damping, layout; no JavaScript errors'+ ('; offline reload not tested' if embedded else '; offline reload passed'))
  browser.close()
finally:server.terminate();server.wait()
