"""Smartphone checks: phrase line breaks, single-line labels, and the floating LINE button."""
from pathlib import Path
import os
os.chdir(Path(__file__).resolve().parents[1])
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from playwright.sync_api import sync_playwright
import threading
class Q(SimpleHTTPRequestHandler):
 def log_message(self,*a):pass
s=ThreadingHTTPServer(('127.0.0.1',0),Q);threading.Thread(target=s.serve_forever,daemon=True).start()
one_line='(e)=>{const r=document.createRange();r.selectNodeContents(e);const tops=new Set([...r.getClientRects()].map(x=>Math.round(x.top)));return tops.size===1}'
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',headless=True,args=['--no-sandbox'])
 for width in [320,360,375,390,414,430]:
  page=b.new_page(viewport={'width':width,'height':780});errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
  page.goto('http://127.0.0.1:'+str(s.server_port),wait_until='load');page.evaluate('document.fonts.ready');page.wait_for_timeout(300)
  assert page.locator('.lead wbr').count()>0,'phrase breaks were not applied'
  assert page.evaluate("document.body.innerText.indexOf('\\u200b')<0")
  if width>=360:
   for el in page.locator('.room h4').all():assert el.evaluate(one_line),(width,el.inner_text())
  for el in page.locator('.foot td:first-child').all():
   assert el.evaluate(one_line),(width,el.inner_text())
  fab=page.locator('.line-float')
  assert not fab.is_visible(),'floating button should hide while the hero LINE button is on screen'
  page.evaluate("scrollTo(0,document.querySelector('#price').offsetTop+400)");page.wait_for_timeout(400)
  assert fab.is_visible(),'floating button should appear after the hero'
  page.evaluate("document.querySelector('.reserve').scrollIntoView({block:'center',behavior:'instant'})");page.wait_for_timeout(400)
  assert not fab.is_visible(),'floating button should hide next to the reservation buttons'
  page.locator('.menu-btn').scroll_into_view_if_needed();box=page.locator('.menu-btn').bounding_box();assert box['width']>=44 and box['height']>=44,box
  assert page.evaluate('document.documentElement.scrollWidth<=innerWidth');assert not errors,errors
  print('PASS',width,'phrase breaks, single-line labels, floating button, tap target, no overflow')
  page.close()
 b.close()
s.shutdown()
