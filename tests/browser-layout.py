"""Check unbroken step labels and the hero photo reel across viewport sizes."""
from pathlib import Path
import os
os.chdir(Path(__file__).resolve().parents[1])
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from playwright.sync_api import sync_playwright
import threading
class Q(SimpleHTTPRequestHandler):
 def log_message(self,*a):pass
s=ThreadingHTTPServer(('127.0.0.1',0),Q);threading.Thread(target=s.serve_forever,daemon=True).start()
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',headless=True,args=['--no-sandbox'])
 for width in [320,375,390,430,600,768,900,1440]:
  page=b.new_page(viewport={'width':width,'height':950});errors=[];page.on('pageerror',lambda e:errors.append(str(e)));page.goto('http://127.0.0.1:'+str(s.server_port),wait_until='domcontentloaded');page.evaluate('document.fonts.ready')
  reel=page.locator('.hero-reel')
  assert reel.locator('.hero-reel-group').count() == 2
  assert reel.locator('img').count() == 6
  assert reel.locator('img').evaluate_all('images => Promise.all(images.map(image => image.decode())).then(() => images.every(image => image.naturalWidth > 0))')
  assert reel.evaluate('element => getComputedStyle(element).animationName') == 'hero-reel-scroll'
  start, halfway, end = reel.evaluate("""element => {
   const [animation] = element.getAnimations();
   const {duration, iterations} = animation.effect.getTiming();
   if (duration !== 30000 || iterations !== Infinity) throw Error('Expected a 30-second loop');
   const [original, duplicate] = element.querySelectorAll('.hero-reel-group');
   animation.pause();
   animation.currentTime = 0;
   const start = original.children[1].getBoundingClientRect().x;
   animation.currentTime = duration / 2;
   const halfway = original.children[1].getBoundingClientRect().x;
   animation.currentTime = duration - 1;
   const end = duplicate.children[1].getBoundingClientRect().x;
   animation.currentTime = 0;
   return [start, halfway, end];
  }""")
  assert halfway < start
  assert abs(start-end)<0.25, (start, end)
  frame=page.locator('.hero-photo').bounding_box()
  center_photo=reel.locator('img').nth(1).bounding_box()
  assert abs((frame['x']+frame['width']/2)-(center_photo['x']+center_photo['width']/2))<1, center_photo
  if width == 390:
   accents=page.locator('.hero-accents')
   assert accents.locator('img').count() == 2
   assert accents.locator('img').evaluate_all("images => images.map(image => image.getAttribute('src'))") == ['assets/hero-bath-closeup.webp','assets/hero-salon-evening.webp']
   assert accents.locator('img').evaluate_all('images => Promise.all(images.map(image => image.decode())).then(() => images.every(image => image.naturalWidth > 0))')
   assert accents.locator('img').first.evaluate('image => getComputedStyle(image).animationName') == 'hero-accent-in'
   toggle=page.get_by_role('button',name='写真の動きを一時停止')
   assert toggle.inner_text() == ''
   toggle.click()
   assert reel.evaluate('element => getComputedStyle(element).animationPlayState') == 'paused'
   assert accents.locator('img').first.evaluate('image => getComputedStyle(image).animationPlayState') == 'paused'
   page.get_by_role('button',name='写真の動きを再生').click()
   assert reel.evaluate('element => getComputedStyle(element).animationPlayState') == 'running'
   page.evaluate("window.scrollTo({top:200,behavior:'instant'})")
   page.wait_for_function("document.getElementById('hero-accents').style.getPropertyValue('--hero-scroll-offset') === '-14px'")
  for word in page.locator('.step-word').all():
   assert word.evaluate('(e)=>e.getBoundingClientRect().height<=parseFloat(getComputedStyle(e).lineHeight)+1')
   assert word.evaluate('(e)=>e.getBoundingClientRect().right<=e.closest("li").getBoundingClientRect().right-8')
  page.emulate_media(reduced_motion='reduce')
  assert reel.evaluate('element => getComputedStyle(element).animationName') == 'none'
  assert page.locator('.hero-accent').first.evaluate('image => getComputedStyle(image).animationName') == 'none'
  assert not page.locator('.hero-reel-toggle').is_visible()
  assert page.evaluate('document.documentElement.scrollWidth<=innerWidth');assert not errors
  if width in [320,390,1440]:
   page.locator('.hero-photo').screenshot(path=f'/tmp/biscuit-hero-reel-{width}.png');page.locator('.steps').screenshot(path=f'/tmp/biscuit-steps-fixed-{width}.png')
  print('PASS',width,'seamless hero photo reel, intact words and no clipping')
  page.close()
 b.close()
s.shutdown()
