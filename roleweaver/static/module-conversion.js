(() => {
  const host = document.getElementById('page-module-conversion');
  if (!host) return;
  host.innerHTML += `<section>
    <h2>Import a persistent world</h2>
    <p>Review a module, edit its NPC profiles and prepare a separate AI-enabled copy. Original maps, quests and compiled scripts stay in control. This first milestone does not take over quests.</p>
    <label for="mi-file">Upload an extracted .mod file (up to 1 GB)</label><input id="mi-file" type="file" accept=".mod">
    <label for="mi-path">Or a module path on the Server Addon computer</label><input id="mi-path" placeholder="/srv/nwn/modules/my_world.mod">
    <label for="mi-npc_filter">Characters to convert</label><select id="mi-npc_filter"><option value="dialogue_nonhostile">NPCs with dialogue who are not hostile by default</option><option value="all">Review all characters individually</option></select>
    <p>The dialogue filter skips hostile creatures, marked random spawns, generic spawn and monster names, and characters without authored dialogue. Unknown factions need review. Ordinary civilian respawns remain eligible.</p>
    <details><summary>Optional resources and NWScript source</summary>
      <p>These paths are on the Server Addon computer, including when you use a remote browser. Supplied .nss files are review evidence; they do not replace compiled scripts.</p>
      <label for="mi-game_root">NWN installation folder</label><input id="mi-game_root">
      <label for="mi-user_dir">NWN user folder</label><input id="mi-user_dir">
      <label for="mi-content_root">HAK folder</label><input id="mi-content_root">
      <label for="mi-source_dir">NWScript source folder (top-level .nss files)</label><input id="mi-source_dir">
      <label for="mi-area_scope">Pilot areas (optional, comma-separated area resource names)</label><input id="mi-area_scope" placeholder="acad_lobby,acad_train">
      <label for="mi-blueprint_scope">Additional spawned NPC blueprints for the pilot</label><input id="mi-blueprint_scope" placeholder="hen_bim,militia">
      <p>Leave pilot areas empty to review the whole cast. A pilot includes residents and their matching blueprints; other areas keep their original conversations.</p>
    </details>
    <p><button id="mi-import" class="primary">Import and review</button> <button id="mi-refresh">Refresh import list</button></p>
    <label for="mi-list">Saved imports</label><select id="mi-list"><option value="">Choose an import</option></select>
    <p id="mi-status" role="status" aria-live="polite"></p><progress id="mi-progress" hidden></progress>
    <button id="mi-retry" hidden>Retry interrupted analysis</button>
  </section>
  <section id="mi-review" hidden>
    <h2 id="mi-title">Module review</h2><p id="mi-counts"></p>
    <details><summary>Story, quests and dependencies</summary><p id="mi-story"></p><div id="mi-quests"></div><pre id="mi-dependencies" style="white-space:pre-wrap;max-height:22rem;overflow:auto"></pre></details>
    <details><summary>Analysis warnings and limitations</summary><ul id="mi-warnings"></ul></details>
    <details><summary>Source and compiled script evidence</summary><label for="mi-script">Script</label><select id="mi-script"></select><pre id="mi-script-text" style="white-space:pre-wrap;max-height:28rem;overflow:auto"></pre><button id="mi-disassembly">Read compiled disassembly</button></details>
    <label for="mi-default">Default conversation mode for this imported world</label><select id="mi-default"><option value="both">Both original dialogue and AI</option><option value="original">Original dialogue only</option><option value="ai">AI conversations only (compatible characters)</option></select>
    <p>AI-only is blocked where it would bypass conditions, quest actions or custom dialogue handlers. Select Both for those characters. Mode changes preserve memories and quest progress.</p>
    <label for="mi-filter">Find a character</label><input id="mi-filter" type="search" placeholder="Name, area or blueprint">
    <label><input id="mi-show-excluded" type="checkbox" style="width:auto"> Show excluded characters and why they were skipped</label>
    <label for="mi-npc">Character</label><select id="mi-npc"></select>
    <div id="mi-character" hidden>
      <p id="mi-source" class="muted"></p>
      <label><input id="mi-enabled" type="checkbox" style="width:auto"> Include this character</label>
      <label for="mi-mode">Character conversation mode</label><select id="mi-mode"><option value="inherit">Use world default</option><option value="original">Original dialogue only</option><option value="ai">AI conversations only</option><option value="both">Both</option></select>
      <p id="mi-blockers" role="status"></p>
      <label><input id="mi-merchant" type="checkbox" style="width:auto"> AI merchant: describe live stock and open the original store</label>
      <p id="mi-merchant-info" class="muted"></p>
      <div class="grid" id="mi-profile"></div>
      <details><summary>Original dialogue evidence — may contain secrets</summary><p>These branches are review material, not automatically known facts. Reached lines enter each player's conversation memory during play. Add reviewed background to NPC knowledge above.</p><pre id="mi-dialogue" style="white-space:pre-wrap;max-height:25rem;overflow:auto"></pre></details>
    </div>
    <p id="mi-dirty" role="status"></p>
    <p><button id="mi-save" class="primary" disabled>Save review and profiles</button> <button id="mi-apply">Apply profiles and modes to service</button> <button id="mi-export">Export converted copy / review bundle</button></p>
    <p id="mi-result" role="status"></p><a id="mi-download" hidden>Download conversion bundle</a>
    <p>Without a configured compiler, export produces a source review bundle to compile on the server. Read its INSTALL.md. Upgrade the Addon bridge before testing; original modules and live world files are never overwritten here.</p>
    <p>The bridge retains its 32 concurrently bound NPC limit. Converted NPCs bind on interaction; idle imported bindings can be reused. Review memory in Conversations after applying profiles.</p>
  </section>`;
  const $ = id => document.getElementById('mi-' + id);
  const fields = ['name', 'role', 'personality', 'voice', 'lore', 'boundaries'];
  const labels = {name:'Name', role:'Role and background', personality:'Personality', voice:'Speaking style', lore:'Approved NPC knowledge', boundaries:'Secrets and limits'};
  for (const field of fields) {
    const box = document.createElement('div'), label = document.createElement('label');
    label.htmlFor = 'mi-profile-' + field; label.textContent = labels[field];
    const input = document.createElement(field === 'name' ? 'input' : 'textarea');
    input.id = label.htmlFor; input.maxLength = field === 'name' ? 80 : 6000;
    box.append(label, input); $('profile').append(box);
    input.oninput = () => { current().profile[field] = input.value; markDirty(); };
  }
  let id = '', report = null, review = null, dirty = false, pollBusy = false, loading = 0, busy = false;
  const current = () => review?.npcs.find(row => row.id === $('npc').value);
  async function request(path, body) {
    const response = await fetch('/api/module-import' + path, body === undefined ? {} : {method:'POST', headers:{'Content-Type':'application/json'}, body:JSON.stringify(body)});
    const data = await response.json();
    if (!response.ok) throw new Error(data.error || 'Module conversion request failed');
    return data;
  }
  function buttons() {
    $('save').disabled = !dirty || busy;
    $('apply').disabled = !review || dirty || busy;
    $('export').disabled = !review || dirty || busy;
    $('import').disabled = busy;
  }
  function markDirty() { dirty = true; $('dirty').textContent = 'Unsaved review changes. Save before applying or exporting.'; buttons(); }
  async function task(fn) {
    busy = true; buttons();
    try { await fn(); } catch(error) { $('result').textContent = error.message; $('status').textContent = error.message; }
    finally { busy = false; buttons(); }
  }
  async function list() {
    const data = await request('s');
    $('list').replaceChildren(new Option('Choose an import', ''));
    for (const row of data.imports) $('list').add(new Option((row.module_name || row.name) + ' · ' + row.state, row.id));
    $('list').value = id;
  }
  function status(data) {
    $('status').textContent = data.state + ' · ' + data.message;
    $('progress').hidden = data.state !== 'working' && data.state !== 'uploading';
    $('retry').hidden = !['failed', 'interrupted'].includes(data.state) || !!review;
    $('download').hidden = !data.export;
    if (data.export) {
      $('download').href = '/api/module-import/download?id=' + encodeURIComponent(id);
      $('download').textContent = (data.compiled ? 'Download compiled conversion' : 'Download review bundle (requires compilation)') + ' · review ' + data.exported_revision;
    }
  }
  const excluded = row => row.eligibility?.eligible === false || row.issues.length > 0;
  function counts() {
    const included = review.npcs.filter(n => n.enabled).length;
    const ai = review.npcs.filter(n => n.enabled && (n.mode === 'inherit' ? review.default_mode : n.mode) !== 'original').length;
    $('counts').textContent = Object.entries(report.counts).map(([key, value]) => key.replaceAll('_', ' ') + ': ' + value).join(' · ') +
      ' · Selected for AI: ' + ai + ' · Original dialogue only: ' + (included - ai) + ' · Excluded: ' + (review.npcs.length - included);
  }
  function characters() {
    const old = $('npc').value, needle = $('filter').value.toLowerCase();
    const showExcluded = $('show-excluded').checked;
    const matches = review.npcs.filter(r => (showExcluded || r.enabled) &&
      [r.name, r.area, r.source].join(' ').toLowerCase().includes(needle));
    $('npc').replaceChildren(...matches.map(row => new Option(row.name + ' · ' + row.kind +
      (row.enabled ? '' : ' · Excluded'), row.id)));
    if (matches.some(r => r.id === old)) $('npc').value = old;
    character();
  }
  function character() {
    const row = current(); $('character').hidden = !row;
    if (!row) return;
    $('source').textContent = row.source + ' · profile ' + row.id;
    $('enabled').checked = row.enabled; $('enabled').disabled = excluded(row);
    $('mode').disabled = !row.enabled;
    $('mode').value = row.enabled ? row.mode : 'original';
    $('mode').querySelector('option[value="ai"]').disabled = !!row.ai_only_blockers.length;
    $('blockers').textContent = [...(row.eligibility?.eligible === false ? row.eligibility.reasons : []), ...row.issues, ...row.ai_only_blockers].join(' · ');
    $('merchant').checked = row.enabled && !!row.merchant?.settings.enabled;
    $('merchant').disabled = !row.enabled || !row.merchant?.verified;
    $('merchant-info').textContent = row.merchant ? row.merchant.note + (row.merchant.verified ? ' Store: ' + row.merchant.settings.tag + '. Native prices, buy/sell rules and quest scripts are preserved. Save and apply to update the running world; use the updated bridge when exporting.' : '') : 'Import the original module again to detect native merchants.';
    for (const field of fields) $('profile-' + field).value = row.profile[field];
    const dialogue = report.dialogues.find(d => d.id === row.conversation);
    $('dialogue').textContent = dialogue ? dialogue.lines.map(line => `${line.id} · ${line.role}${line.action ? ' · action ' + line.action : ''}${line.quest ? ' · quest ' + line.quest : ''}\n${line.text}`).join('\n\n') : 'No resolved dialogue. Add reviewed background information above.';
  }
  async function open(ident) {
    const sequence = ++loading; id = ident; review = null; report = null; dirty = false; $('review').hidden = true;
    $('result').textContent = ''; $('dirty').textContent = '';
    if (!id) return;
    const data = await request('/status?id=' + encodeURIComponent(id));
    if (sequence !== loading) return; status(data);
    if (data.state === 'working' || data.state === 'uploading') return;
    try {
      const result = await Promise.all([request('/report?id=' + id), request('/review?id=' + id)]);
      if (sequence !== loading) return;
      [report, review] = result;
    } catch (error) { if (data.state === 'complete') throw error; return; }
    $('review').hidden = false; $('title').textContent = report.module.name;
    $('show-excluded').checked = !review.npcs.some(row => row.enabled);
    counts();
    $('story').textContent = report.story.overview;
    $('dependencies').textContent = JSON.stringify(report.dependencies, null, 2);
    $('quests').replaceChildren();
    for (const quest of report.quests) {
      const details = document.createElement('details'), title = document.createElement('summary'), content = document.createElement('pre');
      title.textContent = quest.name + ' — original scripts'; content.style.whiteSpace = 'pre-wrap';
      content.textContent = quest.entries.map(e => e.id + ': ' + e.text).join('\n\n'); details.append(title, content); $('quests').append(details);
    }
    $('warnings').replaceChildren();
    for (const warning of [...report.warnings, ...report.limitations]) { const line = document.createElement('li'); line.textContent = warning; $('warnings').append(line); }
    $('default').value = review.default_mode; characters();
    $('script').replaceChildren();
    for (const name of [...new Set([...report.scripts.map(s => s.id), ...report.sources.map(s => s.id)])].sort()) $('script').add(new Option(name, name));
    script(); buttons();
  }
  function script() {
    const name = $('script').value;
    const source = report?.sources.find(s => s.id === name), compiled = report?.scripts.find(s => s.id === name);
    $('script-text').textContent = (source ? source.note + '\n\n' + source.text : 'Source unavailable; reviewing compiled evidence.') + '\n\n' + JSON.stringify(compiled || {}, null, 2);
  }
  $('import').onclick = () => task(async () => {
    if (dirty && !confirm('Discard unsaved review changes and start another import?')) return;
    const config = Object.fromEntries(['game_root', 'user_dir', 'content_root', 'source_dir', 'area_scope', 'blueprint_scope', 'npc_filter'].map(key => [key, $(key).value.trim()]));
    const file = $('file').files[0]; let data;
    if (file) {
      if (file.size > 1024 ** 3) throw Error('Choose a module smaller than 1 GB for this milestone.');
      const query = new URLSearchParams({...config, name:file.name});
      $('status').textContent = 'Uploading module…'; $('progress').hidden = false;
      const response = await fetch('/api/module-import/upload?' + query, {method:'POST', headers:{'Content-Type':'application/octet-stream'}, body:file});
      data = await response.json(); if (!response.ok) throw Error(data.error);
    } else data = await request('/path', {...config, path:$('path').value.trim()});
    id = data.id; await list(); await open(id);
  });
  $('list').onchange = () => task(async () => { const next = $('list').value; if (dirty && !confirm('Discard unsaved review changes?')) { $('list').value = id; return; } await open(next); });
  $('refresh').onclick = () => task(list);
  $('retry').onclick = () => task(async () => status(await request('/analyse', {id})));
  $('filter').oninput = characters; $('npc').onchange = character;
  $('show-excluded').onchange = characters;
  $('merchant').onchange = () => { current().merchant.settings.enabled = $('merchant').checked; markDirty(); };
  $('default').onchange = () => { review.default_mode = $('default').value; counts(); markDirty(); };
  $('enabled').onchange = () => {
    current().enabled = $('enabled').checked;
    if (!current().enabled) $('show-excluded').checked = true;
    characters(); counts(); markDirty();
  };
  $('mode').onchange = () => { current().mode = $('mode').value; counts(); markDirty(); };
  $('script').onchange = script;
  $('disassembly').onclick = () => task(async () => { const data = await request('/scripts?id=' + id); $('script-text').textContent = JSON.stringify(data[$('script').value] || {note:'No compiled disassembly available'}, null, 2); });
  $('save').onclick = () => task(async () => { review = await request('/save', {id, review}); dirty = false; $('dirty').textContent = 'Review saved.'; });
  $('apply').onclick = () => task(async () => { const result = await request('/apply', {id, revision:review.revision}); $('result').textContent = result.message; });
  $('export').onclick = () => task(async () => status(await request('/export', {id})));
  window.addEventListener('beforeunload', event => { if (dirty) { event.preventDefault(); event.returnValue = ''; } });
  setInterval(async () => {
    if (!id || host.hidden || pollBusy || busy) return;
    pollBusy = true; const selected = id;
    try { const data = await request('/status?id=' + id); if (selected !== id) return; status(data); if (!review && data.state === 'complete') await open(id); }
    catch (error) { $('status').textContent = error.message; }
    finally { pollBusy = false; }
  }, 2000);
  task(list);
})();
