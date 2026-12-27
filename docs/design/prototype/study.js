const el = id => document.getElementById(id);
const root = document.documentElement;
const marks = {
  Datum:'<path fill="currentColor" d="M2 42V5l19 14v10L10 21v21zm44 0V5L27 19v10l11-8v21zM20 34h8v8h-8z"/>',
  Atelier:'<g fill="none" stroke="currentColor" stroke-width="3.5"><path d="M5 43V23a19 19 0 0 1 38 0v20M15 43V23a9 9 0 0 1 18 0v20M5 43h38"/><path d="M24 43V23"/></g>',
  Aperture:'<path fill="currentColor" fill-rule="evenodd" d="M2 14 24 2l22 12v21L24 47 2 35zm7 4v13l12 6V24zm18 6v13l12-6V18zM14 13l10 5 10-5-10-5z"/>'
};
const query = new URLSearchParams(location.search);
const ids = Object.keys(screens);
const dir = el('direction'), screenPick = el('screen'), state = el('state');
ids.forEach(key => screenPick.add(new Option(key+' · '+screens[key].title,key)));
['default',...Object.keys(screens['CHAT-002'].states)].forEach(k=>state.add(new Option(k[0].toUpperCase()+k.slice(1),k)));
dir.value = Object.hasOwn(marks,query.get('direction')) ? query.get('direction') : 'Datum';
screenPick.value = ids.includes(query.get('screen')) ? query.get('screen') : 'CHAT-002';
if (Object.hasOwn(screens[screenPick.value].states,query.get('state'))) state.value=query.get('state');
const tabs = {'PROJ-001':'Projects','SCN-001':'Workspace','REG-001':'Compatibility','HIST-001':'History'};
el('tabs').innerHTML = Object.entries(tabs).map(([id,label])=>`<button data-to="${id}">${label}</button>`).join('');
function setBrand(theme) {
  root.dataset.brand=dir.value;
  root.dataset.theme=theme || (dir.value==='Aperture'?'dark':'light');
  el('theme').textContent=root.dataset.theme==='light'?'Dark theme':'Light theme';
  el('mark').innerHTML=marks[dir.value];
}
setBrand(['dark','light'].includes(query.get('theme')) ? query.get('theme'):null);
dir.onchange=()=>setBrand();
el('theme').onclick=()=>setBrand(root.dataset.theme==='light'?'dark':'light');
function finish(oak) {
  el('before').setAttribute('aria-pressed',String(!oak));
  el('after').setAttribute('aria-pressed',String(oak));
  el('kitchen').src=oak?'smoked.jpg':'ash.jpg';
  el('kitchen').alt='Kitchen, locked Camera 02. Island front in '+(oak?'proposed smoked oak':'source ash')+' below a stone worktop, three stools in front.';
  el('fig').textContent=oak?'Proposal · Unapplied':'Source · Rev 07';
}
el('before').onclick=()=>finish(false);
el('after').onclick=()=>finish(true);
function feedback(){
  const msg=screens[screenPick.value].states[state.value];
  el('feedback').textContent=msg?state.selectedOptions[0].text+' · '+msg:'';
  el('feedback').hidden=!msg;
  el('feedback').dataset.state=state.value;
}
state.onchange=feedback;
// Synthetic evidence for non-visual surfaces. No storage, credentials or uploads.
const panels={
 'FILE-001':['Package contents','01 / Intake',[['Courtyard.ifc','Model · Build unknown'],['Textures /','Companion folder needed'],['Upload session','No bytes sent']],'FILE-002'],
 'FILE-002':['Source diagnostics','02 / Admission',[['Geometry','Inventory pending'],['Units and axes','Unconfirmed'],['Camera metadata','Unconfirmed'],['Materials','Texture folder missing']],'FILE-001'],
 'REG-001':['Route directory','Public preview',[['Revit · IFC4','Build required'],['Exporter','Version required'],['Import adapter','No published build'],['Capability profile','No verified match']],'FILE-001'],
 'REG-002':['Publication workflow','Restricted preview',[['01 · Tester','Run missing'],['02 · Reviewer','Evidence required'],['03 · Publisher','Publication locked'],['Release','Redaction review required']],'OPS-001'],
 'BILL-001':['Activity','Usage ledger',[['Reservations','None'],['Settlements','None'],['Adjustments','None'],['Payments','Disabled in study']],'RND-001'],
 'PRIV-001':['Your controls','Account settings',[['Theme','Use study switch'],['Training','Off'],['Request a copy','Preview only'],['Request deletion','Review holds first']],'AUTH-001'],
 'OPS-001':['Operations log','Internal preview',[['Job references','No recent entries'],['Registry review','Draft'],['Active support grants','None'],['Customer content','Restricted']],'REG-002'],
 'CHAT-001':['Design conversation','Kitchen · Revision 07',[['You','Try smoked oak on this island.'],['Assistant','Only the front panels, or the worktop too?'],['Proposed scope','Front panels only. Keep the stone worktop.']],'SCN-002'],
 'VER-001':['Evidence register','Report preview',[['Protected baseline','Evidence pending'],['Scene revision','07'],['Camera','02 · Locked'],['Output reference','No completed render'],['Report export','Unavailable']],'SCN-001']
};
function panel(key) {
 const info=panels[key];
 el('visual').hidden=!!info;
 el('records').hidden=!info;
 if(!info)return;
 const [name,tag,rows,to]=info;
 el('records').innerHTML=`<span>${tag}</span><h2>${name}</h2><dl>${rows.map(([k,v])=>`<div><dt>${k}</dt><dd>${v}</dd></div>`).join('')}</dl><button data-to="${to}">${screens[to].title} →</button>`;
}
function show(focus){
  const key=screenPick.value,s=screens[key];
  const current=key.startsWith('REG')?'REG-001':key==='HIST-001'?'HIST-001':/^(PROJ|AUTH|ONB|PRIV|BRD)/.test(key)?'PROJ-001':'SCN-001';
  document.querySelectorAll('#tabs button').forEach(btn=>btn.setAttribute('aria-current',btn.dataset.to===current?'page':'false'));
  const workspace=/^(SCN|CHAT|RND|MAT|VER|HIST|FILE|PROJ)/.test(key);
  panel(key);
  el('context').textContent=workspace?'Courtyard House   /   '+s.title:s.title;
  document.querySelector('.mode').hidden=!workspace;
  el('kicker').textContent=s.kicker;
  el('heading').textContent=s.heading;
  el('description').textContent=s.body;
  el('code').textContent=key+'   /   '+String(ids.indexOf(key)+1).padStart(2,'0')+' of 19';
  el('primary').textContent=s.primary+'  →';
  el('primary').dataset.to=s.next;
  el('secondary').textContent=s.secondary;
  el('secondary').dataset.to=s.back;
  el('facts').innerHTML=s.rows.map(([k,v])=>`<div><dt>${k}</dt><dd>${v}</dd></div>`).join('');
  el('special').innerHTML=({
    'AUTH-001':'<label>Demo account<input readonly value="alex@example.invalid"></label>',
    'FILE-001':'<div class="drop">↑ &nbsp; Courtyard.ifc · Sample only</div>',
    'CHAT-001':'<div class="drop">Draft · Front panels only</div>',
    'CHAT-002':'<div class="samples"><span>Source ash</span> → <span>Smoked oak</span></div>',
    'MAT-001':'<div class="samples"><span>Source ash</span> → <span>Smoked oak</span></div>',
    'SCN-002':'<details><summary>Object hierarchy</summary>Courtyard House → Kitchen → Island → Front panels</details>',
    'RND-001':'<div class="drop">Preview &nbsp; / &nbsp; Final still</div>',
    'REG-001':'<label>Example route<input readonly value="IFC · Version unspecified"></label>',
    'PRIV-001':'<div class="drop">Training consent · Off</div>'
  })[key]||'';
  const compare=['CHAT-002','MAT-001'].includes(key);
  finish(compare);
  document.querySelector('.switch').hidden=!compare;
  el('hotspot').hidden=!['SCN-001','CHAT-002','MAT-001'].includes(key);
  el('visual').classList.toggle('cover',!workspace);
  document.querySelector('.stamp').hidden=!workspace;
  if(!workspace)el('fig').textContent='Courtyard House · Sample';
  if(focus){state.value='default';el('heading').focus({preventScroll:true});window.scrollTo(0,innerWidth<=940?Math.max(0,el('heading').getBoundingClientRect().top+scrollY-70):0)}
  feedback();
}
document.addEventListener('click',e=>{const b=e.target.closest('[data-to]');if(b){screenPick.value=b.dataset.to;show(true)}});
screenPick.onchange=()=>show(true);
const zoom = document.querySelector('dialog');
el('expand').onclick=()=>{
  el('large').src=el('kitchen').src;
  el('viewText').textContent=el('kitchen').alt;
  zoom.showModal();
  el('close').focus();
};
el('close').onclick=()=>zoom.close();
zoom.onclose=()=>el('expand').focus();
show(false);
