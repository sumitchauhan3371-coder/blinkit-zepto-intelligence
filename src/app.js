const $=s=>document.querySelector(s);
const E=engine(DATA,RULES,MODEL),colors=['#05836a','#7751d4'],{brands,topics}=E;
const num=v=>Number(v).toLocaleString('en-US'),pct=v=>(v*100).toFixed(1)+'%',pp=v=>(v*100).toFixed(1)+' pp';
const date=(s,k=0)=>{const d=new Date(s+'T00:00Z');d.setUTCDate(d.getUTCDate()+k);return d.toLocaleDateString('en-GB',{day:'numeric',month:'short',timeZone:'UTC'})};
const esc=s=>s.replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;');
const paths={
 overview:'M3 3h7v7H3z M14 3h7v7h-7z M3 14h7v7H3z M14 14h7v7h-7z',
 topics:'M21 12a9 9 0 0 1-9 9H3l2-4a9 9 0 1 1 16-5M8 10h8m-8 4h5',
 alerts:'M3 13h4l3-9 4 16 3-10 2 3h3',
 lab:'M8 3h8M10 3v7l-6 9q-1 2 2 2h12q3 0 2-2l-6-9V3M8 14h8',
 model:'M4 19V5M4 19h16M8 15v-3m5 3V6m5 9V9',
 info:'M21 12a9 9 0 1 0-18 0 9 9 0 0 0 18 0M12 11v5m0-9v.3',
 date:'M5 5h14q2 0 2 2v12q0 2-2 2H5q-2 0-2-2V7q0-2 2-2M7 3v4m10-4v4M3 10h18',
 down:'m6 9 6 6 6-6',export:'M12 3v12m-5-5 5 5 5-5M4 15v4q0 1 2 1h12q2 0 2-1v-4',
 idea:'M9 18h6M10 21h4M9 15c0-2-4-3-4-7a7 7 0 0 1 14 0c0 4-4 5-4 7z',close:'M6 6l12 12M6 18 18 6'};
const icon=(k,n=19)=>`<svg width="${n}" height="${n}" fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-linecap="round" stroke-linejoin="round" stroke-width="1.8" aria-hidden="true"><path d="${paths[k]}"/></svg>`;
const alerts=DATA.signals.filter(x=>x.flag).sort((a,b)=>b.week.localeCompare(a.week)||a.p-b.p);
const pages={overview:'Overview',topics:'Complaints',alerts:'Weekly alerts',lab:'Review lab',model:'Model results'};
const legend=()=>`<div class="legend">${brands.map((b,i)=>`<span class="key"><i class="swatch" style="--c:${colors[i]}"></i>${b}</span>`).join('')}</div>`;
const table=(cols,rows)=>`<div class="wrap"><table><thead><tr>${cols.map(c=>'<th>'+c+'</th>').join('')}</tr></thead><tbody>${rows.map(row=>'<tr>'+row.map(v=>'<td>'+v+'</td>').join('')+'</tr>').join('')}</tbody></table></div>`;
const note=(title,txt,btn='')=>`<div class="note">${icon('idea',23)}<div><b>${title}</b><p>${txt}</p></div>${btn}</div>`;
const pick=(id,items,sel,ico,label)=>`<label class="pick">${icon(ico,17)}<select id="${id}" aria-label="${label}">${items.map(([k,n])=>`<option value="${k}" ${sel==k?'selected':''}>${n}</option>`).join('')}</select>${icon('down',16)}</label>`;
const choices=(attr,opts,sel)=>`<div class="choice">${opts.map((v,i)=>`<button data-${attr}="${i}" aria-pressed="${sel===i}">${v}</button>`).join('')}</div>`;
const bars=(v,i)=>`<div class="track"><i style="--c:${colors[i]};--w:${pct(v)}"></i></div>`;
const stat=(title,value,desc)=>`<div class="panel"><div class="small">${title}</div><div class="score">${value}</div><p class="desc">${desc}</p></div>`;
const levels=['Negative','Mixed','Positive'];
let last=11,S=E.subset(),page='overview',metric=0,scope='All',sort=0,group=0,draft='',dialogTopic=null;
const gapStats=()=>[...S.stats].sort((a,b)=>Math.abs(b.delta)-Math.abs(a.delta));
const byVolume=()=>[...S.stats].sort((a,b)=>b.shares[0]+b.shares[1]-a.shares[0]-a.shares[1]);
const titleFor=s=>`${s.name} · ${pp(Math.abs(s.delta))} gap`;
const topicLink=s=>`<button data-topic="${topics.indexOf(s)}" class="textlink">${s}</button>`;
function spark(a,i){
 const yy=a.map(w=>w.Low/w.Reviews),lo=Math.min(...yy),hi=Math.max(...yy);
 const points=yy.map((v,j)=>[3+j*171/(a.length-1),50-43*(v-lo)/(hi-lo||1)].join(',')).join(' ');
 return `<svg class="spark" aria-hidden="true" viewBox="0 0 180 62" preserveAspectRatio="none"><defs><linearGradient id="g${i}" x2="0" y2="1"><stop stop-color="${colors[i]}" stop-opacity=".22"/><stop offset="1" stop-color="${colors[i]}" stop-opacity="0"/></linearGradient></defs><polygon points="3,62 ${points} 174,62" fill="url(#g${i})"/><polyline points="${points}" stroke="${colors[i]}" stroke-width="2.5" stroke-linejoin="round" fill="none" vector-effect="non-scaling-stroke"/><circle cx="174" cy="${points.split(' ').pop().split(',')[1]}" r="4" fill="${colors[i]}"/></svg>`;
}
function brandCard(a,i){
 return `<article class="panel"><div class="row"><div class="flex name"><span class="logo ${i?'z':''}" aria-hidden="true">${i?'z':'b'}</span>${brands[i]}</div><span class="count">${num(a.Reviews)} reviews</span></div>
 <div class="val"><div class="metric"><div class="value">${pct(a.Low/a.Reviews)}</div><div class="desc">1–2 star reviews</div></div>${spark(S.by[i],i)}</div>
 <div class="sep"><span><b>${num(a.Low)}</b> low ratings</span><span>Average rating &nbsp;<b>${(a.Stars/a.Reviews).toFixed(2)}</b> <span class="star">★</span></span></div></article>`;
}
function plot(node,series,stars=false,desc='Low rating share'){
 const width=Math.max(283,node.clientWidth),h=Math.max(205,node.clientHeight||width/2);
 const W=width-60,H=h-43,sz=width<390?11:12;
 const ys=series.flat(),step=stars?.5:(Math.max(...ys)-Math.min(...ys)>.34?.1:.05);
 const low=Math.max(0,Math.floor((Math.min(...ys)-step*.15)/step)*step),high=Math.min(stars?5:1,Math.ceil((Math.max(...ys)+step*.15)/step)*step);
 const X=j=>38+j/(series[0].length-1)*W,Y=v=>12+H*(1-(v-low)/(high-low||1)),fmt=v=>stars?v.toFixed(2):pct(v);
 let body='';
 for(let v=low;v<high+.0001;v+=step){
   body+=`<line x1="38" x2="${W+38}" y1="${Y(v)}" y2="${Y(v)}" stroke="#dce6e4" stroke-dasharray="4 4"/><text x="29" y="${Y(v)+4}" text-anchor="end">${stars?v.toFixed(1):Math.round(100*v)+'%'}</text>`;
 }
 series.forEach((arr,i)=>{
   body+=`<polyline points="${arr.map((v,j)=>X(j)+','+Y(v)).join(' ')}" fill="none" stroke-linejoin="round" stroke-linecap="round" stroke-width="2.8" stroke="${colors[i]}"/>`;
   arr.forEach((v,j)=>body+=`<circle r="4.2" cx="${X(j)}" cy="${Y(v)}" fill="white" stroke="${colors[i]}" stroke-width="2.4"/>`);
 });
 const tip=[];
 series[0].forEach((_,j)=>{
   const day=date(S.by[0][j].Week),dx=W/(series[0].length-1);
   if(j%Math.ceil(series[0].length/(width/59))===0)body+=`<text text-anchor="middle" x="${X(j)}" y="${H+38}">${day}</text>`;
   const txt=[day,...series.map((a,i)=>brands[i]+' · '+fmt(a[j]))];
   tip.push(txt.join('<br>'));
   body+=`<rect tabindex="0" role="img" aria-label="${txt.join(', ')}" x="${X(j)-Math.min(20,dx/2)}" y="0" width="${Math.min(40,dx)}" height="${H+17}" data-i="${j}" fill="transparent" class="hit"/>`;
 });
 node.innerHTML=`<svg viewBox="0 0 ${width} ${h}" fill="#597171" font-size="${sz}" role="group" aria-label="${desc} by week">${body}</svg><div class="tip" hidden></div>`;
 const tt=node.querySelector('.tip');
 node.querySelectorAll('.hit').forEach(el=>{
    const show=()=>{tt.innerHTML=tip[el.dataset.i];tt.hidden=false;tt.style.left=Math.max(0,Math.min(W-82,X(el.dataset.i)-60))+'px'};
    el.onpointerenter=el.onfocus=el.onclick=show;el.onblur=el.onpointerleave=()=>tt.hidden=true;
 });
}
function draw(){
 if($('#trend'))plot($('#trend'),S.by.map(a=>a.map(w=>metric===0?w.Low/w.Reviews:metric===1?w.High/w.Reviews:w.Stars/w.Reviews)),metric===2,['Low rating share','High rating share','Mean stars'][metric]);
 if($('#detail'))plot($('#detail'),S.by.map(a=>a.map(w=>w[dialogTopic]/w.Low)),false,dialogTopic);
}
function overview(){
 const s=gapStats()[0];
 return `<div class="duo">${S.all.map(brandCard).join('')}</div>
 <div class="wide"><article class="panel"><div class="head"><h2>Weekly trend</h2>${choices('metric',['1–2 stars','4–5 stars','Average'],metric)}</div>
 <p class="desc">${['Share of reviews with low ratings','Share of reviews with high ratings','Mean rating out of five stars'][metric]}</p>${legend()}<div class="chart" id="trend"><svg></svg></div></article>
 <article class="panel"><div class="head"><h2>Top complaints</h2><button class="link" data-go="topics">View all</button></div>
 <p class="desc">Share of low ratings mentioning each topic</p>${legend()}
 <div class="topiclist">${byVolume().slice(0,4).map(t=>`<button class="topic" data-topic="${topics.indexOf(t.name)}"><div class="row"><span>${t.name}</span><span class="twoval">${t.shares.map((v,i)=>`<span style="color:${colors[i]}">${pct(v)}</span>`).join('')}</span></div>${t.shares.map(bars).join('')}</button>`).join('')}</div></article></div>
 ${note('Largest gap · '+s.name,`${brands[+(s.delta<0)]} is higher by ${pp(Math.abs(s.delta))} in the share of low ratings mentioning this topic. ${s.action}`,`<button class="link" data-topic="${topics.indexOf(s.name)}">Inspect gap</button>`)}
 <article class="panel"><div class="head"><h2>Rating breakdown</h2></div>${table(['Brand','1–2 stars','3 stars','4–5 stars','Rival mentions','Preference cues'],S.all.map((v,i)=>[brands[i],...[v.Low,v.Mixed,v.High].map(x=>num(x)+' · '+pct(x/v.Reviews)),v.Rival,v.Preference]))}<div class="desc">Preference cues combine a rival name with comparison or switching language. They cannot confirm a switch.</div></article>`;
}
function complaints(){
 return `<div class="panel"><div class="head"><h2>Complaint mix</h2>${choices('sort',['Largest gap','Most common'],sort)}</div>
 <p class="desc">Select a topic for weekly data and an action to test. One review can mention several topics.</p>
 ${table(['Topic','Blinkit · '+num(S.all[0].Low),'Zepto · '+num(S.all[1].Low),'Higher share','Gap'],(sort?byVolume():gapStats()).map(t=>[topicLink(t.name),...t.shares.map((v,i)=>`${num(t.counts[i])} · <b>${pct(v)}</b>${bars(v,i)}`),t.delta===0?'Tie':brands[+(t.delta<0)],pp(Math.abs(t.delta))]))}</div>
 <div class="duo">${S.all.map((a,i)=>stat(brands[i]+' · Topic coverage',pct(a.Tagged/a.Low),num(a.Low-a.Tagged)+' low ratings had no match in the nine topic rules.')).join('')}</div>
 ${note('How to read the comparison','Each denominator is the number of 1–2 star reviews for that brand. A topic match identifies a mention, which may describe a symptom or a request. Percentages do not measure service failures per order.')}`;
}
function signals(){
 const inc=alerts.filter(r=>scope==='All'||r.brand===scope);
 const nxt=DATA.signals.filter(r=>r.actual==null&& (scope==='All'||r.brand===scope)).sort((a,b)=>(b.estimate-b.reference)-(a.estimate-a.reference));
 return `<div class="panel"><div class="head"><h2>${inc.length} potential spikes</h2>${pick('scope',['All',...brands].map(k=>[k,k==='All'?'Both brands':k]),scope,'alerts','Filter alerts')}</div>
 <p class="desc">Each week is compared with the preceding four weeks. These are leads for investigation. None passed a 5% false discovery rate check across all 126 comparisons.</p>
 ${table(['Week of','Brand','Topic','Mentions','Share','Prior 4 weeks','Increase','Adjusted p'],inc.map(r=>[date(r.week),r.brand,topicLink(r.topic),r.hits+' / '+r.total,pct(r.actual),pct(r.reference),'+'+pp(r.actual-r.reference),r.q.toFixed(3)]))}</div>
 <div class="panel"><div class="head"><h2>Historical forecast · 27 July – 2 August 2026</h2></div>
 <p class="desc">Projected share of each brand’s low ratings using data through 26 July. The four-week average is the simpler benchmark. Both are estimates.</p>
 ${table(['Topic','Brand','Last week','4-week average','Weighted forecast'],nxt.map(r=>[topicLink(r.topic),r.brand,pct(r.previous),pct(r.reference),pct(r.estimate)]))}</div>
 ${note('How the forecast performed',`Across both brands, the weighted estimate missed by ${pp(DATA.errors.estimate)} on average. Repeating the last week missed by ${pp(DATA.errors.previous)} and a four-week average missed by ${pp(DATA.errors.reference)}. The simpler average was marginally better. No future records were used to predict past weeks.`)}`;
}
const examples=['I was charged twice and the refund is still pending. Support closed my ticket.','Delivery late aayi aur refund nahi mila. Bahut kharab service.','बहुत अच्छा, सामान जल्दी आया।'];
function lab(){
 return `<div class="duo"><article class="panel"><h2><label for="review">Try a review</label></h2><textarea id="review" maxlength="4000" placeholder="Paste feedback here, or try an example below.">${esc(draft)}</textarea><div class="buttons"><button class="btn" id="score">Analyse review</button><button id="clear" class="secondary btn">Clear</button></div>
 <div class="stack" style="margin-top:25px"><h3>Written examples</h3><div class="buttons">${['English','Hinglish','Hindi'].map((l,i)=>`<button class="btn secondary" data-example="${i}">${l}</button>`).join('')}</div><p class="desc">Your text stays in this tab. The model uses English with a small Hindi and Hinglish phrase dictionary. Unrecognised words are ignored.</p></div></article>
 <article class="panel" id="prediction" aria-live="polite"><h2>Text prediction</h2><p class="desc" style="margin-top:10px">Analyse a review to see the predicted rating category, relevant terms and topic matches.</p></article></div>
 ${note('Using the output','The rating estimate comes from a text model. The topic model learned from earlier keyword matches. It can suggest a topic even when a phrase is missing. The charts use the reproducible keyword counts. Treat a mixed prediction or a short translated phrase as a prompt for manual review.')}`;
}
function score(){
 draft=$('#review').value;
 const r=E.classify(draft);
 $('#prediction').innerHTML=`<h2>${r.guess<0?'Need more context':levels[r.guess]+' · '+['1–2','3','4–5'][r.guess]+' stars'}</h2>
 <div style="margin-top:16px">${r.probs.map((p,i)=>`<div class="row small">${levels[i]}<b>${pct(p)}</b></div><div class="meter"><i style="--w:${pct(p)};--c:${['#c57945','#8297a2','#05836a'][i]}"></i></div>`).join('')||'<p class="desc">Enter a longer review with recognisable words.</p>'}</div>
 <p class="desc">${r.guess>=0?'Relative model scores. Confidence is uncalibrated.':''} ${r.translated?r.translated+(r.translated===1?' phrase match.':' phrase matches.'):''}</p><h3 style="margin-top:15px">Keyword matches</h3>${r.tags.map(t=>'<span class="pill">'+t+'</span>').join('')||'<p class="desc">No rule matched.</p>'}
 <h3 style="margin-top:15px">Suggested by the topic model</h3>${r.suggested.map(t=>'<span class="pill">'+t+'</span>').join('')||'<p class="desc">No topic above the decision threshold.</p>'}
 ${r.reasons.length?'<h3 style="margin-top:15px">Supporting terms</h3><p class="desc">'+r.reasons.map(esc).join(' · ')+'</p>':''}`;
}
function results(){
 const e=DATA.evaluation[['Overall',...brands][group]];
 return `<div class="panel"><div class="head"><h2>Rating category from review text</h2>${choices('group',['Overall',...brands],group)}</div><p class="desc">Trained on ${num(DATA.train)} earlier reviews. Evaluated on ${num(e.n)} later reviews using their star ratings as sentiment labels.</p></div>
 <div class="trio">${stat('Accuracy',pct(e.accuracy),'Correct predictions')+stat('Majority baseline',pct(e.naiveAccuracy),'Always predict 1–2 stars')+stat('Macro F1',e.macro.toFixed(3),'Equal weight for all three classes')}</div>
 <div class="duo"><article class="panel"><h2>Classification performance</h2>${table(['Category','Precision','Recall','F1'],levels.map((l,i)=>[l,pct(e.report[i].precision),pct(e.report[i].recall),e.report[i]['f1-score'].toFixed(3)]))}</article>
 <article class="panel"><h2>Actual vs predicted</h2>${table(['Actual','Negative','Mixed','Positive'],levels.map((l,i)=>[l,...e.matrix[i].map((v,j)=>i===j?'<b style="color:#08705d">'+num(v)+'</b>':num(v))]))}</article></div>
 ${note('Three-star reviews need extra care',`The model identified ${e.matrix[1][1]} of ${e.report[1].support} mixed reviews. The high frequency of 1–2 star ratings inflates overall accuracy. The figures above describe rating prediction and do not validate the topic rules or Hindi translation.`)}
 <div class="panel"><h2>Topic classifier check · both brands</h2><p class="desc">Nine linear classifiers learned from rule-generated labels. F1 here measures agreement with those rules across all 5,123 later reviews. Independent human labels are still needed to measure real topic accuracy.</p>
 ${table(['Topic','Agreement F1'],topics.map(t=>[t,MODEL.agreement[t].toFixed(3)]))}</div>`;
}
function modal(title,body){
 $('#pop').innerHTML=`<div class="head"><h2 id="popupTitle">${title}</h2><button id="close" aria-label="Close dialog" class="close">${icon('close')}</button></div>${body}`;
 const d=$('#dialog');d.setAttribute('aria-labelledby','popupTitle');d.showModal();$('#close').onclick=()=>d.close();
 d.onclose=()=>{$('#pop').innerHTML='';dialogTopic=null};
}
function topic(i){
 const t=S.stats[i];dialogTopic=t.name;
 modal(titleFor(t),`<p class="desc">Share of 1–2 star reviews, ${date(S.weeks[0].Week)} – 26 July 2026</p>${legend()}<div class="chart" id="detail"><svg></svg></div>
 ${table(['Brand','Mentions','Low ratings','Share'],brands.map((b,k)=>[b,num(t.counts[k]),num(S.all[k].Low),pct(t.shares[k])]))}
 <div style="margin-top:16px">${note('Action to test',t.action)}</div>`);draw();
}
function methods(){
 modal('Data & methods',`<div class="stack">
 <div><h3>Two historical snapshots</h3><p>${num(DATA.raw)} Play Store records for Blinkit and Zepto came from a <a href="https://github.com/mdaniq45/E-Commerce-BlinkIt-vs-Zepto-vs-JioMart-Reviews-Analysia/blob/6254c450c478d7ff92664a46b0b0cbfb1b07d585/reviews.csv" target="_blank" rel="noopener">2024 CSV</a> and a <a href="https://github.com/ShaheenBsyed/Zepto-Reviews-Engine/blob/9cbe047d5f056cfc676f8f8a2ae8163cc5be9cde/frontend/public/outputs/reviews_export.json" target="_blank" rel="noopener">multi-year export</a>. ${num(DATA.clean)} remained after duplicate text removal. Three later records fall outside training and comparison.</p></div>
 <div><h3>Comparability</h3><p>11 May – 26 July 2026 covers 11 shared weeks. The samples differ in volume, review length and selection. Rates describe these reviews only. They cannot establish either brand’s overall quality, customer churn or order defect rate.</p></div>
 <div><h3>Classification</h3><p>Weekly charts use observed ratings. The lab uses TF–IDF and balanced logistic regression. The dictionary matched ${DATA.alias} test reviews. There is no separately validated Hindi model.</p></div>
 <div><h3>Topics & alerts</h3><p>Rules count each topic once per 1–2 star review. Alerts require 20 low ratings, 5 mentions, a rise of at least 5 percentage points (pp) over the previous four weeks and a one-sided Fisher p below .05. Adjusted values use Benjamini–Hochberg across 126 tests.</p></div>
 <div><h3>Forecast</h3><p>Weekly mentions and low ratings are weighted by 0.72 per week of age before dividing. Seven rolling forecasts per brand and topic test the estimate on later weeks.</p></div>
 </div>`);
}
function exportData(){
 const rows=page==='alerts'?DATA.signals.filter(r=>scope==='All'||r.brand===scope):S.weeks;
 const keys=Object.keys(rows[0]);
 const csv=[keys,...rows.map(r=>keys.map(k=>r[k]??''))].map(a=>a.map(v=>'"'+String(v).replaceAll('"','""')+'"').join(',')).join('\r\n');
 const a=document.createElement('a');a.href=URL.createObjectURL(new Blob([csv],{type:'text/csv;charset=utf-8'}));
 a.download='BasketWatch-'+(page==='alerts'?'signals':last+'-weeks')+'.csv';document.body.append(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(a.href),1000);
}
function render(){
 page=Object.hasOwn(pages,location.hash.slice(1))?location.hash.slice(1):'overview';
 const filter=['overview','topics'].includes(page);S=E.subset(filter?last:11);
 const title={overview:'Brand comparison',topics:'Complaint explorer',alerts:'Weekly alerts',lab:'Review lab',model:'Model results'}[page];
 const sub={overview:'Blinkit vs Zepto',topics:'Low-rated reviews',alerts:'Historical signals and one-week forecasts',lab:'Test the text classifier on new feedback',model:'Performance on a later time period'}[page];
 $('#nav').innerHTML=Object.entries(pages).map(([k,v])=>`<button data-go="${k}" ${k===page?'aria-current="page"':''}>${icon(k)}${v}${k==='alerts'?'<span class="badge">'+alerts.length+'</span>':''}</button>`).join('');
 $('#info').innerHTML=`<button id="help">${icon('info')}Data & methods</button>`;
 $('#bar').innerHTML=`<div><h1>${title}</h1><p class="sub">${sub}${filter?' &nbsp;·&nbsp; '+date(S.weeks[0].Week)+' – 26 Jul 2026':''}</p></div>
 <div class="ctrl">${filter?pick('span',[[11,'All 11 weeks'],[8,'Last 8 weeks'],[4,'Last 4 weeks']],last,'date','Comparison window'):''}
 ${filter||page==='alerts'?'<button id="download" class="btn">'+icon('export',17)+'Export CSV</button>':''}</div>`;
 $('#content').className='grid';$('#content').innerHTML=({overview,topics:complaints,alerts:signals,lab,model:results})[page]();
 if($('#span'))$('#span').onchange=e=>{last=+e.target.value;render()};
 if($('#scope'))$('#scope').onchange=e=>{scope=e.target.value;render()};
 if($('#review'))$('#review').oninput=e=>draft=e.target.value;
 if(page==='lab'&&draft)score();
 draw();
}
document.addEventListener('click',e=>{
 const b=e.target.closest('button');if(!b)return;
 const t=b.dataset;
 if(t.go){location.hash=t.go;return}
 if(t.topic!==undefined)return topic(+t.topic);
 if(t.metric!==undefined){metric=+t.metric;render()}
 if(t.group!==undefined){group=+t.group;render()}
 if(t.sort!==undefined){sort=+t.sort;render()}
 if(t.example!==undefined){$('#review').value=examples[+t.example];score()}
 if(b.id==='score')score();
 if(b.id==='clear'){draft='';render();$('#review').focus()}
 if(b.id==='download')exportData();
 if(b.id==='method'||b.id==='help')methods();
});
window.addEventListener('hashchange',()=>{render();window.scrollTo(0,0)});
window.addEventListener('resize',draw);render();
