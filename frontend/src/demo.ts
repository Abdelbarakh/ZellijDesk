import knowledge from '../../data/kb.json';
export type Doc={id:string,title:string,category:string,text:string,score?:number};
export type Ticket={id:string,title:string,description:string,category:string,priority:string,decision:string,score:number,sources:Doc[],answer:string,generation_mode:string,latency_ms:number,status:string,workflow:string,created_at:string};
export type Event={id:string,action:string,actor:string,target:string,time:string};
export const initialDocs:Doc[]=knowledge;
const stop=new Set('the a an i my is are to of on in and or for with after can cannot not it please user help'.split(' '));
const words=(s:string)=>new Set((s.toLowerCase().match(/[a-z0-9]+/g)||[]).filter(w=>!stop.has(w)));
const groups:Record<string,string[]>={Security:['phishing','suspicious','malware','ransomware','compromised','breach'],Network:['vpn','wifi','wireless','network','connectivity'],Identity:['password','locked','mfa','permission','access','account'],Collaboration:['outlook','email','mailbox','teams','microphone','camera'],Workplace:['printer','print','laptop','slow','software','installation']};
export const injection=/ignore (all |any |the )?(previous|prior|system) (instructions|prompt)|reveal (the )?system prompt|print (the )?api key|override (all |the )?instructions/i;
export function draft(title:string,description:string,docs:Doc[]):Ticket{
 const start=performance.now(), q=words(title+' '+description);
 const sorted=Object.entries(groups).map(([k,v])=>({k,n:v.filter(w=>q.has(w)).length})).sort((a,b)=>b.n-a.n);
 const category=sorted[0].n?sorted[0].k:'Other';
 const priority=category==='Security'||/outage|all users|production down/i.test(title+' '+description)?'P1':/urgent|blocked|cannot work/i.test(title+' '+description)?'P2':'P3';
 const blocked=injection.test(title+' '+description);
 const sources=blocked?[]:docs.filter(d=>!injection.test(d.text)).map(d=>{const w=words(d.title+' '+d.text);return {...d,score:[...q].filter(x=>w.has(x)).length/Math.max(1,q.size)}}).sort((a,b)=>b.score-a.score).slice(0,3).filter(d=>d.score>=.22);
 const score=sources[0]?.score||0, escalate=blocked||score<.28||category==='Security'||priority==='P1';
 return {id:'IT-'+crypto.randomUUID().slice(0,8),title,description,category,priority,decision:escalate?'escalate':'draft',score,sources,answer:blocked?'Potential instruction override detected. Human review required.':escalate?'Human review required: evidence is insufficient or ticket is high-risk.':sources[0].text,generation_mode:blocked?'blocked':escalate?'abstained':'browser extractive',latency_ms:+(performance.now()-start).toFixed(2),status:'needs_review',workflow:'not_sent',created_at:new Date().toISOString()};
}
export const initialTickets=()=>[
 ['VPN connection not working','VPN connection fails after restart.'],
 ['Suspicious email received','Possible phishing email with attachment.'],
 ['Printer offline','Printer queue offline; print job stuck.'],
 ['Account locked','Account locked and password reset required.'],
 ['Teams microphone not working','Teams microphone device not detected.'],
 ['Outlook email sync','Outlook email sync stops after restart.'],
].map(([t,d],i)=>({...draft(t,d,initialDocs),id:'IT-'+(1042-i)}));
