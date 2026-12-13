export const cutoff='2026-12-17T00:00:00+05:30';
const stop=new Set('what when who how should did do the we are for a an of before at next need to our is i in and can was last year it with on about much many where'.split(' '));
const aliases={laptops:'laptop',checkin:'registration',equipment:'equipment',room:'venue',book:'venue',booking:'venue',approved:'approval',sponsors:'sponsor'};
function words(s){return new Set((s.toLowerCase().replace(/check[ -]in/g,'registration').match(/[a-z0-9]+/g)||[]).filter(w=>!stop.has(w)).map(w=>aliases[w]||w))}
export function rank(q,notes){const query=words(q);return notes.map(n=>{const title=words(n.title),body=words([n.event,n.lesson,n.advice].join(' '));let score=0;for(const w of query)score+=(title.has(w)?3:0)+(body.has(w)?1:0);return {n,score}}).filter(x=>x.score>0).sort((a,b)=>b.score-a.score).slice(0,3).map(x=>x.n)}
export function validNote(n){return !!n&&['team','lead'].includes(n.audience)&&Object.entries({title:100,event:80,lesson:1500,advice:1500}).every(([k,max])=>typeof n[k]==='string'&&n[k].trim().length>0&&n[k].length<=max)}
