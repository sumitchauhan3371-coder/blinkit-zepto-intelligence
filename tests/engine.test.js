'use strict';
const assert=require('node:assert/strict');
const data=require('../outputs/dashboard.json');
const app=require('../src/engine')(data,require('../src/rules.json'),require('../outputs/model.json'));
const s=app.subset();
assert.deepEqual(s.all.map(b=>[b.Reviews,b.Low,b.Matched]),[[453,331,406],[4670,3738,4262]]);
assert.deepEqual(app.subset(4).all.map(b=>[b.Reviews,b.Low]),[[250,172],[1642,1287]]);
assert.deepEqual(s.stats.find(v=>v.name==='Refunds & returns').counts,[159,1080]);
for(let n=1;n<=11;n++){
 const a=app.subset(n);
 assert.equal(a.weeks.length,n*2);
 for(const b of a.all)assert.equal(b.Low+b.Mixed+b.High,b.Reviews);
 for(const t of a.stats)assert(t.shares.every(x=>x>=0&&x<=1));
}
const demo=app.classify('Delivery late aayi aur refund nahi mila. Bahut kharab service.');
assert.equal(demo.guess,0);
assert.deepEqual(demo.tags,['Refunds & returns','Delivery time']);
assert(demo.suggested.includes('Refunds & returns'));
assert.equal(app.classify('बहुत अच्छा, सामान जल्दी आया।').guess,2);
assert.equal(app.classify('1234 🚲').guess,-1);
assert.equal(app.classify('very bad service and no support').guess,0);
assert(app.classify('गलत सामान').tags.includes('Order accuracy'));
assert(app.classify('payment payment payment').tags.length===1);
console.log('11 windows, multilingual inputs, unknown words and complaint classifiers passed.');
if(process.argv.includes('--full')){
 const list=JSON.parse(require('fs').readFileSync(0,'utf8'));
 const perf=app.topics.map(()=>[0,0,0]);
 let skipped=0;
 for (const [txt,label,matched] of list){
   const r=app.classify(txt);
   if(r.guess===-1){skipped++;continue}
   assert.equal(r.guess,label);
   assert.deepEqual(r.tags,matched);
   for(let i=0;i<perf.length;i++){
     const expected=matched.includes(app.topics[i]),found=r.suggested.includes(app.topics[i]);
     if(found&&expected)perf[i][0]++;
     else if(found)perf[i][1]++;
     else if(expected)perf[i][2]++;
   }
 }
 assert.equal(skipped,0);
 const model=require('../outputs/model.json');
 perf.forEach(([tp,fp,fn],i)=>assert(Math.abs(2*tp/(2*tp+fp+fn)-model.agreement[app.topics[i]])<1e-10));
 console.log('Browser scores, rule labels and topic F1 verified on',list.length,'records.');
}
