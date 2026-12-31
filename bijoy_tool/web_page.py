# -*- coding: utf-8 -*-
"""The browser interface (single page).  __TOKEN__ is replaced by the server on every start."""
PAGE = r"""<!doctype html><html lang="bn"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>অক্ষরসেতু • বিজয় ⇄ ইউনিকোড</title>
<style>
:root{--bg:#f3f7f7;--card:#fff;--ink:#1b2b34;--mut:#667985;--acc:#0e7c86;--accd:#0a5f67;--ok:#1e7f4f;--err:#b3261e;--bd:#d3dedf;--tab:#e2ebec;--inp:#fbfdfd;--h1:#0a5a63;--h2:#17a1ae;--hs:#d3f1f4;--drop:#f2fafa}
[data-theme=dark]{--bg:#10171b;--card:#182227;--ink:#e5eef0;--mut:#8fa3ab;--acc:#2bb3c0;--accd:#1f8f9a;--ok:#4cc38a;--err:#f2766e;--bd:#2b3a41;--tab:#1e2a30;--inp:#131c20;--h1:#0a3a41;--h2:#0f6a75;--hs:#bfe3e8;--drop:#141d21}
*{box-sizing:border-box}html,body{height:100%}
body{margin:0;background:var(--bg);color:var(--ink);font-family:"Nirmala UI","Kalpurush","Noto Sans Bengali","Vrinda","Segoe UI",sans-serif;font-size:16px;display:flex;flex-direction:column;min-height:100vh}
header{background:linear-gradient(110deg,var(--h1),var(--h2));color:#fff;padding:18px 26px;display:flex;align-items:center;gap:16px}
header .hl{flex:1;min-width:0}header h1{margin:0;font-size:30px;letter-spacing:.3px}header p{margin:6px 0 0;color:var(--hs);font-size:14.5px}
.ghost{background:rgba(255,255,255,.16);color:#fff;border:0;border-radius:999px;padding:7px 15px;font:inherit;font-size:14px;cursor:pointer;white-space:nowrap}.ghost:hover{background:rgba(255,255,255,.3)}
main{flex:1;width:100%;max-width:1200px;margin:16px auto 8px;padding:0 18px}
.bar{display:flex;align-items:center;gap:12px;flex-wrap:wrap}.lbl{color:var(--mut);font-weight:700}
.seg{display:inline-flex;background:var(--tab);border-radius:12px;padding:4px;gap:4px}
.seg button{border:0;background:transparent;padding:9px 16px;border-radius:9px;font:inherit;font-weight:700;color:var(--ink);cursor:pointer}.seg button.on{background:var(--acc);color:#fff}
.tabs{display:flex;gap:6px;margin:14px 0 0;flex-wrap:wrap}.tabs button{border:0;background:var(--tab);padding:11px 20px;border-radius:12px 12px 0 0;font:inherit;font-weight:700;color:var(--mut);cursor:pointer}.tabs button.on{background:var(--card);color:var(--acc)}
.panel{display:none;background:var(--card);border-radius:0 14px 14px 14px;padding:20px;box-shadow:0 2px 10px rgba(20,60,70,.08)}.panel.on{display:block}
.grid{display:grid;grid-template-columns:1fr 1fr;gap:16px}@media(max-width:820px){.grid{grid-template-columns:1fr}}
label.h{display:block;font-weight:700;margin:0 0 6px}
textarea{width:100%;height:330px;border:1px solid var(--bd);border-radius:10px;padding:12px;font:inherit;font-size:17px;line-height:1.7;resize:vertical;background:var(--inp);color:var(--ink)}
textarea.bijoy{font-family:SutonnyMJ,Consolas,monospace}
.row{display:flex;flex-wrap:wrap;gap:10px;align-items:center;margin-top:12px}
button.btn{border:0;background:var(--tab);color:var(--ink);padding:10px 20px;border-radius:10px;font:inherit;cursor:pointer}button.btn:hover{filter:brightness(.95)}
button.acc{background:var(--acc);color:#fff;font-weight:700}button.acc:hover{background:var(--accd);filter:none}button:disabled{opacity:.55;cursor:default}
input[type=text],select{flex:1;min-width:240px;border:1px solid var(--bd);border-radius:10px;padding:10px;font:inherit;background:var(--inp);color:var(--ink)}
input[type=checkbox],input[type=radio]{accent-color:var(--acc)}
.note{color:var(--mut);font-size:14px;margin-top:10px}
.log{margin-top:12px;background:var(--inp);border:1px solid var(--bd);border-radius:10px;padding:12px;min-height:90px;max-height:300px;overflow:auto;white-space:pre-wrap;font-size:14px}
.ok{color:var(--ok);font-weight:700}.bad{color:var(--err);font-weight:700}
progress{width:100%;height:10px;margin-top:12px;accent-color:var(--acc)}
h3.s{margin:20px 0 6px;color:var(--acc);font-size:16px}
.fieldrow{display:flex;gap:10px;align-items:center;margin:8px 0;flex-wrap:wrap}.fieldrow>span{min-width:230px}
footer{background:var(--tab);color:var(--mut);font-size:13px;padding:7px 20px;display:flex;justify-content:space-between;gap:12px}
#credit{white-space:nowrap}
.modal{position:fixed;inset:0;background:rgba(0,0,0,.45);display:flex;align-items:flex-start;justify-content:flex-end;padding:64px 22px;z-index:9}
.modal[hidden]{display:none}
.card{background:var(--card);color:var(--ink);border-radius:14px;box-shadow:0 10px 40px rgba(0,0,0,.35);width:min(380px,100%);padding:20px 22px;max-height:calc(100vh - 100px);overflow:auto}
.card h2{margin:0;font-size:22px;color:var(--acc)}.card .sub{color:var(--mut);font-size:13px;margin:2px 0 10px}
.card p{margin:8px 0;line-height:1.7;font-size:14.5px}.card .who{font-weight:700}.card ul{padding-left:0;list-style:none;margin:8px 0}.card li{margin:4px 0;font-size:14.5px}.card li b{color:var(--mut);font-weight:600}
.card img{width:72px;height:72px;border-radius:50%;object-fit:cover;float:right;margin:0 0 8px 12px}.card a{color:var(--acc)}
.card .msg{font-style:italic;color:var(--mut);border-top:1px solid var(--bd);padding-top:8px;margin-top:10px}
.card .acts{display:flex;gap:8px;justify-content:space-between;margin-top:12px;flex-wrap:wrap}
</style></head><body>
<header><div class="hl"><h1 id="appname">অক্ষরসেতু</h1><p id="sub"></p></div><button class="ghost" id="aboutBtn" title="পরিচিতি">ⓘ পরিচিতি</button></header>
<main>
 <div class="bar"><span class="lbl">দিক</span><div class="seg" id="dir"><button data-d="b2u" class="on">বিজয় → ইউনিকোড</button><button data-d="u2b">ইউনিকোড → বিজয়</button></div><button class="btn" id="swap">⇄ উল্টে দিন</button></div>
 <div class="tabs" id="tabs"><button data-t="t" class="on">✎ টেক্সট</button><button data-t="f">📄 একটি ফাইল</button><button data-t="d">📁 ফোল্ডার</button><button data-t="s">⚙ সেটিংস</button></div>
 <section class="panel on" id="p-t">
  <div class="grid"><div><label class="h" id="l1"></label><textarea id="inp" spellcheck="false"></textarea></div><div><label class="h" id="l2"></label><textarea id="out" readonly></textarea></div></div>
  <div class="row"><button class="btn acc" id="go">রূপান্তর করুন</button><button class="btn" id="paste">পেস্ট</button><button class="btn" id="copy">ফলাফল কপি</button><button class="btn" id="clr">মুছুন</button><label><input type="checkbox" id="auto" checked> লেখার সাথে সাথে রূপান্তর</label></div>
  <div class="note" id="tn"></div>
 </section>
 <section class="panel" id="p-f">
  <div class="row" style="margin-top:0"><input type="text" id="fpath" placeholder="ফাইলের পথ (.docx বা .txt) — অথবা 'বাছাই…' চাপুন"><button class="btn" id="fpick">বাছাই…</button></div>
  <div class="note">মূল ফাইল কখনো বদলায় না। ফলাফল একই ফোল্ডারে নতুন নামে (নামের শেষে _unicode / _bijoy) সেভ হয়; একই নাম থাকলে নম্বর যোগ হয়।</div>
  <div class="row"><button class="btn acc" id="fgo">ফাইল রূপান্তর করুন</button><button class="btn" id="fopen" disabled>ফলাফলের ফোল্ডার খুলুন</button></div>
  <progress id="fprog" max="1" value="0" hidden></progress><div class="log" id="flog">এখানে ফলাফল দেখাবে।</div>
 </section>
 <section class="panel" id="p-d">
  <div class="row" style="margin-top:0"><input type="text" id="dpath" placeholder="ফোল্ডারের পথ — অথবা 'বাছাই…' চাপুন"><button class="btn" id="dpick">বাছাই…</button></div>
  <div class="row"><label><input type="checkbox" id="dsub"> সাব-ফোল্ডারসহ</label><label><input type="radio" name="dm" value="suffix" checked> একই ফোল্ডারে (_unicode / _bijoy)</label><label><input type="radio" name="dm" value="sub"> আলাদা 'converted' ফোল্ডারে</label></div>
  <div class="row"><button class="btn acc" id="dgo">সব ফাইল রূপান্তর করুন</button><button class="btn" id="dopen" disabled>ফোল্ডার খুলুন</button></div>
  <progress id="dprog" max="1" value="0" hidden></progress><div class="log" id="dlog">শুধু .docx ও .txt ফাইল রূপান্তর হয়।</div>
 </section>
 <section class="panel" id="p-s">
  <h3 class="s" style="margin-top:0">চেহারা</h3>
  <div class="fieldrow"><span>থিম</span><div class="seg" id="theme"><button data-th="light">☀ দিন</button><button data-th="dark">☾ রাত</button><button data-th="auto">◐ স্বয়ংক্রিয়</button></div></div>
  <h3 class="s">ফন্ট</h3>
  <div class="fieldrow"><span>ইউনিকোড ফন্ট (ফলাফলে)</span><input type="text" id="sFont" list="fl"><datalist id="fl"><option>Nikosh</option><option>Kalpurush</option><option>SolaimanLipi</option><option>Nirmala UI</option><option>Vrinda</option><option>Noto Sans Bengali</option></datalist></div>
  <div class="fieldrow"><span>বিজয় ফন্ট (ইউনিকোড → বিজয়)</span><input type="text" id="sBFont" list="bl"><datalist id="bl"><option>SutonnyMJ</option><option>SutonnyEMJ</option><option>AdarshaLipi</option></datalist></div>
  <h3 class="s">রূপান্তরের নিয়ম</h3>
  <div><label><input type="checkbox" id="sTidy"> ঃ ও ।-এর আগের বাড়তি স্পেস মুছুন (যেমন 'বিষয় ঃ' → 'বিষয়ঃ')</label></div>
  <div><label><input type="checkbox" id="sProt"> বিজয় লেখার ভেতরের পরিচিত ইংরেজি শব্দ (Navy blue, oppo …) ইংরেজিই রাখুন</label></div>
  <div><label><input type="checkbox" id="sRep"> প্রতিটি ফাইলের পাশে রিপোর্ট ফাইল (_report.txt) সেভ করুন</label></div>
  <div class="fieldrow"><span>ফন্ট ঠিক করা নেই এমন লেখা</span><label><input type="radio" name="nf" value="auto"> স্বয়ংক্রিয় (প্রস্তাবিত)</label><label><input type="radio" name="nf" value="always"> সবসময় বিজয় ধরুন</label><label><input type="radio" name="nf" value="never"> কখনো না</label></div>
  <div class="fieldrow"><span>বিজয় লেখার পাশের সংখ্যা</span><label><input type="radio" name="wd" value="follow"> বাংলা সংখ্যায় (প্রস্তাবিত)</label><label><input type="radio" name="wd" value="keep"> ইংরেজি সংখ্যাই থাকুক</label></div>
  <div class="fieldrow"><span>বিজয় ফন্টের নামের তালিকা (কমা দিয়ে)</span><input type="text" id="sList"></div>
  <h3 class="s">নির্মাতার পরিচিতি</h3>
  <div class="row" style="margin-top:0"><button class="btn" id="editAbout">পরিচিতির তথ্য বদলান (Notepad-এ খুলবে)</button><span class="note" id="editNote" style="margin:0"></span></div>
 </section>
</main>
<footer><span id="status">প্রস্তুত</span><span id="credit"></span></footer>
<div class="modal" id="modal" hidden><div class="card" role="dialog" aria-modal="true"><div id="aboutBody"></div><div class="acts"><button class="btn" id="aboutEdit">তথ্য বদলান</button><button class="btn acc" id="aboutClose">বন্ধ</button></div></div></div>
<script>
(function(){'use strict';
var TOKEN="__TOKEN__";
function $(s){return document.querySelector(s)}function $$(s){return Array.prototype.slice.call(document.querySelectorAll(s))}
var dir='b2u',S={},A={},seq=0,tConv=null,tSave=null,lastOut='';
function api(path,body){return fetch(path,{method:'POST',headers:{'Content-Type':'application/json','X-Token':TOKEN},body:JSON.stringify(body||{})}).then(function(r){return r.json()})}
function get(path){return fetch(path).then(function(r){return r.json()})}
function status(t,k){var e=$('#status');e.textContent=t;e.style.color=k==='bad'?'var(--err)':k==='ok'?'var(--ok)':''}
function setTheme(m){var t=m;if(!m||m==='auto'){t=(window.matchMedia&&matchMedia('(prefers-color-scheme: dark)').matches)?'dark':'light'}document.documentElement.setAttribute('data-theme',t)}
function labels(){var b=dir==='b2u';$('#l1').textContent=b?'বিজয় লেখা (এখানে পেস্ট করুন)':'ইউনিকোড লেখা (এখানে লিখুন বা পেস্ট করুন)';$('#l2').textContent=b?'ইউনিকোড ফলাফল':'বিজয় ফলাফল';
 $('#inp').className=b?'bijoy':'';$('#out').className=b?'':'bijoy';
 $('#tn').textContent=b?'SutonnyMJ ফন্ট না থাকলে বিজয় লেখা ইংরেজি অক্ষরের মতো দেখাবে — এটাই স্বাভাবিক।':'বিজয় ফলাফল Word-এ পেস্ট করে ফন্ট SutonnyMJ করে নিন।'}
function convert(){var my=++seq;return api('/api/text',{text:$('#inp').value,direction:dir}).then(function(r){if(my!==seq)return;if(r.error){status(r.error,'bad');return}
 $('#out').value=r.out;lastOut=r.out;status(r.amb?(r.amb+' জায়গায় রেফ অস্পষ্ট ছিল (একটা বেছে নেওয়া হয়েছে) — শব্দ মিলিয়ে দেখুন'):($('#inp').value.length+' অক্ষর → '+r.out.length+' অক্ষর'))})}
function setDir(d){dir=d;$$('#dir button').forEach(function(x){x.classList.toggle('on',x.getAttribute('data-d')===d)});labels();convert()}
function showTab(t){$$('#tabs button').forEach(function(x){x.classList.toggle('on',x.getAttribute('data-t')===t)});$$('.panel').forEach(function(p){p.classList.toggle('on',p.id==='p-'+t)})}
function fillSettings(){var s=S;$('#sFont').value=s.unicode_font||'';$('#sBFont').value=s.bijoy_font||'';$('#sTidy').checked=!!s.tidy_spaces;$('#sProt').checked=!!s.protect_english;$('#sRep').checked=!!s.save_report;
 $$('input[name=nf]').forEach(function(r){r.checked=r.value===s.nofont_mode});$$('input[name=wd]').forEach(function(r){r.checked=r.value===s.weak_digits});$('#sList').value=(s.bijoy_fonts||[]).join(', ');
 $$('#theme button').forEach(function(b){b.classList.toggle('on',b.getAttribute('data-th')===(s.theme||'auto'))});$('#dsub').checked=!!s.include_sub;$$('input[name=dm]').forEach(function(r){r.checked=r.value===(s.folder_mode||'suffix')})}
function collect(){var nf=$('input[name=nf]:checked'),wd=$('input[name=wd]:checked'),th=$('#theme button.on');
 return {unicode_font:$('#sFont').value.trim(),bijoy_font:$('#sBFont').value.trim(),tidy_spaces:$('#sTidy').checked,protect_english:$('#sProt').checked,save_report:$('#sRep').checked,
  nofont_mode:nf?nf.value:'auto',weak_digits:wd?wd.value:'follow',bijoy_fonts:$('#sList').value.split(',').map(function(x){return x.trim()}).filter(Boolean),theme:th?th.getAttribute('data-th'):'auto',
  include_sub:$('#dsub').checked,folder_mode:($('input[name=dm]:checked')||{value:'suffix'}).value}}
function saveSoon(){clearTimeout(tSave);tSave=setTimeout(function(){api('/api/settings',collect()).then(function(r){if(r&&r.settings){S=r.settings}status('সেটিংস সংরক্ষিত ✔','ok');convert()})},350)}
function link(v){var a=document.createElement('a');var t=String(v).trim();if(/^https?:\/\//i.test(t)){a.href=t;a.target='_blank';a.rel='noopener noreferrer';a.textContent=t;return a}
 if(/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(t)){a.href='mailto:'+t;a.textContent=t;return a}return document.createTextNode(t)}
function renderAbout(){var b=$('#aboutBody');b.textContent='';function add(tag,cls,text){var e=document.createElement(tag);if(cls)e.className=cls;if(text!==undefined)e.textContent=text;b.appendChild(e);return e}
 if(A.photo){var im=document.createElement('img');im.src='/about_photo?'+Date.now();im.alt='';b.appendChild(im)}
 add('h2','',A.app||'অক্ষরসেতু');add('div','sub','সংস্করণ '+(A.version||'')+' • বিজয় ⇄ ইউনিকোড কনভার্টার');
 var a=A.about||{};if(a.name)add('p','who',a.name);var line=[a.role,a.organization].filter(Boolean).join(' • ');if(line)add('p','',line);if(a.bio)add('p','',a.bio);
 if(a.contacts&&a.contacts.length){var ul=add('ul');a.contacts.forEach(function(c){var li=document.createElement('li');if(c.label){var bb=document.createElement('b');bb.textContent=c.label+': ';li.appendChild(bb)}li.appendChild(link(c.value));ul.appendChild(li)})}
 (a.lines||[]).forEach(function(l){add('p','',String(l))});if(a.message)add('p','msg',a.message)}
function openAbout(){get('/api/state').then(function(s){A=s;renderAbout();$('#modal').hidden=false})}
function pick(kind,input){status('ডায়ালগ খুলছে… (অন্য উইন্ডো দেখুন)');return api('/api/pick',{kind:kind,initial:input.value}).then(function(r){if(r&&r.path){input.value=r.path;status('বাছাই হয়েছে','ok')}else status('কিছু বাছাই করা হয়নি')})}
var lastOutFile='';
function fileGo(){var p=$('#fpath').value.trim();if(!p){status('আগে একটি ফাইল বাছাই করুন','bad');return}var lg=$('#flog');lg.textContent='চলছে…';$('#fgo').disabled=true;$('#fprog').hidden=false;$('#fprog').removeAttribute('value');
 api('/api/convert_path',{path:p,direction:dir}).then(function(r){$('#fgo').disabled=false;$('#fprog').hidden=true;
  if(r.error){lg.textContent='';var s=document.createElement('span');s.className='bad';s.textContent='✖ '+r.error;lg.appendChild(s);status('ত্রুটি হয়েছে','bad');return}
  lastOutFile=r.out;$('#fopen').disabled=false;lg.textContent='';var s2=document.createElement('span');s2.className='ok';s2.textContent='✔ সম্পন্ন';lg.appendChild(s2);
  lg.appendChild(document.createTextNode('\nফলাফল: '+r.out+(r.report?('\nরিপোর্ট: '+r.report):'')+'\nরূপান্তরিত অংশ: '+r.runs+'  •  মন্তব্য/সতর্কতা: '+r.flags+(r.notes&&r.notes.length?('\n\n'+r.notes.join('\n')):'')));status('ফাইল রূপান্তর সম্পন্ন ✔','ok')})
 .catch(function(e){$('#fgo').disabled=false;$('#fprog').hidden=true;lg.textContent='✖ সার্ভারের সাথে যোগাযোগ হয়নি';status('ত্রুটি','bad')})}
var jobTimer=null;
function dirGo(){var p=$('#dpath').value.trim();if(!p){status('আগে একটি ফোল্ডার বাছাই করুন','bad');return}var lg=$('#dlog');lg.textContent='';var pr=$('#dprog');pr.hidden=false;pr.max=1;pr.value=0;$('#dgo').disabled=true;
 api('/api/folder_start',{path:p,direction:dir,sub:$('#dsub').checked,mode:($('input[name=dm]:checked')||{value:'suffix'}).value}).then(function(r){
  if(r.error){$('#dgo').disabled=false;pr.hidden=true;lg.textContent='✖ '+r.error;status('ত্রুটি','bad');return}
  var id=r.id,from=0;pr.max=Math.max(r.total,1);lg.textContent=r.total+' টি ফাইল পাওয়া গেছে\n';
  jobTimer=setInterval(function(){get('/api/job?id='+id+'&from='+from).then(function(j){if(j.error){clearInterval(jobTimer);$('#dgo').disabled=false;return}
   j.items.forEach(function(it){lg.appendChild(document.createTextNode(it+'\n'))});from=j.next;pr.value=j.done;lg.scrollTop=lg.scrollHeight;
   if(j.finished){clearInterval(jobTimer);$('#dgo').disabled=false;$('#dopen').disabled=false;lg.appendChild(document.createTextNode('\nশেষ: '+j.ok+' সফল, '+j.bad+' ব্যর্থ'));status('ফোল্ডার রূপান্তর শেষ: '+j.ok+' সফল, '+j.bad+' ব্যর্থ',j.bad?'bad':'ok')}})},400)})}
function init(){
 $$('#dir button').forEach(function(b){b.onclick=function(){setDir(b.getAttribute('data-d'))}});
 $$('#tabs button').forEach(function(b){b.onclick=function(){showTab(b.getAttribute('data-t'))}});
 $('#go').onclick=convert;$('#inp').oninput=function(){if($('#auto').checked){clearTimeout(tConv);tConv=setTimeout(convert,250)}};
 $('#paste').onclick=function(){if(!navigator.clipboard){status('ব্রাউজার পেস্ট করতে দেয়নি — Ctrl+V ব্যবহার করুন','bad');return}navigator.clipboard.readText().then(function(t){$('#inp').value=t;convert()}).catch(function(){status('ব্রাউজার পেস্ট করতে দেয়নি — Ctrl+V ব্যবহার করুন','bad')})};
 $('#copy').onclick=function(){var t=$('#out').value;function ok(){status('ফলাফল কপি হয়েছে ✔','ok')}if(navigator.clipboard){navigator.clipboard.writeText(t).then(ok).catch(function(){$('#out').select();document.execCommand('copy');ok()})}else{$('#out').select();document.execCommand('copy');ok()}};
 $('#clr').onclick=function(){$('#inp').value='';$('#out').value=''};
 $('#swap').onclick=function(){var t=$('#out').value;dir=dir==='b2u'?'u2b':'b2u';$$('#dir button').forEach(function(x){x.classList.toggle('on',x.getAttribute('data-d')===dir)});$('#inp').value=t;labels();convert()};
 $('#fpick').onclick=function(){pick('file',$('#fpath'))};$('#dpick').onclick=function(){pick('folder',$('#dpath'))};
 $('#fgo').onclick=fileGo;$('#dgo').onclick=dirGo;
 $('#fopen').onclick=function(){if(lastOutFile)api('/api/open',{path:lastOutFile})};$('#dopen').onclick=function(){var p=$('#dpath').value.trim();if(p)api('/api/open',{path:p})};
 $$('#theme button').forEach(function(b){b.onclick=function(){$$('#theme button').forEach(function(x){x.classList.toggle('on',x===b)});setTheme(b.getAttribute('data-th'));saveSoon()}});
 ['sFont','sBFont','sList'].forEach(function(i){$('#'+i).oninput=saveSoon});['sTidy','sProt','sRep','dsub'].forEach(function(i){$('#'+i).onchange=saveSoon});$$('input[name=nf],input[name=wd],input[name=dm]').forEach(function(r){r.onchange=saveSoon});
 $('#aboutBtn').onclick=openAbout;$('#aboutClose').onclick=function(){$('#modal').hidden=true};$('#modal').onclick=function(e){if(e.target===$('#modal'))$('#modal').hidden=true};
 document.addEventListener('keydown',function(e){if(e.key==='Escape')$('#modal').hidden=true});
 function editAbout(){api('/api/about_edit',{}).then(function(r){var m=r.error?r.error:('ফাইলটি Notepad-এ খুলেছে। তথ্য লিখে সেভ করুন, তারপর ⓘ পরিচিতি আবার খুলুন।  ('+r.path+')');$('#editNote').textContent=m;status(m)})}
 $('#editAbout').onclick=editAbout;$('#aboutEdit').onclick=function(){$('#modal').hidden=true;showTab('s');editAbout()};
 get('/api/state').then(function(s){A=s;S=s.settings||{};$('#appname').textContent=s.app;$('#sub').textContent=s.subtitle;document.title=s.app+' • বিজয় ⇄ ইউনিকোড';
  var n=(s.about||{}).name;$('#credit').textContent=n?('নির্মাতা: '+n):'';fillSettings();setTheme(S.theme);labels();convert()});
 setInterval(function(){fetch('/api/ping').catch(function(){})},5000);
 window.addEventListener('pagehide',function(){try{navigator.sendBeacon('/api/bye')}catch(e){}});
}
window.__akkhor={dir:function(){return dir},convert:convert,openAbout:openAbout};
if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',init);else init();
})();
</script></body></html>
"""
