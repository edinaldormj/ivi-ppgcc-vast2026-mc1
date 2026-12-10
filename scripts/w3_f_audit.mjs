function inspectCorpus(corpus) {
  const {rounds} = corpus;
  const periods = ["A","B","C","D"];
  const window = h => h < "2046-06-05" ? "A" : h < "2046-06-05T17" ? "B" : h < "2046-06-05T18" ? "C" : "D";
  const messages = rounds.flatMap((r,i) => r.communications.map((m,j) =>
    ({...m, period:window(r.hour), pointer:"/rounds/"+i+"/communications/"+j})));
  const group = (rows,key) => {
    const groups = new Map();
    for (const row of rows) {
      if (!groups.has(row[key])) groups.set(row[key], []);
      groups.get(row[key]).push(row);
    }
    return groups;
  };
  const idx = new Map(messages.map(m => [m.message_id,m]));
  if (idx.size !== messages.length) throw Error("IDs duplicados");
  const refs = messages.filter(m => idx.has(m.responding_to));
  const pubs = messages.filter(m => m.message_type === "public_post");
  const baseline = messages.filter(m => m.period === "A");
  const side = m => m.channel === "side_huddle";
  const result = {rounds:rounds.length,messages:messages.length,participants:rounds.reduce((n,r)=>n+r.participants.length,0),
    agents:group(messages,"agent_id").size, refs:refs.length, prior:refs.filter(m=>idx.get(m.responding_to).timestamp<m.timestamp).length,
    inverted:refs.filter(m=>idx.get(m.responding_to).timestamp>m.timestamp).length,
    public:Object.fromEntries([...group(pubs,"channel")].map(([k,v])=>[k,v.length])), windows:{}};
  function adjust(current,groupKey,outcome) {
    const history = group(baseline,groupKey);
    let expected=0, observed=0, covered=0;
    for (const [key,items] of group(current,groupKey)) {
      const base = history.get(key);
      if (!base) continue;
      covered += items.length;
      observed += items.filter(outcome).length;
      expected += items.length*base.filter(outcome).length/base.length;
    }
    return {observed,covered,expected,residual:expected ? (observed-expected)/Math.sqrt(expected) : null};
  }
  for (const period of periods) {
    const current = messages.filter(m=>m.period===period);
    const informal = current.filter(m=>m.message_type==="public_post" && m.channel!=="official_post");
    result.windows[period] = {N:current.length, O:current.filter(side).length,
      independent:current.length*messages.filter(side).length/messages.length,
      historical:current.length*baseline.filter(side).length/baseline.length,
      byAgent:adjust(current,"agent_id",side),legalByChannel:adjust(current,"channel",m=>m.agent_role==="legal"),
      unofficial:informal.length, senior:informal.filter(m=>!["intern","pr_intern"].includes(m.agent_role)).length,
      anonymous:current.filter(m=>m.channel==="anonymous_post").length};
  }
  return result;
}

function verify(actual) {
  const assert = (label,v) => { if (!v) throw Error(label); };
  for(const [key,n] of Object.entries({rounds:23,messages:912,participants:100,agents:7,refs:483,prior:309,inverted:174})) assert(key,actual[key]===n);
  for(const [key,n] of Object.entries({official_post:28,personal_post:37,anonymous_post:12})) assert(key,actual.public[key]===n);
  const b=actual.windows.B;
  assert("observado",b.O===72 && b.N===384);
  assert("modelos",[b.independent-46.73684210526316,b.historical-11.050359712230216,b.byAgent.expected-8.993959785308018].every(d=>Math.abs(d)<1e-9));
  assert("cobertura",b.legalByChannel.covered===380 && b.legalByChannel.observed===116);
  assert("baseline",actual.windows.A.anonymous===0);
  assert("seniores",["A","B","C","D"].map(k=>actual.windows[k].senior).join(",")==="2,14,7,14");
  return true;
}
import {readFileSync} from "node:fs";
const result=inspectCorpus(JSON.parse(readFileSync(process.argv[2],"utf8")));
verify(result);
console.log(JSON.stringify(result,null,2));
