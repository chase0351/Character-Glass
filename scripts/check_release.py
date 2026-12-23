"""Exercise the release in fresh Chromium profiles before uploading Pages."""
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
import threading

site = Path(sys.argv[1]).resolve()
chrome = shutil.which('google-chrome') or shutil.which('chromium')
hosted = (site / 'index.html').read_text(encoding='utf-8')
offline = (site / 'Character-Glass.html').read_text(encoding='utf-8')
asset = re.compile(r'assets/[a-z0-9_-]+\.(?:png|webp|jpg|avif|gif|svg)')
paths = set(asset.findall(hosted))
assert paths and not asset.search(offline)
assert all((site / path).is_file() for path in paths)
assert 'download="Character-Glass.html"' in hosted
preview = (site / 'spell-actions.html').read_text(encoding='utf-8')
assert all(f'href="#{n}"' in preview for n in range(61, 66))
assert set(asset.findall(preview)) <= paths
windows = (site / 'spell-windows.html').read_text(encoding='utf-8')
assert all(f'<option value="{n}">' in windows for n in (66, 71, 76, 81))
assert set(asset.findall(windows)) <= paths
choices = (site / 'spell-windows-2.html').read_text(encoding='utf-8')
assert all(f'<option value="{n}">' in choices for n in (86, 91, 96))
assert set(asset.findall(choices)) <= paths
scroll_gallery = (site / 'spell-scrolls.html').read_text(encoding='utf-8')
assert set(asset.findall(scroll_gallery)) <= paths
assert all(f"{n}:[" in scroll_gallery for n in range(101, 106))
power_gallery = (site / 'psionic-powers.html').read_text(encoding='utf-8')
for n in range(111, 116):
    assert f'<button>{n}</button>' in power_gallery
    assert (site / 'psionic-powers' / f'{n}.png').stat().st_size > 0
for release in (hosted, offline):
    for control in ('data-xp86-page', 'cg-settings91', 'data-cover96',
                    'sc10-browse', 'pick-book-spell', 'review-draft',
                    'panel("add-spell","+Spell")', 'data-selected-book96',
                    'data-acquire96="scroll"', 'creator-thief109', 'skills-roll109'):
        assert control in release, f'Missing window or filter: {control}'
    assert "'abilities-skills':creatorAbilitiesBody109" in release and 'cg-setup-cell' not in release
assert 'check("encounter","Avoid Surprise"' in hosted and 'cg-pixie-pick14' in hosted
batch = set()
for number in ('09', '10', '11', '12', '13', '14', '15', '16', '17', '18', '19', '20'):
    manifest = Path(__file__).resolve().parent.parent / f'artwork/monsters-{number}.json'
    group = json.loads(manifest.read_text(encoding='utf-8'))
    assert len(group) == 12
    batch.update(group)
marker = ' const portraits='
def get_portraits(html):
    return json.JSONDecoder().raw_decode(html, html.index(marker) + len(marker))[0]


portraits = get_portraits(hosted)
gallery = (site / 'monster-art.html').read_text(encoding='utf-8')
assert gallery.count('<li data-index=') == len(portraits)
assert set(asset.findall(gallery)) == {p['src'] for p in portraits.values()}
new_ids = {k for k, v in portraits.items() if v['src'] in batch}
assert len(new_ids) == len(batch) == 144
assert len({v['src'] for v in portraits.values()}) == 239
assert all(v['alt'] and v['caption'] for v in portraits.values())
assert len(portraits) == 239 and portraits.keys() == get_portraits(offline).keys()
for label, html in [('hosted', hosted), ('offline', offline)]:
    print(label, len(html.encode()), 'bytes,', len(portraits), 'portraits')
print(len(paths), 'unique assets')
if not chrome:
    raise RuntimeError('Chrome is required for the release checks')

# The test copy exposes only the Bestiary renderer. Load every illustration
# before the load event, including those normally shown only on selection.
probe = """<script>
window.addEventListener('load',async()=>{
 const finish=text=>{
   const out=document.createElement('output');
   out.id='glass-result';
   out.textContent=text;
   document.documentElement.replaceChildren(out);
 };
 try{
  if(!document.querySelector('#cg-tab-powers'))throw Error('Sheet did not open');
  const images=document.querySelectorAll('[data-check-image]');
  if(images.length!==EXPECTED_COUNT)throw Error('Portrait count '+images.length);
  for(const img of images){
   if(!img.complete||!img.naturalWidth)throw Error('Missing image '+img.id);
   if(img.hasAttribute('data-check-size')&&(img.naturalWidth!==540||img.naturalHeight!==720))
     throw Error('Wrong image size '+img.id);
  }
  const reader=window.glassTestReader;
  const entries=reader.find('','');
  const ids=new Set(Array.from(images,img=>img.dataset.checkImage));
  let rows=0, illustrated=0, original=0;
  for(const e of entries){
   const card=reader.illustratedStats(e,'<dl><dt>Armor Class</dt></dl>');
   const hasImage=card.includes('data-portrait83');
   if(!hasImage||!ids.delete(e.id))throw Error('Illustration mismatch '+e.id);
   if(hasImage)illustrated++;
   const entry=reader.wrap(e,card), source=reader.wrap(e,card,true);
   if(entry.includes('Original art')!==source.includes('Original art'))throw Error('Source tabs '+e.id);
   if(entry.includes('Original art'))original++;
   rows+=e.records.length;
  }
  if(entries.length!==239||rows!==274||illustrated!==239||ids.size!==0||original!==38)
    throw Error('Bestiary totals '+[entries.length,rows,illustrated,original].join('/'));
  for(const style of ['cg-background49','cg-water-source-first54','cg-spell-portrait59','cg-scrolls10']){
    if(!document.getElementById(style))throw Error('Missing '+style);
  }
  const names=['I','I–II','I–III','I–IV','I–V','I–VI','I–VII','I–VIII','I–IX'];
  for(const [i,range] of names.entries()){
    const volumes=spellbookVolumes('Spellbook',i+1);
    if(volumes.name!=='Spellbook · Vol '+range||volumes.qty!==i+1||volumes.weightCn!==40)
      throw Error('Incorrect book stack at level '+(i+1));
  }
  if(typeof window.InventoryMerged?.addFromSpellbooks!=='function')throw Error('Spellbooks unavailable');
  const scrolls=CharacterGlassScrolls;
  const scroll=scrolls.draft({catalogId:'cg-spell-scroll'},null,false,sides=>sides===6?2:0);
  const entry={name:'Read Magic',level:1};
  scroll.entries=[{...entry,spent:true},{name:'Charm Person',level:1}];
  if(scrolls.normalize(scroll).entries.length!==2)throw Error('Scroll lost a spell');
  const found={...scroll,origin:'found',capacity:7,entries:Array(7).fill(entry)};
  if(scrolls.normalize(found).entries.length!==7)throw Error('Found scroll capacity');
  for(const bad of [{...scroll,entries:[...scroll.entries,entry]}, {...found,origin:'scribed'},
      {...scroll,type:'Priest',entries:[{...entry,level:8}]},
      {...scroll,entries:[{...entry,failed:true},entry]}]){
    let rejected=false;
    try{scrolls.normalize(bad)}catch{rejected=true}
    if(!rejected)throw Error('Invalid scroll accepted');
  }
  // Exercise the same catalogue and reader as the live sheet without adding an inventory item.
  const inv=window.InventoryMerged;
  const trialScroll=scrolls.draft({catalogId:'cg-spell-scroll'},null,false,()=>2);
  inv.openModal('Add spell scroll','<div id="item-page-scroll"></div>');
  const editor=document.getElementById('item-page-scroll');
  scrolls.editor(editor,trialScroll,false);
  await Promise.resolve();
  document.getElementById('cg-book-spell-preview').click();
  const first=document.querySelector('#cg-book-spell-results [data-action="read-book-spell"]');
  if(!first||!document.getElementById('cg-book-spell-letter'))throw Error('Scroll did not open the spell catalogue');
  first.click();
  const add=document.querySelector('#cg-spell-reader [data-action="pick-book-spell"]');
  if(!add||document.querySelector('#cg-spell-reader [data-action="learn-book-spell"]'))throw Error('Scroll reader actions');
  add.click();
  if(!editor.isConnected||trialScroll.entries[0]?.spellId!==first.dataset.id)throw Error('Scroll lost its catalogue selection');
  document.getElementById('sc10-browse').click();
  document.querySelector('[data-action="review-draft"]').click();
  if(!editor.isConnected||scrolls.normalize(trialScroll).entries.length!==1||trialScroll.capacity!==2)
    throw Error('Scroll draft changed on return');
  inv.closeModal();
  inv.addFromSpellbooks('book');
  const field=document.getElementById('cg-book-browse13');
  if(!field||field.value!=='')throw Error('Expected empty spellbook field');
  field.click();
  const pick=document.querySelector('#cg-book-spell-results [data-action="pick-book-spell"]');
  if(!pick?.querySelector('.spell-art')||pick.parentNode.querySelectorAll('button').length!==1)
    throw Error('Expected one illustrated spell button per row');
  pick.querySelector('.cg-rule-source').click();
  if(!field.isConnected||!field.value||field.value!==document.getElementById('cg-book-title11').value)
    throw Error('Book did not receive the chosen spell');
  document.getElementById('cg-book-clear13').click();
  if(field.value)throw Error('Book retained cleared spell');
  inv.closeModal();
  const app=window.SepiaMerged;
  const before=JSON.stringify(app.current().magic?.known);
  app.pickSpell(()=>{});
  const choice=document.querySelector('#cg-book-spell-results [data-action="pick-book-spell"]');
  if(!choice||!document.querySelector('[data-action="review-draft"]'))throw Error('Missing +Spell catalogue or collection');
  const record=CharacterGlassSpellCatalog.entry(choice.dataset.id);
  const preview=document.createElement('template');
  preview.innerHTML=app.ui310.renderPanel('books',record.id);
  const shelf=preview.content.querySelector('.cg-shelf72[data-selected-book96]');
  if(!shelf||shelf.dataset.selectedBook96!==record.id||shelf.querySelector('.cover96 strong').textContent!==record.name||
     !shelf.querySelector('.cover96 small').textContent.includes('Vol')||JSON.stringify(app.current().magic?.known)!==before)
    throw Error('Spellbooks preview changed the character or displayed a different spell');
  if(!shelf.querySelector('[data-acquire96="scroll"]'))throw Error('Missing scroll choice');
  const catalogue=document.getElementById('dialog'),results=document.getElementById('cg-book-spell-results');
  const returnPoint=results.scrollTop;
  choice.focus({preventScroll:true});
  choice.click();
  const selectedBook=document.getElementById('cg-book-choice');
  if(!selectedBook?.open||!catalogue.open||selectedBook.querySelector('[data-selected-book96]')?.dataset.selectedBook96!==record.id)
    throw Error('Book preview did not open over the catalogue');
  selectedBook.querySelector('header button').click();
  await new Promise(resolve=>selectedBook.addEventListener('close',resolve,{once:true}));
  if(!catalogue.open||!choice.isConnected||selectedBook.isConnected||results.scrollTop!==returnPoint||
     JSON.stringify(app.current().magic?.known)!==before)throw Error('Leaving the book lost the catalogue or changed the sheet');
  inv.closeModal();
  inv.addFromSpellbooks('scroll',record);
  const inscription=document.querySelector('#sc10-list li');
  if(!inscription?.textContent.includes(record.name)||!inscription.querySelector('button')||
     document.getElementById('cg-book-spell-results')||JSON.stringify(app.current().magic?.known)!==before)
    throw Error('Scroll did not receive the selected spell');
  inv.closeModal();
  // This disposable browser profile has its own empty vault.
  const mage=app.ensureCharacter();
  Object.assign(mage,{class:'mage',race:'human',level:4});
  mage.abilities.int=14;
  mage.mechanics.slotOverride='';
  mage.magic.known=[];
  mage.magic.study=[];
  app.persist();
  app.render();
  app.pickSpell(()=>{});
  if(document.getElementById('cg-book-spell-type').value!=='Magic-User'||
     document.getElementById('cg-book-spell-level').value!=='2'||
     !document.querySelector('#cg-book-spell-results .cg-book-spell-row[data-action="pick-book-spell"] .spell-art'))
    throw Error('Spell picker did not open at the highest castable spell level');
  const sortName=document.querySelector('#cg-book-spell-sort [data-column="name"]');
  const ledger=document.getElementById('cg-book-spell-rows');
  const ends=[ledger.firstElementChild,ledger.lastElementChild].map(row=>row.querySelector('strong').textContent);
  sortName.click();
  if(sortName.dataset.direction!=='descending'||ledger.querySelector('strong').textContent!==ends[1]||
     !ledger.querySelector('.cg-spell-tradition')||ledger.querySelector('.cg-spell-rank').textContent!=='2')
    throw Error('Spell ledger columns or sorting failed');
  inv.closeModal();
  const source=name=>CharacterGlassSpellCatalog.references(name).find(s=>s.edition==='OD&D'&&s.type==='Magic-User');
  const prompt=()=>document.getElementById('cg-study-book');
  const closeStudy=()=>new Promise(resolve=>{
   const d=prompt();
   d.addEventListener('close',resolve,{once:true});
   d.close();
  });
  inv.addCatalogueCopy(source('Animate Dead'));
  await Promise.resolve();
  if(!prompt()?.open||!prompt().textContent.includes('level 9')||!prompt().textContent.includes('10–40 hours')||
     !prompt().querySelector('details')?.textContent.includes('50 minutes')||prompt().querySelector('[data-study]'))
    throw Error('Fifth-level study gate or memorization time');
  await closeStudy();
  const invisible=source('Invisibility');
  inv.addCatalogueCopy(invisible);
  await Promise.resolve();
  const study=()=>prompt().querySelector('[data-study]');
  const roll=app.rules.die;
  const attempt=(number,manual=false)=>{
   if(!study().disabled)throw Error('Missing Read Magic confirmation');
   prompt().querySelector('#cg-read-magic').click();
   study().click();
   const work=app.current().magic.study[0]?.hours;
   if(!(work>=4&&work<=16))throw Error('Study time not retained');
   try{
    const field=prompt().querySelector('#cg-study-roll');
    if(!field||field.value!=='')throw Error('Expected an optional d100 roll');
    let rolls=0;
    app.rules.die=sides=>sides===100?(++rolls,number):roll(sides);
    if(manual){
     for(const invalid of ['0','1.5','101']){
      field.value=invalid;
      field.dispatchEvent(new Event('input'));
      study().click();
      if(!prompt().querySelector('[role="alert"]').textContent||rolls||app.current().magic.study[0]?.roll!=null)
       throw Error('Invalid manual study roll was accepted');
     }
     field.value=String(number);
     field.dispatchEvent(new Event('input'));
    }
    study().click();
    if(rolls!==(manual?0:1))throw Error('Incorrect number of automatic d100 rolls');
   }finally{app.rules.die=roll}
  };
  attempt(66);
  if(app.current().magic.known.length||app.current().magic.study[0].roll!==66)throw Error('Study failure');
  await closeStudy();
  const book=inv.getModel().state.items.find(i=>i.bookSpellId===invisible.id);
  const nativeId=CharacterGlassStudy.inspect(book);
  CharacterGlassStudy.open(nativeId);
  if(study()||!prompt().textContent.includes('level 5'))throw Error('Same-level retry');
  await closeStudy();
  app.current().level=5;
  app.persist();
  app.render();
  CharacterGlassStudy.open(nativeId);
  attempt(65,true);
  if(!prompt().textContent.includes('65 against 65%')||app.current().magic.known[0]?.studyBookId!==nativeId)
    throw Error('Entered d100 or source book lost');
  if(app.current().magic.known[0]?.publishedSpellId!==invisible.id||
     inv.getModel().state.items.filter(i=>i.name.includes('Invisibility')).length!==1)
    throw Error('Study duplicated the spellbook or failed to teach the spell');
  await closeStudy();
  // Learning, preparing and recovering a spell are separate actions.
  const pc=app.current(), snapshot=()=>JSON.stringify([app.current().magic.study,app.current().gameDate,app.current().sepia?.calendar]);
  if(pc.magic.prepared.length)throw Error('Study auto-prepared the spell');
  app.rules.prepareSpell(pc,app.state(),pc.magic.known[0].id);
  const [studyBook]=pc.inventory.splice(pc.inventory.findIndex(i=>i.id===nativeId),1);
  const duplicate=app.rules.copy(pc);
  duplicate.inventory.push({...studyBook,id:app.rules.uid()});
  let blocked=false;
  try{app.rules.prepareSpell(duplicate,app.state(),duplicate.magic.known[0].id)}
  catch(e){blocked=e.message.includes('spellbook')}
  if(!blocked)throw Error('An unrelated copy replaced the original study book');
  app.rules.castSpell(pc,app.state(),pc.magic.prepared[0].id);
  app.persist();
  app.render();
  const was=snapshot(), spent=()=>app.current().magic.prepared[0]?.spent;
  app.action('x22-spell-rest');
  const panel=()=>document.querySelector('[data-cg-recovery] .cg-rest66');
  if(!panel()?.textContent.includes('slept comfortably for eight hours and studied by light for ten minutes per memorized spell level'))
    throw Error('Memorization timing changed');
  panel().querySelector('[data-cancel66]').click();
  if(!spent())throw Error('Cancelled rest restored a spell');
  app.action('x22-spell-rest');
  if(!panel().textContent.includes('Missing spellbooks for Invisibility'))throw Error('Missing rest warning');
  panel().querySelector('[data-act="confirm"]').click();
  if(!spent()||app.current().magic.known[0]?.studyBookId!==nativeId)throw Error('Rest without a spellbook');
  app.current().inventory.push(studyBook);
  app.persist();
  app.render();
  app.action('x22-spell-rest');
  panel().querySelector('[data-act="confirm"]').click();
  if(spent()!==false||snapshot()!==was)throw Error('Rest modified study or date, or failed to restore');
  const abilities=document.getElementById('cg-attribute-catalog');
  for(const key of ['str','int','wis','dex','con','cha']){
   abilities.dispatchEvent(new CustomEvent('cg-inspect-score',{detail:key}));
   if(!abilities.open||!abilities.querySelector('li[class^="cg-effect-"]')||
       abilities.querySelector('.cg-effect-inactive ~ .cg-effect-active'))
     throw Error('Attribute effects out of order for '+key);
  }
  abilities.close();
  // The Powers panel is populated when its tab is selected.
  document.getElementById('cg-tab-powers').click();
  await Promise.resolve();
  const psionics = document.querySelector('#cg-powers-tab section[aria-label="Psionic Powers"]');
  const tracker = psionics?.querySelector('#cg-psionics-workspace iframe.sepia-psionics-frame');
  if(!tracker||!psionics.querySelector('[data-power-panel="psi"]')||psionics.querySelector('[data-power-panel="psi-tracker"]'))
    throw Error('Missing inline Psionic Powers controls');
  document.getElementById('cg-tab-skills').click();
  document.getElementById('cg-tab-powers').click();
  if(document.querySelector('#cg-psionics-workspace iframe')!==tracker)
    throw Error('Powers refresh replaced the psionic tracker');
  // The nested tracker loads when it first comes into view.
  tracker.scrollIntoView({block:'center'});
  for(let i=0;i<60 && !tracker.contentDocument?.querySelector('.power-tabs');i++)
    await new Promise(resolve=>setTimeout(resolve,50));
  const ledgerDoc = tracker.contentDocument;
  const powerTabs = [...ledgerDoc.querySelectorAll('.power-tabs [role="tab"]')];
  if(powerTabs.length!==6)throw Error('Expected six psionic tabs');
  const expandTracker = document.querySelector('#cg-psionics-expand');
  expandTracker.click();
  const trackerWindow = document.querySelector('.cg-psi112 .expanded .psi-window[role="dialog"]');
  const bounds = trackerWindow.getBoundingClientRect();
  if(Math.abs(bounds.left+bounds.width/2-innerWidth/2)>2 ||
     Math.abs(bounds.top+bounds.height/2-innerHeight/2)>2)
    throw Error('Expanded Psionic Powers is off center');
  const dial = ledgerDoc.querySelector('.strength-dial');
  if(!dial?.querySelector('canvas') || dial.textContent.includes('undefined') ||
     dial.querySelector('.attack strong').textContent !== dial.querySelector('.defense strong').textContent)
    throw Error('Missing or inconsistent psionic strength');
  expandTracker.click();
  if(trackerWindow.hasAttribute('role') || tracker.contentDocument!==ledgerDoc)
    throw Error('Closing Psionic Powers did not restore the inline tracker');
  const recoveryHours=ledgerDoc.querySelector('#recovery-form input');
  recoveryHours.value='2.5';
  for(const tab of powerTabs){
    tab.click();
    const target=ledgerDoc.getElementById(tab.getAttribute('aria-controls'));
    if(tab.getAttribute('aria-selected')!=='true'||!target?.getClientRects().length||
       ledgerDoc.querySelectorAll('[role="tabpanel"]:not([hidden])').length!==1)
      throw Error('Psionic tab did not select a single panel '+tab.id);
  }
  powerTabs[5].dispatchEvent(new KeyboardEvent('keydown',{key:'ArrowRight',bubbles:true}));
  if(powerTabs[0].tabIndex!==0||!recoveryHours.isConnected||recoveryHours.value!=='2.5')
    throw Error('Psionic tabs lost keyboard navigation or recovery draft');
  // Exercise the Glass editor using only disposable profile records.
  const psi110 = app.current().psi;
  Object.assign(psi110,{enabled:true,attack:8,attackMax:10,defense:4,defenseMax:6,
    disciplines:[{id:'t1',name:'Mind Thrust',pool:'attack',cost:2},{id:'t2',name:'Mind Blank',pool:'defense',cost:1}]});
  app.panel('psi','t2');
  const psiControl=selector=>document.querySelector('#modal-root .cg-psi110 '+selector);
  if(psiControl('.psi-detail h3')?.textContent!=='Mind Blank')throw Error('Wrong selected discipline');
  psiControl('[data-act="psi110-select"]').click();
  if(psiControl('.psi-detail h3')?.textContent!=='Mind Thrust')throw Error('Discipline selection failed');
  psiControl('[data-act="psi-use"]').click();
  if(app.current().psi.attack!==6||app.current().psi.defense!==4)throw Error('Psionic use spent the wrong amount');
  psiControl('[data-act="psi110-recover"]').click();
  psiControl('#recover-attack').value='9';
  psiControl('[data-act="psi-recovered"]').click();
  if(app.current().psi.attack!==10||!psiControl('.psi-detail'))throw Error('Psionic recovery did not cap and return');
  if(document.querySelector('#cg-psionics-workspace iframe')!==tracker)throw Error('Psionics lost the tracker');
  finish('GLASS_CHECK_OK');
 }catch(e){finish('GLASS_CHECK_FAILED '+e.message)}
});
</script>""".replace('EXPECTED_COUNT', str(len(portraits)))
handler = partial(SimpleHTTPRequestHandler, directory=str(site))
with ThreadingHTTPServer(('127.0.0.1', 0), handler) as server:
    threading.Thread(target=server.serve_forever, daemon=True).start()
    for mode, html, width, height in [('hosted', hosted, 1200, 909), ('offline', offline, 390, 844)]:
        images = []
        for key, item in get_portraits(html).items():
            assert re.fullmatch(r'[a-z0-9-]+', key)
            check = ' data-check-size' if key in new_ids or key == 'heavy-horses' else ''
            images.append(f'<img hidden id="qa-{key}" data-check-image="{key}"{check} src="{item["src"]}">')
        with TemporaryDirectory() as temp:
            page = (site if mode == 'hosted' else Path(temp)) / 'glass-test.html'
            url = f'http://127.0.0.1:{server.server_port}/{page.name}' if mode == 'hosted' else page.as_uri()
            try:
                top, end = html.rsplit('</body>', 1)
                top = top.replace('const sourceReader83=', 'const sourceReader83=window.glassTestReader=', 1)
                page.write_text(top + ''.join(images) + probe + '</body>' + end, encoding='utf-8')
                result = subprocess.run([chrome, '--headless', '--disable-dev-shm-usage',
                    '--no-first-run', '--disable-background-networking', '--user-data-dir='+temp+'/profile',
                    f'--window-size={width},{height}', '--virtual-time-budget=20000', '--dump-dom', url],
                    capture_output=True, timeout=120)
                if result.returncode or b'<output id="glass-result">GLASS_CHECK_OK</output>' not in result.stdout:
                    print(result.stderr[-900:], result.stdout[:400])
                    raise RuntimeError(mode + ' browser check failed')
                print(mode, 'sheet opened, all portraits loaded, 239 entries and 274 stat rows verified, volume counts, scroll limits, catalogue selection, +Spell preview, scroll draft, spellbook study and memorization recovery passed')
            finally:
                page.unlink(missing_ok=True)
    server.shutdown()
