(() => {
const host=document.getElementById('page-npc-slots');
host.innerHTML+=`<section><h2>NPC capacity</h2><p>32 active world NPC slots. Stored profiles and memories do not consume slots. Familiars and summons use their separate companion channel.</p>
<p id="slots-status" role="status">Checking game connection…</p><p id="slots-summary"></p>
<form id="slots-form"><div class="grid">
<div><label for="slots-reserved">Slots reserved for player interactions (1–16)</label><input id="slots-reserved" type="number" min="1" max="16" required></div>
<div><label for="slots-background_per_area">Maximum background NPCs per area (1–16)</label><input id="slots-background_per_area" type="number" min="1" max="16" required></div>
<div><label for="slots-idle_seconds">Idle time before releasing distant NPCs (10–300 seconds)</label><input id="slots-idle_seconds" type="number" min="10" max="300" required></div>
<div><label for="slots-rotation_seconds">Background rotation interval (30–300 seconds)</label><input id="slots-rotation_seconds" type="number" min="30" max="300" required></div>
<div><label for="slots-wait_seconds">Maximum conversation wait (5–60 seconds)</label><input id="slots-wait_seconds" type="number" min="5" max="60" required></div></div>
<label><input id="slots-background_enabled" type="checkbox" style="width:auto"> Allow background enrolment in enabled Village Life areas</label>
<p>Player requests can reclaim idle background slots. Active conversations, AI replies, trades, combat, errands, recruited companions and administrator bindings stay protected. Reducing background limits releases eligible NPCs gradually without interrupting those activities.</p>
<button type="submit" id="slots-save">Save slot settings</button> <button type="button" id="slots-reload">Reload saved settings</button><p id="slots-notice" role="status"></p></form></section>
<section><h2>Active slots</h2><div style="overflow:auto;max-height:55vh"><table class="overview-table"><thead><tr><th>NPC</th><th>Area</th><th>Allocation</th><th>Why held</th></tr></thead><tbody id="slots-rows"></tbody></table></div></section>
<section><h2>Waiting for a conversation</h2><p>Up to 32 requests, one per player. Requests expire or cancel when the player leaves, enters combat or types /rw end. Ready notifications ask the player to repeat their question.</p><ul id="slots-waiting"></ul></section>`;
const $=id=>document.getElementById('slots-'+id),fields=['reserved','background_per_area','idle_seconds','rotation_seconds','wait_seconds'];
let state=null,dirty=false,loading=false,saving=false,lastRows='',lastWait='';
async function api(body){const r=await fetch('/api/npc-slots',body?{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(body)}:{});const d=await r.json();if(!r.ok)throw Error(d.error||'Could not load NPC capacity');return d;}
function render(d,form=false){
 const labels={offline:'Game server is offline. Settings will apply when it connects.',upgrade_required:'Game bridge update required. Rebuild converted modules with the latest Addon scripts.',pending:'Settings saved. Waiting for the game to confirm.',applied:'Settings applied in the game.'};
 $('status').textContent=labels[d.status]||'Checking connection';
 if(form||!state||(!dirty&&!saving&&d.revision!==state.revision)){for(const key of fields)$(key).value=d.settings[key];$('background_enabled').checked=d.settings.background_enabled;state=d;dirty=false;}
 const rows=d.report?.rows||[],wait=d.report?.waiting||[];
 $('summary').textContent=d.report?`${rows.length} / ${d.limit} slots occupied · ${rows.filter(r=>r.kind==='Background').length} background · ${wait.length} waiting`:'Waiting for a fresh capacity report.';
 const rkey=JSON.stringify(rows);if(rkey!==lastRows){lastRows=rkey;$('rows').replaceChildren();for(const row of rows){const tr=document.createElement('tr');for(const value of [row.name,row.area,row.kind,row.reason]){const td=document.createElement('td');td.textContent=value;tr.append(td)}$('rows').append(tr)}}
 const wkey=JSON.stringify(wait);if(wkey!==lastWait){lastWait=wkey;$('waiting').replaceChildren();for(const row of wait){const li=document.createElement('li');li.textContent=`${row.name} · ${row.area} · ${row.seconds}s remaining`;$('waiting').append(li)}}
 if(!dirty&&!saving)state=d;
}
async function load(force=false){if(loading||saving)return;loading=true;const revision=state?.revision;try{const d=await api();if(!saving&&state?.revision===revision)render(d,force)}catch(e){$('status').textContent=e.message}finally{loading=false}}
$('form').oninput=()=>{dirty=true;};
$('form').onsubmit=async e=>{e.preventDefault();if(!state||saving)return;saving=true;$('save').disabled=true;try{const settings=Object.fromEntries(fields.map(k=>[k,Number($(k).value)]));settings.background_enabled=$('background_enabled').checked;render(await api({settings,revision:state.revision}),true);$('notice').textContent='Saved. No game restart needed once the updated bridge is installed.'}catch(e){$('notice').textContent=e.message}finally{saving=false;$('save').disabled=false}};
$('reload').onclick=()=>{if(dirty&&!confirm('Discard unsaved NPC slot settings and reload?'))return;load(true)};
load(true);setInterval(()=>{if(!document.hidden&&location.hash==='#npc-slots')load()},5000);
})();
