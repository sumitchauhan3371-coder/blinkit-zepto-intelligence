'use strict';
function engine(data,rules,model) {
  const brands=['Blinkit','Zepto'], topics=rules.topics.map(v=>v[0]);
  const entries=Object.entries(rules.aliases).flatMap(([into,arr])=>arr.map(k=>[k,into]));
  const aliases=new Map(entries.sort((a,b)=>b[0].length-a[0].length));
  const aliasRE=new RegExp('(?<![a-z\\u0900-\\u097f])(?:'+Array.from(aliases.keys()).join('|')+')(?![a-z\\u0900-\\u097f])','gu');
  const patterns=rules.topics.map(x=>new RegExp('(?:^|[^a-z])(?:'+x[1]+')(?![a-z])','u'));
  const ids=new Map(Object.keys(model.words).map((k,i)=>[k,i]));
  function classify(raw) {
    const orig=raw.trim().toLowerCase().replace(/\s+/gu,' ');
    let translated=0;
    const txt=orig.replace(aliasRE,w=>{translated++;return aliases.get(w)});
    const tags=topics.filter((_,i)=>patterns[i].test(orig)||patterns[i].test(txt));
    const words=txt.match(/[a-z]{2,}/g)||[];
    const terms=words.concat(words.slice(1).map((w,i)=>words[i]+' '+w));
    const tf=new Map();
    for(const t of terms) if(Object.hasOwn(model.words,t)) tf.set(t,(tf.get(t)||0)+1);
    const z=[...model.bias], weights=[];
    let total=0;
    for(const [t,n] of tf) {
      const row=model.words[t],v=(1+Math.log(n))*row[0];
      weights.push([t,v,row]);total+=v*v;
    }
    if(!total) return {tags,translated,guess:-1,probs:[],reasons:[],suggested:[]};
    for (const [,v,row] of weights) z.forEach((_,i)=>z[i]+=v*row[i+1]/Math.sqrt(total));
    const exp=z.map(n=>Math.exp(n-Math.max(...z)));
    const probs=exp.map(x=>x/exp.reduce((a,b)=>a+b,0));
    const guess=probs.indexOf(Math.max(...probs));
    const reasons=weights.sort((a,b)=>b[1]*b[2][guess+1]-a[1]*a[2][guess+1])
       .filter(w=>w[2][guess+1]>0).slice(0,4).map(w=>w[0]);
    const suggested=topics.filter((topic,i)=>{
      const m=model.topics[i];
      const margin=weights.reduce((s,[t,v])=>s+(m.w[ids.get(t)]||0)*v/Math.sqrt(total),m.b);
      return margin>=0;
    });
    return {guess,probs,tags,translated,reasons,suggested};
  }
  function subset(last=11) {
    const weeks=data.weeks.slice(-2*last);
    const by=brands.map(b=>weeks.filter(w=>w.Brand===b));
    const all=by.map(arr=>Object.fromEntries(Object.keys(arr[0])
      .filter(k=>typeof arr[0][k]==='number').map(k=>[k,arr.reduce((s,x)=>s+x[k],0)])));
    const stats=topics.map((name,i)=>{
      const shares=all.map(a=>a[name]/a.Low);
      return {name,shares,delta:shares[0]-shares[1],counts:all.map(a=>a[name]),action:rules.topics[i][2]};
    });
    return {weeks,by,all,stats};
  }
  return {classify,subset,topics,brands};
}
if (typeof module!=='undefined') module.exports=engine;
