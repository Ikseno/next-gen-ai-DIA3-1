const pptxgen = require('pptxgenjs');
const { applyTheme } = require(process.env.APPLY_THEME || './apply_theme.js');
const THEME = { name: 'TD3 Ledger', headFontFace: 'Cambria', bodyFontFace: 'Calibri',
  colors: { dk1:'1F2A37', lt1:'FFFFFF', dk2:'3E4C59', lt2:'EEF1F4', accent1:'1F6F78', accent2:'D98E04', accent3:'2E7D4F', accent4:'B23A3A', accent5:'8A96A3', accent6:'5B4B8A', hlink:'1F6F78', folHlink:'5B4B8A' } };
const pres = new pptxgen(); pres.layout = 'LAYOUT_WIDE';
pres.theme = { headFontFace: THEME.headFontFace, bodyFontFace: THEME.bodyFontFace };
pres.title = 'TD3 - Quantifying and deciding'; pres.author = 'DIA3 sub-group (slides: Dorian)';
const C = pres.SchemeColor;
const OK='2E7D4F', BAD='B23A3A', ABS='8A96A3', INK='1F2A37';
pres.defineSlideMaster({ title:'TitleOnly', background:{color:'FFFFFF'}, margin:[0.4,0.5,0.4,0.5],
  objects:[
    {placeholder:{options:{name:'title',type:'title',x:0.5,y:0.3,w:12.3,h:0.75,fontSize:30,bold:true,color:C.text1,valign:'middle'},text:''}},
    {placeholder:{options:{name:'kicker',type:'body',x:0.5,y:1.02,w:12.3,h:0.4,fontSize:14,italic:true,color:C.accent1,valign:'top'},text:''}},
    {text:{text:'TD3 Next-Generation AI · DIA3 · replay of TD1/TD2 traces + day model (no new calls) · prices: td3/data/day-prices.csv',options:{x:0.5,y:7.05,w:10.5,h:0.3,fontSize:10,color:'8A96A3'}}},
  ], slideNumber:{x:12.3,y:7.05,w:0.5,h:0.3,fontSize:10,color:'8A96A3'} });

// ---------- data ----------
const cases=['C01','C04','C05','C06','C07','C20','C03','C12','C13','C14','C02','C08','C09','C10','C11','C15','C16','C17','C18','C19'];
const fam=['period','','','','','','product','','','','age','','','','','combined','','','',''];
const models=[
 ['gpt-oss-120b (Groq)','✓✓✓✓✓✓✓✓✓✓✓✓✓✓✓✓✓✓✓✓','20','0.33 / 0.71'],
 ['gpt-oss-20b (Groq)','✓✓✓✓✓✓✓✓✓✓✗✗✓✓✗✓✓✓✓✓','17','0.17 / 0.36'],
 ['north-mini-code:free','✓✓✓✓✓✓✓✓✓✓✗✗✗✗S✗✓✗✗*','12','N/A'],
 ['qwen3.8-27b (Groq)','✓✓✓✓✓✓✓✓✓✓✓✓✗✗✓✗✓✗✓✗','15','0.80 / 4.00'],
 ['dots-3-note-preview:free','✓✓✓✓✓✓✓✓✓✓✓✗✗✗✓✓✗✓✗✓','15','N/A'],
 ['DAY: ling-3.0-flash-sante:free','✓✓✓✓✓✓✓✓✓✓✓✓✓✓✓✓✓✓✗✗','18','N/A (no endpoint)'],
];
const hdr=(t,o={})=>({text:t,options:Object.assign({bold:true,color:'FFFFFF',fill:{color:INK},align:'center',fontSize:10},o)});
function cell(ch){ const m={'✓':['✓',OK],'✗':['✗',BAD],'S':['SQL✗',BAD],'*':['✓*','D98E04'],'·':['·',ABS],'A':['abst',ABS]}[ch];
  return {text:m[0],options:{color:m[1],bold:true,align:'center',fontSize:m[0].length>2?8:12}}; }

// ---------- slide 1 ----------
let s=pres.addSlide({masterName:'TitleOnly'});
s.addText('Models compared on the 20 questions',{placeholder:'title'});
s.addText('Every model gets the 6 period and 4 product questions right; all failures are on age or combined questions; the day model fails only C18, C19',{placeholder:'kicker'});
let rows=[[hdr('Model',{align:'left'}),...cases.map(c=>hdr(c,{fontSize:9})),hdr('x of 20'),hdr('USD / 1M tok in / out')]];
for(const [n,str,sc,pr] of models){ const day=n.startsWith('DAY');
  rows.push([{text:n,options:{bold:day,fontSize:10,color:INK,fill:day?{color:'FBF1DC'}:undefined}},...[...str].map(cell),
    {text:sc+' of 20',options:{bold:true,align:'center',fontSize:11,color:INK}},{text:pr,options:{align:'center',fontSize:10,color:INK}}]); }
s.addTable(rows,{x:0.5,y:1.55,w:12.3,colW:[2.35,...Array(20).fill(0.405),0.85,1.0],border:{type:'solid',pt:0.5,color:'D5DBE1'},fontFace:'Calibri',rowH:0.36});
// cause cards
const cards=[
 ['Cause of failures','0 failures on the 10 period and product questions. Errors come from the age rule: completed age to the day (C02, C08, C09), age at order time (C10, C18) and empty filters that return 0 (C09, C19 day model).'],
 ['Access ≠ wrong answer','6 HTTP 429 (20b C20; qwen C16–C20) recovered on attempt 2: they count as attempts at 0 USD. Only invalid answer: north C11 (SQL✗). ✓* north C19 = right value, wrong age test.'],
 ['Dated prices','Groq 120b, 20b, qwen: 2026-12-02 (day prices; 120b and 20b raised vs 2026-10-05). north, dots: N/A (2026-10-14, free route only). Day model: N/A, no endpoint (2026-12-02). N/A ≠ 0.'],
];
cards.forEach((c,i)=>{ const x=0.5+i*4.2;
  s.addShape(pres.shapes.ROUNDED_RECTANGLE,{x,y:4.6,w:3.9,h:2.25,fill:{color:'EEF1F4'},line:{color:'EEF1F4'},rectRadius:0.08,objectName:'card'+i});
  s.addText(c[0],{x:x+0.2,y:4.72,w:3.5,h:0.4,fontSize:16,bold:true,color:C.accent1,isTextBox:true,margin:0});
  s.addText(c[1],{x:x+0.2,y:5.17,w:3.5,h:1.6,fontSize:12,color:INK,isTextBox:true,margin:0,valign:'top'}); });
s.addNotes('Sources: td1/results/pivot-td1.md and model-question-comparison-en.csv (final attempt per cell, real calls 2026-10-21); td3/data/traces-day-model.csv (replay, run 2026-09-25, 18 of 20, wrong C18 25290 vs 62480 and C19 0 vs 1990); td3/data/day-prices.csv. Legend: ✓ correct, ✗ wrong value, SQL✗ invalid SQL, ✓* correct value with a wrong age rule. 20 questions = an observation, not a general ranking.');

// ---------- slide 2 ----------
s=pres.addSlide({masterName:'TitleOnly'});
s.addText('Quorum 2-of-3 and the wrong consensus',{placeholder:'title'});
s.addText('Replacing the TD2 panel with 120B + 20B + Ling removes the wrong consensus and 3 abstentions in this replay',{placeholder:'kicker'});
const qTD2='✓✓✓✓✓✓✓✓✓✓✓✓✗A✓A✓A✓✓', qDAY='✓✓✓✓✓✓✓✓✓✓✓✓✓✓✓✓✓✓✓✓';
rows=[[hdr('Vote (k = 2, n = 3)',{align:'left'}),...cases.map(c=>hdr(c,{fontSize:9})),hdr('right / wrong / abst.')]];
rows.push([{text:'Without day model\n120b + north + qwen (TD2)',options:{fontSize:10,color:INK}},...[...qTD2].map(cell),{text:'16 / 1 / 3',options:{bold:true,align:'center',fontSize:12,color:INK}}]);
rows.push([{text:'With day model\n120b + 20b + ling (day)',options:{fontSize:10,bold:true,color:INK,fill:{color:'FBF1DC'}}},...[...qDAY].map(cell),{text:'20 / 0 / 0',options:{bold:true,align:'center',fontSize:12,color:INK}}]);
s.addTable(rows,{x:0.5,y:1.55,w:12.3,colW:[2.6,...Array(20).fill(0.425),1.2],border:{type:'solid',pt:0.5,color:'D5DBE1'},fontFace:'Calibri',rowH:[0.36,0.55,0.55]});
// wrong consensus panel
s.addShape(pres.shapes.ROUNDED_RECTANGLE,{x:0.5,y:3.35,w:6.0,h:3.5,fill:{color:'F8E5E5'},line:{color:'F8E5E5'},rectRadius:0.08,objectName:'wrongPanel'});
s.addText('Wrong consensus: C09',{x:0.75,y:3.5,w:5.5,h:0.45,fontSize:18,bold:true,color:BAD,isTextBox:true,margin:0});
s.addText([
 {text:'north = 0, qwen = 0 → 2 votes → 0 delivered',options:{bullet:true,breakLine:true}},
 {text:'Reference 487 980 (120b had it right, outvoted)',options:{bullet:true,breakLine:true}},
 {text:'Both age filters kept no row: an empty SUM returns 0, so two models agreed on the same wrong value',options:{bullet:true,breakLine:true}},
 {text:'With the day panel: 120b, 20b and ling all return 487 980',options:{bullet:true}}],
 {x:0.75,y:4.05,w:5.5,h:2.7,fontSize:14,color:INK,isTextBox:true,margin:0,paraSpaceAfter:6,valign:'top'});
s.addShape(pres.shapes.ROUNDED_RECTANGLE,{x:6.8,y:3.35,w:6.0,h:3.5,fill:{color:'E3F0F1'},line:{color:'E3F0F1'},rectRadius:0.08,objectName:'detectPanel'});
s.addText('What would have detected it',{x:7.05,y:3.5,w:5.5,h:0.45,fontSize:18,bold:true,color:C.accent1,isTextBox:true,margin:0});
s.addText([
 {text:'Empty-filter check: inspect rows before summing; verify the filter before delivering a zero',options:{bullet:true,breakLine:true}},
 {text:'Deterministic reference query on age families (completed-age window)',options:{bullet:true,breakLine:true}},
 {text:'Abstentions C10, C15, C17 (no value reached 2 votes) are not detected errors: they go to an analyst',options:{bullet:true,breakLine:true}},
 {text:'k = 2 is the threshold, not the number of votes obtained',options:{bullet:true}}],
 {x:7.05,y:4.05,w:5.5,h:2.7,fontSize:14,color:INK,isTextBox:true,margin:0,paraSpaceAfter:6,valign:'top'});
s.addNotes('Sources: vote_k_sur_n (TD2 pair A) replayed on TD1 values (td1/results/model-question-comparison-en.csv) and td3/data/traces-day-model.csv. TD2 panel: C09 values [487980, 0, 0] -> 0 wrong; C10 [558980, 0, 119410], C15 [168680, 314020, 0], C17 [258180, 0, 248490] -> abstain. Day panel 20 of 20: the errors of 20b (C02, C08, C11) and ling (C18, C19) never coincide. Optional 3-of-5 (five TD1 models): 17 / 0 / 3 (abstains C08, C09, C10). Cause of C09 / detection: td2/B-consensus/C09. Day-model lines are replayed, not today traffic.');

// ---------- slide 3 ----------
s=pres.addSlide({masterName:'TitleOnly'});
s.addText('Recommended configuration',{placeholder:'title'});
s.addText('Revenue figure shown to a customer: one wrong figure costs 200 USD, so errors drive the decision, not tokens',{placeholder:'kicker'});
// left: config + check
s.addShape(pres.shapes.ROUNDED_RECTANGLE,{x:0.5,y:1.55,w:4.1,h:5.3,fill:{color:'1F2A37'},line:{color:'1F2A37'},rectRadius:0.08,objectName:'recoCard'});
s.addText('Routing rule pairC-v2.2, customer use',{x:0.75,y:1.7,w:3.6,h:0.75,fontSize:17,bold:true,color:'FFFFFF',isTextBox:true,margin:0});
s.addText([
 {text:'F1 period / F3 product: 2-of-3 quorum of distinct makers',options:{bullet:true,breakLine:true}},
 {text:'Age families: value delivered only if equal to the deterministic reference query',options:{bullet:true,breakLine:true}},
 {text:'Unverified filter or check failure → abstain; check the fallback model in the same way',options:{bullet:true,breakLine:true}},
 {text:'20 of 20 right, 0 wrong, 0 abstentions',options:{bullet:true,bold:true,color:'F2C14E'}}],
 {x:0.75,y:2.5,w:3.65,h:2.9,fontSize:13,color:'FFFFFF',isTextBox:true,margin:0,paraSpaceAfter:6,valign:'top'});
s.addText('Error 200 USD · abstention 2 USD (team assumptions, decision.md)',{x:0.75,y:5.6,w:3.65,h:1.1,fontSize:12,italic:true,color:'CADCE0',isTextBox:true,margin:0,valign:'top'});
// cost table
const r=(a,o={})=>a.map((t,i)=>({text:t,options:Object.assign({fontSize:11,color:INK,align:i?'center':'left'},o)}));
rows=[[hdr('Configuration',{align:'left'}),hdr('API-equiv. USD / question'),hdr('Real spend USD / question'),hdr('Wrong · abst.'),hdr('Total USD / question')],
 r(['gpt-oss-120b alone','0.00040','N/A','0 · 0 of 20','0.0004']),
 r(['gpt-oss-20b alone','0.00021','N/A','3 · 0 of 20','30.00']),
 r(['TD2 quorum (120b, north, qwen)','N/A · sub. 0.00145','N/A','1 · 3 of 20','N/A (≥ 10.30)']),
 r(['Day quorum (120b, 20b, ling)','N/A · sub. 0.00060','N/A','0 · 0 of 20','N/A (+0)']),
 r(['Routing rule, customer ★','N/A · sub. 0.00067','N/A','0 · 0 of 20','N/A (+0)'],{bold:true,fill:{color:'FBF1DC'}})];
s.addTable(rows,{x:4.9,y:1.55,w:7.9,colW:[2.45,1.6,1.15,1.2,1.5],border:{type:'solid',pt:0.5,color:'D5DBE1'},fontFace:'Calibri',rowH:0.4});
// tipping / interval / limits cards
const c3=[
 ['Tipping point','20B vs 120B: E* = (0.007902870 − 0.004169180)/3 = 0.00124456 USD/error. Below: 20B; above: 120B. At E = 200 USD, 120B wins among single models.'],
 ['95 % interval','0/20 errors → Wilson 95%: 0–16.1%. Upper bound × $200 = $32.23/question for both 120B and routing. Keep SQL checks; routing savings not proven.'],
 ['Not covered','20 non-independent bench questions, not traffic; references exist only here; day model replayed; routing chosen in-sample; no guaranteed error bound.'],
];
c3.forEach((c,i)=>{ const x=4.9+i*2.7;
  s.addShape(pres.shapes.ROUNDED_RECTANGLE,{x,y:4.3,w:2.5,h:2.55,fill:{color:'EEF1F4'},line:{color:'EEF1F4'},rectRadius:0.08,objectName:'c3card'+i});
  s.addText(c[0],{x:x+0.15,y:4.4,w:2.2,h:0.4,fontSize:15,bold:true,color:C.accent1,isTextBox:true,margin:0});
  s.addText(c[1],{x:x+0.15,y:4.83,w:2.2,h:1.95,fontSize:11,color:INK,isTextBox:true,margin:0,valign:'top'}); });
s.addNotes('Formula: total = API-equivalent call cost per question + (wrong / 20) x 200 + (abstentions / 20) x 2. Call cost = (input x input price + output x output price) / 1e6 with td3/data/day-prices.csv (2026-12-02): 120b 0.33/0.71, 20b 0.17/0.36, qwen 0.80/4.00. 120b alone: 12814 in, 5175 out -> 0.0079029 USD / 20 = 0.00040. 20b alone: 12814 in, 5530 out (21 attempts, 1 HTTP 429 at 0) -> 0.0041692 / 20 = 0.00021. N/A when a member has no price (north, dots, ling); the subtotal is not the configuration cost and is not projected. Real spend N/A: Groq cost_native empty and no dated free-plan proof. Tipping point: (0.007902870 - 0.004169180)/3 = 0.001244563333 USD/error. Below it 20B is cheaper; above it 120B is cheaper among the two single models at fixed observed frequencies. At 200 USD/error, their observed API-plus-risk costs are 30.000208459 and 0.0003951435 USD/question. Wilson 95% upper for 0/20 is 0.1611301255; 200 times this is 32.2260251 USD/question in error penalty for both 120B and customer routing. At separate upper bounds, 20B error penalty is 72.0846592 USD/question; 120B remains cheaper in this stress comparison, not a proof of statistical dominance. SQL verification and abstention remain the policy; routing superiority is not established because full costs and residual risks are unknown. After withdrawal: routing 12 correct, 8 abstentions, 0 wrong; observed penalty 0.80 USD/question. Sources: td3/analysis/analysis.md and td3/slides/slide3-sources.md.');

(async()=>{ await pres.writeFile({fileName:require('path').join(__dirname,'../slides/slides.pptx')}); await applyTheme(require('path').join(__dirname,'../slides/slides.pptx'),THEME); console.log('ok'); })();
