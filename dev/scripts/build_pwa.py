import hashlib, shutil, os
DEV=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); ROOT=os.path.dirname(DEV)
d=open(os.path.join(DEV,'holidays.json')).read(); t=open(os.path.join(DEV,'app_template.html')).read()
html=t.replace('__DATA__',d)
head='''<link rel="manifest" href="manifest.webmanifest">
<meta name="theme-color" content="#0b0d14">
<link rel="icon" href="icon-192.png">
<link rel="apple-touch-icon" href="apple-touch-icon.png">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-status-bar-style" content="black-translucent">
<meta name="apple-mobile-web-app-title" content="Priorité ROA">
</head>'''
assert html.count('</head>')==1
html=html.replace('</head>',head)
reg='''<script>
if('serviceWorker' in navigator && (location.protocol==='https:'||location.hostname==='localhost')){
  navigator.serviceWorker.register('sw.js').then(r=>{
    r.addEventListener('updatefound',()=>{const w=r.installing;w&&w.addEventListener('statechange',()=>{
      if(w.state==='installed'&&navigator.serviceWorker.controller){const b=document.createElement('button');
        b.textContent='Nouvelle version disponible · toucher pour recharger';
        b.style.cssText='position:fixed;left:50%;bottom:18px;transform:translateX(-50%);z-index:99;background:#8b7cff;color:#fff;border:0;border-radius:12px;padding:12px 16px;font:600 14px Inter,system-ui,sans-serif;box-shadow:0 6px 20px #0008';
        b.onclick=()=>location.reload();document.body.appendChild(b)}})})
  }).catch(()=>{});
}
</script>
</body>'''
assert html.count('</body>')==1
html=html.replace('</body>',reg)
open(os.path.join(ROOT,'index.html'),'w').write(html)
v=hashlib.sha1(html.encode()).hexdigest()[:10]
open(os.path.join(ROOT,'sw.js'),'w').write(open(os.path.join(DEV,'pwa','sw.js.tpl')).read().replace('__VERSION__',v))
shutil.copy(os.path.join(DEV,'pwa','manifest.webmanifest'),ROOT)
print('version',v)
