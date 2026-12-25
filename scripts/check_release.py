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
import time
from urllib.request import build_opener, ProxyHandler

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
 const finish=text=>{document.title=text};
 document.title='Testing portraits and Bestiary';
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
  document.title='Testing scrolls and spellbooks';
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
  document.title='Testing spell study';
  // This disposable browser profile has its own empty vault.
  const mage=app.ensureCharacter();
  Object.assign(mage,{name:'Glass Mage',class:'mage',race:'human',level:4});
  Object.assign(mage.abilities,{int:14,wis:13,cha:14});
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
  document.title='Testing Powers';
  // The Powers panel is populated when its tab is selected.
  document.getElementById('cg-tab-powers').click();
  await Promise.resolve();
  const psionics = document.querySelector('#cg-powers-tab section[aria-label="Psionic Powers"]');
  const tracker = psionics?.querySelector('#cg-psionics-workspace iframe.sepia-psionics-frame');
  if(!tracker||!psionics.querySelector('#cg-psionics-awaken')||psionics.querySelector('[data-power-panel="psi-tracker"]'))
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
  // A fresh sheet must never spend the standalone example character's points.
  if (!ledgerDoc.querySelector('#abilities [data-action="setup-sheet"]') || ledgerDoc.querySelector('.strength-dial'))
    throw Error('Expected sheet-specific psionic setup');
  {
    const toggle=psionics.querySelector('#cg-psionics-toggle');
    if(toggle.getAttribute('aria-expanded')!=='true')throw Error('Psionics must start expanded');
    toggle.click();
    if(tracker.offsetHeight||toggle.getAttribute('aria-expanded')!=='false')throw Error('Psionics did not collapse');
    psionics.querySelector('#cg-psionics-awaken').click();
    const wizard=document.querySelector('#cg-awaken[open]');
    if(!wizard||!tracker.offsetHeight||tracker.contentDocument!==ledgerDoc)
      throw Error('Awaken lost the original tracker');
    const ignore=wizard.querySelector('[data-path=ignore]');
    if(ignore?.textContent!=='Ignore Requirements')throw Error('Missing override on ineligible sheet');
    ignore.click();
    if(!wizard.querySelector('[data-check=override] input[name=roll]'))throw Error('Override did not reach Psychic Potential');
    wizard.querySelector('[data-path=back]').click();
    if(!wizard.querySelector('[data-path=ignore]')||ledgerDoc.querySelector('.strength-dial'))
      throw Error('Backing out of the override changed eligibility');
    wizard.querySelector('header button').click();
  }
  document.title='Testing Awaken';
  // The setup dialog belongs to the sheet viewport, including in the phone layout.
  {
   const launch=ledgerDoc.querySelector('#abilities [data-action="setup-sheet"]');
   launch.click();
   await new Promise(resolve=>setTimeout(resolve,100));
   const setup=document.querySelector('#cg-psychic-potential[open]');
   const rect=setup.getBoundingClientRect();
   if(Math.abs(rect.left+rect.width/2-innerWidth/2)>1||Math.abs(rect.top+rect.height/2-innerHeight/2)>1||
      rect.left<0||rect.top<0||rect.right>innerWidth+1||rect.bottom>innerHeight+1)
     throw Error('Set Psychic Potential must fit the sheet viewport');
   const form=setup.querySelector('form'), {potential,forceQualification}=form.elements;
   if(form.checkValidity())throw Error('Blank potential accepted');
   forceQualification.click();
   if(potential.required||!form.checkValidity())throw Error('Missing option to roll potential');
   forceQualification.click();
   if(!potential.required)throw Error('Potential must be required after disabling Force Qualification');
   for(const value of [0,3.5,101]){
    potential.value=value;
    if(form.checkValidity())throw Error('Invalid potential accepted');
   }
   setup.querySelector('.potential-actions [data-dismiss]').click();
   if(setup.open||ledgerDoc.querySelector('.strength-dial'))throw Error('Canceled setup changed strength');
   launch.click();
   const retry=document.querySelector('#cg-psychic-potential[open] form');
   retry.elements.potential.value=37;
   retry.elements.helm.click();
   retry.requestSubmit();
   if(document.querySelector('#cg-psychic-potential[open]')||!ledgerDoc.querySelector('.strength-dial')?.textContent.includes('114'))
    throw Error('Psychic Potential or Helm bonus did not save');
   // Completing a miss must record the level once and leave Psychic Potential untouched.
   const wizardButton=psionics.querySelector('#cg-psionics-awaken');
   const stage=()=>document.querySelector('#cg-awaken[open]');
   wizardButton.click();
   stage().querySelector('[data-path=advance]').click();
   stage().querySelector('input[name=roll]').value='100';
   stage().querySelector('[type=submit]').click();
   stage().querySelector('header button').click();
   await new Promise(resolve=>setTimeout(resolve,60));
   wizardButton.click();
   if(!stage().textContent.includes('Resume level'))throw Error('Awaken did not keep the pending level');
   stage().querySelector('[data-path=advance]').click();
   if(!stage().querySelector('[data-advancement-form=finish]'))throw Error('A missed gain did not go to review');
   stage().querySelector('[type=submit]').click();
   stage().querySelector('header button').click();
   await new Promise(resolve=>setTimeout(resolve,60));
   wizardButton.click();
   if(stage().querySelector('[data-path=advance]')||!stage().textContent.includes('114'))
     throw Error('Completed Awaken check was repeated or changed strength');
   stage().querySelector('header button').click();
  }
  // Bind a disposable ledger fixture to the level 5 Magic-User used by this check.
  const W=tracker.contentWindow, model=W.SepiaPsionicsModel;
  const src=window.SepiaPsionicsBridge.activeCharacter(), fixture=model.initialState();
  const linked=fixture.characters[0];
  linked.example=false;
  linked.sepiaLink={vaultId:src.vaultId,characterId:src.id,intelligence:src.intelligence,wisdom:src.wisdom,charisma:src.charisma};
  document.title='Testing Invisibility';
  // A separate fighter exercises Invisibility without changing the Magic-User fixture.
  {
    const fighter=model.createCharacter({name:src.name,classId:'fighter',level:src.level,potential:90,sepiaLink:linked.sepiaLink});
    fighter.powers.push({id:'fighter-invisibility',level:1});
    const value=JSON.stringify({version:1,activeId:fighter.id,characters:[fighter]});
    W.localStorage.setItem(model.storageKey,value);
    W.dispatchEvent(new W.StorageEvent('storage',{key:model.storageKey,newValue:value}));
    const openHidden=()=>{
      ledgerDoc.querySelector('[data-action="use-power"][data-key="fighter-invisibility"]').click();
      const view=document.querySelector('#cg-invisibility[open]');
      if(!view||view.scrollWidth>view.clientWidth+1)throw Error('Invisibility window missing or too wide');
      view.querySelector('[data-step="1"]').click();
      view.querySelector('[data-review]').click();
      if(view.querySelector('[data-submit]').disabled||view.querySelector('[data-submit] [data-cost]').textContent!=='4')
        throw Error('Invisibility duration did not update the review');
      return view;
    };
    const saved=()=>JSON.parse(W.localStorage.getItem(model.storageKey)).characters[0];
    const before=model.strength(saved()).current;
    const cancelView=openHidden();
    cancelView.querySelector('[data-back]').click();
    cancelView.querySelector('[data-dismiss]').click();
    if(model.strength(saved()).current!==before)throw Error('Canceling Invisibility spent points');
    const confirmView=openHidden();
    confirmView.querySelector('[data-note]').click();
    confirmView.querySelector('textarea').value='Slip past the gate';
    confirmView.querySelector('[data-submit]').click();
    if(confirmView.open||model.strength(saved()).current!==before-4||JSON.stringify(saved().journal).split('Slip past the gate').length!==2)
      throw Error('Invisibility did not save the cost and note once');
  }
  const newValue=JSON.stringify(fixture);
  // Write from the tracker frame so a queued second storage event cannot reset a live encounter.
  W.localStorage.setItem(model.storageKey,newValue);
  W.dispatchEvent(new W.StorageEvent('storage',{key:model.storageKey,newValue}));
  // Exercise the same gold PNGs from the hosted packs and from the embedded offline document.
  const symbolImages=[];
  const checkSymbols = (scope, selector, count) => {
    const marks=[...scope.querySelectorAll(selector)];
    const urls=marks.map(mark=>mark.getAttribute('href'));
    if(marks.length!==count||new Set(urls).size!==count||urls.some(url=>!url||url==='undefined'))
      throw Error('Missing or repeated symbols for '+selector);
    for(const mark of marks){
      const img=mark.ownerDocument.createElement('img');
      img.src=new URL(mark.getAttribute('href'),mark.baseURI).href;
      symbolImages.push(img);
    }
  };
  const powerTabs = [...ledgerDoc.querySelectorAll('.power-tabs [role="tab"]')];
  const panels = ['abilities','advancement','combat','monsters','journal'];
  if(powerTabs.length!==panels.length||powerTabs.some((tab,i)=>tab.getAttribute('aria-controls')!==panels[i]))
    throw Error('Unexpected psionic tab order');
  if(ledgerDoc.querySelector('#tracker-character')||psionics.querySelector('#cg-psionics-expand')||
     psionics.querySelector('#cg-psionics-manage')||powerTabs[4].textContent.trim()!=='Record'||
     psionics.querySelector('#cg-psionics-awaken').textContent.trim()!=='Awaken'||
     !document.querySelector('#cg-powers-tab [data-power-panel="custom-power-edit26"]')?.textContent.includes('+ Magic Ability')||
     powerTabs[0].getBoundingClientRect().bottom>ledgerDoc.querySelector('.app-shell').getBoundingClientRect().top+1)
    throw Error('Incorrect inline Powers controls');
  if(psionics.querySelector('.psi-guide,#cg-psionics-guide,#cg-psionics-settings')||
     powerTabs[0].textContent.trim()!=='Powers'||
     new Set(powerTabs.map(t=>t.querySelector('svg').innerHTML)).size!==panels.length)
    throw Error('Unexpected psionic header or tab symbols');
  const iconScale=W.matchMedia('(max-width:800px)').matches?2.2:3.1;
  for(const tab of powerTabs){
    const side=parseFloat(W.getComputedStyle(tab).fontSize)*iconScale;
    const icon=tab.querySelector('svg');
    if(Math.abs(icon.clientWidth-side)>1||Math.abs(icon.clientHeight-side)>1||tab.scrollWidth>tab.clientWidth+1)
      throw Error('Incorrect psionic tab icon size or clipped label on '+tab.id);
  }
  checkSymbols(ledgerDoc,'.power-tabs [role="tab"] svg image',panels.length);
  if(ledgerDoc.querySelector('#tracker-options,#tracker-edit,#power-tab-combat-modes') ||
     ledgerDoc.querySelector('#abilities [data-action="learn"]')?.textContent.trim()!=='+Power')
    throw Error('Unexpected tracker options, Modes tab or learn action');
  const dial = ledgerDoc.querySelector('#abilities > #strength .strength-dial');
  if(ledgerDoc.querySelector('#power-tab-strength')||!dial?.closest('#strength')?.nextElementSibling?.contains(ledgerDoc.querySelector('#abilities-title'))||
     !dial.querySelector('canvas') || dial.textContent.includes('undefined') ||
     dial.querySelector('.attack strong').textContent !== dial.querySelector('.defense strong').textContent)
    throw Error('Missing or inconsistent psionic strength');
  const recoveryHours=ledgerDoc.querySelector('#recovery-form input');
  recoveryHours.value='2.5';
  for(const tab of powerTabs){
    tab.click();
    const target=ledgerDoc.getElementById(tab.getAttribute('aria-controls'));
    if(tab.getAttribute('aria-selected')!=='true'||!target?.getClientRects().length||
       ledgerDoc.querySelectorAll('[role="tabpanel"]:not([hidden])').length!==1)
      throw Error('Psionic tab did not select a single panel '+tab.id);
  }
  powerTabs[4].dispatchEvent(new KeyboardEvent('keydown',{key:'ArrowRight',bubbles:true}));
  if(powerTabs[0].tabIndex!==0||!recoveryHours.isConnected||recoveryHours.value!=='2.5')
    throw Error('Psionic tabs lost keyboard navigation or recovery draft');
  // A nested tracker must yield at its boundary and preserve drafts on return.
  const powersPane = document.getElementById('cg-powers-tab');
  const sheetPowers = document.getElementById('cg-tab-powers');
  const backToSpells = powersPane.querySelector('[data-return-book="known"]');
  const trackerShell = ledgerDoc.querySelector('.app-shell');
  if(tracker.contentWindow.getComputedStyle(trackerShell).scrollbarWidth!=='none'||getComputedStyle(powersPane).scrollbarWidth!=='none'||
     tracker.contentWindow.getComputedStyle(trackerShell).overscrollBehaviorY!=='auto'||
     psionics.querySelector('.psi-window').offsetHeight>=powersPane.clientHeight)
    throw Error('Psionics trapped scrolling or covered the whole Powers tab');
  powersPane.scrollTop=powersPane.scrollHeight;
  powersPane.dispatchEvent(new Event('scroll'));
  if(!backToSpells||getComputedStyle(backToSpells).visibility!=='visible'||
     backToSpells.getBoundingClientRect().top<powersPane.getBoundingClientRect().top)
    throw Error('No visible way back to the spell books');
  backToSpells.click();
  if(powersPane.scrollTop!==0)throw Error('Spell shortcut did not return to the spell books');
  powersPane.scrollTop=powersPane.scrollHeight;
  sheetPowers.click();
  if(powersPane.scrollTop!==0)throw Error('Reselecting Powers stranded the user in psionics');
  powersPane.scrollTop=powersPane.scrollHeight;
  document.getElementById('cg-tab-skills').click();
  sheetPowers.click();
  if(powersPane.scrollTop!==0||!recoveryHours.isConnected||recoveryHours.value!=='2.5')
    throw Error('Returning to Powers lost spells or the recovery draft');
  tracker.scrollIntoView({block:'center'});
  document.title='Testing psionic combat';
  // Exercise the illustrated tabs using the linked ledger in both distributions.
  const inLedger=selector=>ledgerDoc.querySelector(selector);
  if(!inLedger('#abilities .ability-arch [data-action="use-power"]') || !inLedger('#combat #combat-modes .mode-columns')||inLedger('#abilities .mode-columns') ||
     !inLedger('#advancement .gain-crystal') || !inLedger('#advancement [value="next"]') ||
     !inLedger('#combat .duel-pools') || !inLedger('#monsters .creature-book'))
    throw Error('Psionic tab layout missing');
  const cards=[...ledgerDoc.querySelectorAll('#abilities .ability-arch>img')];
  if(!cards.length||new Set(cards.map(img=>img.src)).size!==cards.length)
    throw Error('Psionic abilities must have distinct art');
  powerTabs[2].click();
  const pools = ledgerDoc.querySelectorAll('#combat .duel-pool');
  const opponentLink = pools[1]?.querySelector('a[href="#monsters"]');
  if(pools.length!==2 || !pools[0].textContent.includes(src.name) || !opponentLink ||
     inLedger('#combat [data-combat-jump],#combat #encounter-history,#combat #encounter-start') ||
     inLedger('#combat-modes .mode-columns').getBoundingClientRect().top<pools[0].getBoundingClientRect().bottom)
    throw Error('Unexpected combat layout or mismatched sheet');
  opponentLink.click();
  if(!inLedger('#monsters [data-encounter-form="start"]')?.getClientRects().length)
    throw Error('Opponent bar did not open setup in Monsters');
  powerTabs[2].click();
  const modeImages=[...ledgerDoc.querySelectorAll('#combat-modes .mode-card > img')];
  if(modeImages.length<2||new Set(modeImages.map(img=>img.src)).size!==modeImages.length)
    throw Error('Attack and defense modes need individual illustrations');
  await Promise.all(modeImages.map(img=>img.decode()));
  checkSymbols(ledgerDoc,'#combat-title svg image',1);
  if(!inLedger('#combat-modes .matrix-reference #combat-lookup')?.getClientRects().length||
     inLedger('#combat-modes details.matrix-reference')||!inLedger('.mode-group .pill').textContent.includes('known'))
    throw Error('Unexpected Modes controls or hidden combat matrix');
  const checkModeNames=grid=>{
    const modes=[...grid.querySelectorAll('th[title]')];
    if(modes.length!==10||modes.some(th=>th.textContent.trim()!==th.title))throw Error('Expected full mode names in Matrix B');
  };
  modeImages[0].click();
  const modePreview=inLedger('.mode-picker:not([hidden]) [data-pick-mode="B"]');
  if(!modePreview)throw Error('Mode card did not open its chooser');
  modePreview.click();
  const attackChoice=inLedger('#combat-lookup select[name=attack]');
  if(attackChoice.value!=='B'||inLedger('.mode-picker:not([hidden])'))throw Error('Mode preview did not update the matrix');
  attackChoice.value='A';
  attackChoice.dispatchEvent(new Event('change',{bubbles:true}));
  const situations = [...ledgerDoc.querySelectorAll('#combat-lookup input[type="radio"][name="matrix"]')];
  if(situations.length!==3||inLedger('#combat-lookup select[name="matrix"]'))
    throw Error('Expected all three combat situations as radio buttons');
  for(const value of ['A','special','B']){
    const radio=situations.find(input=>input.value===value);
    radio.click();
    const table=inLedger('[data-lookup-matrix] [data-combat-matrix]');
    if(!radio.checked||table?.dataset.combatMatrix!==value||!table.querySelector('table')?.getClientRects().length)
      throw Error('Incorrect matrix for '+value);
    if(value==='B'){
      checkModeNames(table);
      const hit=table.querySelector('.combat-matrix-cell');
      if(!hit||table.querySelectorAll('.combat-matrix-axis').length!==2||
         [...hit.closest('tbody').rows].some(row=>!row.cells[hit.cellIndex].classList.contains('duel-column')))
        throw Error('Expected Matrix B to highlight both axes');
    }
    if(value==='A'){
      const effects=[...table.querySelectorAll('.matrix-effect button')];
      if(effects.length!==10)throw Error('Missing Matrix A effect');
      for(const effect of effects){
        const tip=ledgerDoc.getElementById(effect.getAttribute('aria-describedby'));
        effect.focus();
        if(!tip||tip.hidden||tip.getAttribute('role')!=='tooltip'||!tip.textContent.trim())
          throw Error('Missing explanation for '+effect.textContent);
        effect.blur();
        if(!tip.hidden)throw Error('Effect explanation remained open');
      }
    }
  }
  inLedger('#combat-modes [data-action="use-mode"]').click();
  if(powerTabs[3].getAttribute('aria-selected')!=='true'||!inLedger('#encounter-start')?.open||
     inLedger('#duel-tab-initiative,#duel-tab-tools'))
    throw Error('Choosing a mode without an opponent did not open Monsters');
  powerTabs[3].click();
  const profilePicker=inLedger('#monsters .creature-page select');
  profilePicker.value='shedu';
  profilePicker.dispatchEvent(new Event('change',{bubbles:true}));
  if(!/shedu/i.test(inLedger('.creature-book figcaption').textContent) ||
     !inLedger('.creature-page [name="forceQualification"]').disabled)
    throw Error('Changing the creature profile left stale details');
  // A live exchange has a single matrix. A non-psionic lookup must preserve both combatants.
  const opponentSetup=inLedger('#monsters [data-encounter-form="start"]');
  const opponentFields=opponentSetup.elements;
  opponentFields.kind.value='psionic';
  opponentFields.kind.dispatchEvent(new Event('input',{bubbles:true}));
  opponentFields.namedItem('name').value='Test opponent';
  opponentFields.strength.value='87';
  opponentFields.potential.value='22';
  opponentSetup.requestSubmit();
  const fighterNames=()=>[...ledgerDoc.querySelectorAll('.duel-pool strong')].map(el=>el.textContent.trim());
  if(!inLedger('#combat [data-encounter-form="declare"]')||!fighterNames().includes(src.name)||!fighterNames().includes('Test opponent'))
    throw Error('Encounter did not match the active sheet and opponent');
  for (const value of ['A','special','B']){
    inLedger('#combat-lookup input[name=matrix][value="'+value+'"]').click();
    const grids=[...ledgerDoc.querySelectorAll('#combat [data-combat-matrix]')];
    if(grids.length!==1||grids[0].dataset.combatMatrix!==value||!grids[0].getClientRects().length ||
       !!grids[0].closest('[data-encounter-matrix]')!==(value!=='A'))
      throw Error('Incorrect live or preview matrix for '+value);
    if(value==='B')checkModeNames(grids[0]);
    if(value==='B')checkSymbols(grids[0],'th svg image',10);
  }
  inLedger('.duel-pool a[href="#monsters"]').click();
  const opponentEdit=inLedger('#monsters [data-encounter-form="opponent"]');
  if(!opponentEdit)throw Error('Missing active opponent after matrix lookup: '+ledgerDoc.querySelector('#monsters')?.innerText.slice(0,180));
  opponentEdit.elements.namedItem('name').value='Updated opponent';
  opponentEdit.requestSubmit();
  if(!fighterNames().includes('Updated opponent'))throw Error('Monsters did not update the live opponent');
  inLedger('[data-action="encounter-end"]').click();
  powerTabs[4].click();
  const draftNote=inLedger('#journal-note textarea');
  const sampleNote='Glass <check> & journal';
  draftNote.value=sampleNote;
  draftNote.dispatchEvent(new Event('input',{bubbles:true}));
  powerTabs[0].click();
  powerTabs[4].click();
  if(inLedger('#journal-note textarea').value!==sampleNote)throw Error('Journal draft lost on tab change');
  inLedger('#journal-note').requestSubmit();
  if(!inLedger('.journal-days li').textContent.includes(sampleNote)||inLedger('#journal-note textarea').value)
    throw Error('Journal note did not save');
  document.title='Testing learned powers and level checks';
  // The duration strip uses the live pool and writes one journal entry on confirmation.
  powerTabs[0].click();
  inLedger('[data-action="learn"]').click();
  const deck=document.querySelector('#cg-learn-deck[open]');
  const tkChoice=deck?.querySelector('select[name=id]');
  if(!tkChoice||deck.scrollWidth>deck.clientWidth+1)throw Error('Learn ability deck missing or too wide');
  tkChoice.value='magic-user-telekinesis';
  tkChoice.form.requestSubmit();
  await Promise.resolve();
  inLedger('[data-action="use-power"][data-key="magic-user-telekinesis"]').click();
  const tk=document.querySelector('#cg-telekinesis[open]');
  if(!tk||tk.scrollWidth>tk.clientWidth+1)throw Error('Telekinesis layout missing or too wide');
  const tkTurns=tk.querySelector('[name="turns"]');
  const tkSlider=tk.querySelector('[type="range"]');
  const tkSave=tk.querySelector('[type="submit"]');
  tkTurns.value='1.5';
  tkTurns.dispatchEvent(new Event('input'));
  if(!tkSave.disabled)throw Error('Partial Telekinesis turns permitted');
  tkSlider.value='2';
  tkSlider.dispatchEvent(new Event('input'));
  if(tkTurns.value!=='2'||tkSave.disabled||!tk.querySelector('[data-cost]').textContent.startsWith('6 points'))
    throw Error('Telekinesis cost or duration out of sync');
  tk.querySelector('[aria-controls="cg-tk-notes"]').click();
  tk.querySelector('textarea').value='Lift portcullis';
  tkSave.click();
  powerTabs[4].click();
  const tkJournal=inLedger('.journal-days').textContent;
  if(tk.open||tkJournal.split('Lift portcullis').length!==2)throw Error('Telekinesis note did not save once');
  powerTabs[1].click();
  inLedger('.gain-next [value="next"]').click();
  const gainDialog=()=>document.querySelector('#cg-level-orbit[open]');
  const orbit=gainDialog();
  if(!orbit||orbit.scrollWidth>orbit.clientWidth+1||!orbit.querySelector('[data-advancement-form="gain"]'))
    throw Error('Psionic level check did not start in the sheet viewport');
  const gainBox=orbit.getBoundingClientRect();
  if(Math.abs(gainBox.left+gainBox.width/2-innerWidth/2)>1||Math.abs(gainBox.top+gainBox.height/2-innerHeight/2)>1)
    throw Error('Level up check is not centered');
  const odds=orbit.querySelector('.orbit-chance strong').textContent;
  const resultInput=orbit.querySelector('input[name="roll"]');
  if(odds!=='36%'||resultInput.value)throw Error('Incorrect level 6 odds or prefilled d100');
  const orbitRates=orbit.querySelector('details');
  if(orbitRates.open)throw Error('Gain rates should open on demand');
  orbitRates.querySelector('summary').click();
  if(!orbitRates.querySelector('.advancement-band-selected').offsetWidth)
    throw Error('Missing gain rate for current Psychic Potential');
  resultInput.value='101';
  resultInput.form.requestSubmit();
  if(!orbit.open||resultInput.validity.valid)throw Error('Out-of-range d100 accepted');
  resultInput.value='36';
  resultInput.dispatchEvent(new Event('input',{bubbles:true}));
  orbit.querySelector('[data-dismiss]').click();
  const resumeDialog=()=>document.querySelector('#cg-level-resume[open]');
  const paused=resumeDialog();
  if(gainDialog()||!paused||paused.scrollWidth>paused.clientWidth+1 ||
     paused.querySelector('.resume-chance')?.textContent!=='36%' ||
     paused.querySelector('[data-resume]')?.textContent!=='Resume level 6 check' ||
     [...paused.querySelectorAll('.resume-track span')].map(el=>el.textContent).join(',')!=='2,3,4,5,6')
    throw Error('Resume level up did not match the staged check');
  const pauseBox=paused.getBoundingClientRect();
  if(Math.abs(pauseBox.left+pauseBox.width/2-innerWidth/2)>1||Math.abs(pauseBox.top+pauseBox.height/2-innerHeight/2)>1)
    throw Error('Resume level up is not centered');
  paused.querySelector('summary').click();
  if(!paused.querySelector('.advancement-band-selected')?.offsetWidth)throw Error('Missing current rate on resume');
  paused.querySelector('[data-dismiss]').click();
  if(resumeDialog()||gainDialog())throw Error('Dismiss left a level-up dialog open');
  inLedger('[data-action="resume-gain"]').click();
  resumeDialog().querySelector('[data-resume]').click();
  const retry=gainDialog()?.querySelector('input[name="roll"]');
  if(!retry||retry.value!=='36')throw Error('Closing the check lost the staged roll');
  retry.form.requestSubmit();
  if(resumeDialog()||gainDialog()||!inLedger('.advancement-staged').textContent.includes('Rolled 36 against 36% · success'))
    throw Error('Manual d100 did not resolve at the threshold');
  const guidedDeck=document.querySelector('#cg-learn-deck[open]');
  if(!guidedDeck?.querySelector('[data-draw]'))throw Error('Expected a guided ability draw');
  guidedDeck.querySelector('[data-dismiss]').click();
  if(!inLedger('[data-action=resume-learn]'))throw Error('Missing ability choice after closing the deck');
  const rates=inLedger('#advancement > details#advancement-rates');
  const gainTable=rates.querySelector('table');
  if(rates.open||gainTable.offsetWidth)throw Error('Gain table must start collapsed');
  rates.querySelector('summary').click();
  const panelStyle=tracker.contentWindow.getComputedStyle(rates.parentElement);
  const available=rates.parentElement.clientWidth-parseFloat(panelStyle.paddingLeft)-parseFloat(panelStyle.paddingRight);
  if(!gainTable.offsetWidth||rates.offsetWidth>available+1||
     (available>720&&Math.abs(rates.offsetWidth-available/2)>1))
    throw Error('Unexpected Psychic Potential table width');
  rates.querySelector('summary').click();
  if(gainTable.offsetWidth)throw Error('Gain table failed to collapse');
  powerTabs[0].click();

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
  document.title='Testing Character Creator';
  // Exercise the actual Creator actions in this disposable profile.
  {
   const find=s=>document.querySelector('#modal-root '+s);
   const action=id=>find('[data-creator-action97="'+id+'"]');
   const move=id=>action(id).click();
   const enter=(selector,value)=>{
    const field=find(selector);
    field.value=value;
    field.dispatchEvent(new Event('change',{bubbles:true}));
   };
   const originals=app.state().characters.map(c=>c.id);
   app.action('new');
   move('new');
   if(find('.cg-race-panel select')||!find('.cg-human-psi'))throw Error('Expected Human buttons and psionic eligibility');
   checkSymbols(find('.creator-race98'),'h4:first-of-type + ul > li > svg image',5);
   find('.cg-race-options [data-race-choice="elf"]').click();
   if(find('.cg-human-psi')||app.current().race!=='elf')throw Error('Race button did not switch');
   find('.cg-race-options [data-race-choice="human"]').click();
   move('forward');move('forward');move('forward');move('roll-abilities98');
   for(const k of ['int','wis','cha'])enter('[data-creator-ability97="'+k+'"]',14);
   move('forward');
   if(!find('.cg-psi-check')||action('psi-test'))throw Error('Incorrect eligibility below 15');
   move('back');enter('[data-creator-ability97="wis"]',15);move('forward');
   if(!action('forward').disabled)throw Error('Unresolved psionics check');
   enter('#cg-psi-roll',91);move('psi-test');
   enter('#cg-psi-roll','00');move('psi-potential');
   move('forward');
   if(app.current().creator97.step!=='appearance')throw Error('Expected appearance after psionics');
   move('back');
   const result=app.current().creator97.awakening;
   if(result.roll!==91||result.potential!==100||action('psi-test')||action('psi-potential'))
     throw Error('Incorrect or repeatable psionics check');
   const keep=app.current().id;
   app.action('new');move('new');
   const deleted=app.current().id;
   move('drafts');
   find('.cg-draft-trash').click();
   const select=find('[data-creator-id97="'+deleted+'"]').closest('.creator-draft-row97').querySelector('[data-draft-check]');
   select.click();find('[data-draft-delete]').click();find('[data-draft-cancel]').click();
   if(!app.state().characters.some(r=>r.id===deleted))throw Error('Cancel deleted a draft');
   find('[data-draft-delete]').click();find('[data-draft-delete]').click();
   const ids=app.state().characters.map(r=>r.id);
   if(ids.includes(deleted)||![...originals,keep].every(id=>ids.includes(id))||
     !app.state().deletedCharacters46.some(r=>r.sheet.id===deleted))throw Error('Incorrect draft recovery set');
  }
  {
   const find=s=>document.querySelector('#modal-root '+s);
   const move=id=>find('[data-creator-action97="'+id+'"]').click();
   const enter=(key,value,lesson=false)=>{
    const field=find('[data-'+(lesson?'ninja-training':'creator-field97')+'="'+key+'"]');
    field.value=value;
    field.dispatchEvent(new Event('change',{bubbles:true}));
   };
   app.action('new');
   move('new');
   move('forward');
   enter('class','ninja');
   enter('ninja-clan','shijima');
   if(app.current().deity!=='Yama')throw Error('Missing clan patron');
   enter('ninja-clan','lotus');
   move('forward');
   if(app.current().class!=='ninja'||app.current().deity||app.current().x.alignment!=='Evil'||
      app.current().culture!=='Jurai / Juranese')throw Error('Incorrect Ninja identity');
   move('forward');
   move('roll-abilities98');
    const intelligence=find('[data-creator-ability97="int"]');
    intelligence.value=15;
    intelligence.dispatchEvent(new Event('change',{bubbles:true}));
    move('forward');
    if(app.current().creator97.step!=='ninja-training')throw Error('Expected separate Ninja training');
   for (const [key,value] of [['weapon','Tonfa'],['0-feat',6],['1-feat',7],['2-feat',1],
     ['2-detail','Ash-Pike Giantslayers'],['3-table',2],['3-feat',5]]) enter(key,value,true);
   move('forward');
    const record=(value,id)=>{
      const field=find('#cg-psi-roll');
      if(!field)throw Error('Missing Ninja psionics roll for '+id);
      field.value=value;
      move(id);
    };
    record(91,'psi-test');
    record(37,'psi-potential');
    move('back');
    move('forward');
    if(find('#cg-psi-roll')||app.current().creator97.awakening?.potential!==37)throw Error('Ninja lost Psychic Potential');
    move('forward');
   move('back');
   move('forward');
   const ninja=app.current();
   if(ninja.creator97.step!=='appearance'||ninja.inventory.filter(i=>i.ninjaGrant&&i.name==='Tonfa').length!==1||
      !window.NinjaTraining.summary(ninja.ninja).includes('Slide Along Rope'))throw Error('Missing Ninja training or duplicate weapon');
    move('forward');
    move('age-roll108');
    const age=app.current().creator97.age108?.current?.years;
    if(!(age>=14&&age<=20))throw Error('Expected a random Young Adult starting age for Ninja');

    app.action('new');
    move('new');move('forward');
    enter('class','ninja');enter('ninja-clan','iga');
    move('forward');move('forward');move('roll-abilities98');
    move('forward');
    for(const [key,value] of [['weapon','Tonfa'],['0-feat',4],['1-feat',2],['2-feat',2],['3-table',6],['3-feat',14]])
      enter(key,value,true);
    move('forward');
    if(document.activeElement!==find('[data-creator-field97="ninja-aim"]')||
       find('#ninja-training-error').hidden||!find('.creator-save97').hidden)
      throw Error('Expected Iga undertaking guidance at the field');
    enter('ninja-aim','Return the stolen seal to the elder.');
    move('forward');
    if(app.current().creator97.step!=='psionics'||!app.current().ninja.undertaking)
      throw Error('Expected Iga training to lead to psionics');
  }
  document.title='Testing gold symbols';
  await Promise.all(symbolImages.map(img=>img.decode()));
  finish('GLASS_CHECK_OK');
 }catch(e){finish('GLASS_CHECK_FAILED '+(e.stack||e.message))}
});
</script>""".replace('EXPECTED_COUNT', str(len(portraits)))

def check_browser(mode, url, profile, width, height):
    # Wait for the actual dialogs, lazy iframe and image decodes. A virtual-time
    # DOM snapshot can finish before Chrome delivers the closing animation frame.
    # Only read the tab title from this fresh browser's loopback target list.
    local = build_opener(ProxyHandler({}))
    active_port = profile / 'DevToolsActivePort'
    last = 'starting Chrome'
    with subprocess.Popen([chrome, '--headless', '--disable-dev-shm-usage',
                           '--no-first-run', '--disable-background-networking',
                           '--remote-debugging-address=127.0.0.1', '--remote-debugging-port=0',
                           f'--user-data-dir={profile}', f'--window-size={width},{height}', url],
                          stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL) as browser:
        try:
            deadline = time.monotonic() + 120
            while time.monotonic() < deadline:
                if browser.poll() is not None:
                    raise RuntimeError(f'Chrome exited ({browser.returncode}) while {last}')
                time.sleep(0.2)
                try:
                    port = active_port.read_text().splitlines()
                    if not port or not port[0].isdecimal():
                        continue
                    with local.open(f'http://127.0.0.1:{port[0]}/json/list', timeout=3) as response:
                        tabs = json.load(response)
                except OSError:
                    continue
                for tab in tabs:
                    if tab.get('type') != 'page' or tab.get('url','').split('#')[0] != url:
                        continue
                    title = tab.get('title','')
                    if title == 'GLASS_CHECK_OK':
                        return
                    if title.startswith('GLASS_CHECK_FAILED'):
                        raise RuntimeError(f'{mode} {last}: {title}')
                    if title.startswith('Testing ') and last != title:
                        last = title
                        print(mode, title, flush=True)
            raise TimeoutError(f'{mode} timed out while {last}')
        finally:
            browser.terminate()
            try:
                browser.wait(timeout=5)
            except subprocess.TimeoutExpired:
                browser.kill()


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
                check_browser(mode, url, Path(temp) / 'profile', width, height)
                print(mode, 'sheet opened, all portraits loaded, 239 entries and 274 stat rows verified, volume counts, scroll limits, catalogue selection, +Spell preview, scroll draft, spellbook study and memorization recovery passed')
            finally:
                page.unlink(missing_ok=True)
    server.shutdown()
