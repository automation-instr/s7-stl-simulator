import subprocess, sys, shutil, re

ver = sys.argv[1] if len(sys.argv) > 1 else '1'
subprocess.check_call(['/usr/lib/node_modules/tsx/node_modules/esbuild/bin/esbuild', 'src/standalone.tsx', '--bundle', '--minify',
                       '--target=es2019', '--define:process.env.NODE_ENV="production"', '--outfile=/tmp/pwa/app.js', '--log-level=warning'])

css = open('src/style.css').read()
shutil.copyfile('/tmp/pwa/app.js', 'app.js')

# ---- password gate -------------------------------------------------------
# Only the PBKDF2 hash of the password is kept here, never the password itself.
GATE_KEY = 's7stl.unlock'
GATE_SALT = '3c378452e19aa072b951c1a959406b42'
GATE_ITER = 600000
GATE_HASH = 'e08ce3c2c39654e308d49f36e5af9c2834f94eba4124517b0d8d8db321a4924f'

app = f'''<!doctype html>
<html lang="en" dir="ltr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>S7-300 STL Simulator</title>
<meta name="theme-color" content="#0d1117">
<meta name="mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-status-bar-style" content="black-translucent">
<meta name="apple-mobile-web-app-title" content="S7 STL">
<link rel="manifest" href="manifest.webmanifest">
<link rel="icon" href="icons/icon-192.png">
<link rel="apple-touch-icon" href="icons/icon-192.png">
<style>{css}
.s7{{padding-top:max(10px,env(safe-area-inset-top));padding-bottom:max(40px,env(safe-area-inset-bottom));}}
body{{overscroll-behavior-y:contain;}}
</style>
</head>
<body><div id="root"></div>
<script>
(function(){{ if (sessionStorage.getItem('{GATE_KEY}') !== '1') {{ location.replace('./'); return; }}
var s = document.createElement('script'); s.src = 'app.js'; document.body.appendChild(s); }})();
</script>
</body></html>'''
open('app.html', 'w').write(app)

gate = f'''<!doctype html>
<html lang="en" dir="ltr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>S7-300 STL Simulator</title>
<meta name="theme-color" content="#0d1117">
<meta name="robots" content="noindex,nofollow">
<style>
:root{{color-scheme:dark}}
*{{box-sizing:border-box}}
body{{margin:0;min-height:100vh;display:flex;align-items:center;justify-content:center;background:#0b0f14;color:#e6edf3;
font:16px/1.45 system-ui,-apple-system,Segoe UI,Roboto,sans-serif;padding:24px;overscroll-behavior-y:contain}}
.card{{width:100%;max-width:380px;background:#111823;border:1px solid #223040;border-radius:14px;padding:26px 22px 22px;
box-shadow:0 18px 40px rgba(0,0,0,.45)}}
.badge{{width:38px;height:38px;border-radius:9px;background:#1f6feb;color:#fff;display:flex;align-items:center;justify-content:center;
font-weight:700;font-size:15px;margin-bottom:14px}}
h1{{font-size:19px;margin:0 0 4px;font-weight:650}}
.sub{{font-size:13px;color:#8b98a5;margin:0 0 22px}}
label{{display:block;font-size:12px;letter-spacing:.06em;text-transform:uppercase;color:#8b98a5;margin-bottom:8px}}
input{{width:100%;padding:14px 14px;font-size:17px;border-radius:10px;border:1px solid #2b3a4a;background:#0d141d;color:#e6edf3;
outline:none;-webkit-appearance:none;appearance:none}}
input:focus{{border-color:#1f6feb;box-shadow:0 0 0 3px rgba(31,111,235,.22)}}
button{{width:100%;margin-top:14px;padding:14px;font-size:16px;font-weight:600;border-radius:10px;border:0;background:#238636;color:#fff;
cursor:pointer;-webkit-appearance:none;appearance:none}}
button:active{{background:#1d702d}}
button[disabled]{{opacity:.6}}
.msg{{min-height:20px;margin-top:12px;font-size:14px;color:#ff8a80}}
.card.bad{{animation:sh .28s}}
@keyframes sh{{25%{{transform:translateX(-7px)}}75%{{transform:translateX(7px)}}}}
</style>
</head>
<body>
<form class="card" id="f" autocomplete="off">
  <div class="badge">S7</div>
  <h1>S7-300 Simulator (STL)</h1>
  <p class="sub">Siemens STEP 7 Classic. Enter the password to open the simulator.</p>
  <label for="p">Password</label>
  <input id="p" name="p" type="password" inputmode="text" autocapitalize="off" autocorrect="off" spellcheck="false" autofocus>
  <button id="b" type="submit">Unlock</button>
  <div class="msg" id="m" role="alert"></div>
</form>
<script>
(function(){{
  var KEY='{GATE_KEY}', SALT='{GATE_SALT}', ITER={GATE_ITER}, HASH='{GATE_HASH}';
  var f=document.getElementById('f'), p=document.getElementById('p'), b=document.getElementById('b'), m=document.getElementById('m');
  if (sessionStorage.getItem(KEY)==='1') {{ location.replace('./app.html'); return; }}
  function toBytes(h){{ var n=h.length>>1, a=new Uint8Array(n); for (var i=0;i<n;i++) a[i]=parseInt(h.substr(i*2,2),16); return a; }}
  function same(a,c){{ if (a.length!==c.length) return false; var d=0; for (var i=0;i<a.length;i++) d|=a[i]^c[i]; return d===0; }}
  function fail(t){{ m.textContent=t; f.classList.remove('bad'); void f.offsetWidth; f.classList.add('bad'); p.select(); }}
  f.addEventListener('submit', function(e){{
    e.preventDefault();
    var pw=p.value; if(!pw){{ fail('Enter the password.'); return; }}
    if(!(window.crypto && crypto.subtle && crypto.subtle.importKey && crypto.subtle.deriveBits)){{ m.textContent='This browser cannot check the password on this page.'; return; }}
    b.disabled=true; m.textContent='Checking\\u2026';
    var enc=new TextEncoder();
    crypto.subtle.importKey('raw', enc.encode(pw), 'PBKDF2', false, ['deriveBits']).then(function(k){{
      return crypto.subtle.deriveBits({{name:'PBKDF2', salt:toBytes(SALT), iterations:ITER, hash:'SHA-256'}}, k, 256);
    }}).then(function(bits){{
      if (same(new Uint8Array(bits), toBytes(HASH))) {{ try{{ sessionStorage.setItem(KEY,'1'); }}catch(_){{}} location.replace('./app.html'); }}
      else {{ b.disabled=false; fail('Wrong password.'); }}
    }}).catch(function(){{ b.disabled=false; m.textContent='Could not check the password. Try again.'; }});
  }});
}})();
</script>
</body></html>'''
open('index.html', 'w').write(gate)

sw = open('sw.js').read()
sw = re.sub(r"const V='[^']*'", "const V='s7stl-v" + ver + "'", sw)
open('sw.js', 'w').write(sw)
print('built v' + ver, 'gate', len(gate), 'app', len(app))
