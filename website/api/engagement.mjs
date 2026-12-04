import {rpc} from './_lib/db.mjs';
export default async function handler(req,res){
 res.setHeader('Cache-Control','no-store');
 if(req.method!=='POST') return res.status(405).end();
 const h=req.headers||{}, host=String(h.host||'');
 if(h.origin!=='https://'+host || h['sec-fetch-site']!=='same-origin') return res.status(403).end();
 let b; try {b=typeof req.body==='string'?JSON.parse(req.body):req.body;}catch{return res.status(400).end();}
 if(!b || (!['view','visible5','interaction','retailer'].includes(b.event) && !(typeof b.event==='string' && /^amazon:(US|GB):[A-Z0-9]{10}$/.test(b.event))) || typeof b.path!=='string' || !/^\/([a-zA-Z0-9-]{1,80}\/){0,4}$/.test(b.path)) return res.status(400).end();
 const refs=['direct','internal','google','bing','chatgpt','claude','perplexity','gemini','copilot','other'];
 const country=String(h['x-vercel-ip-country']||'ZZ').toUpperCase();
 const token=process.env.CPF_PAGES_TOKEN; if(!token)return res.status(503).end();
 try {const ok=await rpc('cpf_engagement_v1',{p_token:token,p_path:b.path,p_country:/^[A-Z]{2}$/.test(country)?country:'ZZ',p_referrer:refs.includes(b.referrer)?b.referrer:'other',p_event:b.event},(url,opts)=>fetch(url,{...opts,signal:AbortSignal.timeout(1500)}));return res.status(ok?204:400).end();}catch{return res.status(503).end();}
}
