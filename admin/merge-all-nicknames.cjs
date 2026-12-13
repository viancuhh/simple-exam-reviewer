/* Administrator-only optional migration. Dry run by default. Do not place in public/. */
const {createHash}=require('node:crypto');
const PROJECT=process.env.REVIEWER_PROJECT_ID || '';

const norm=s=>String(s??'').trim().replace(/\s+/g,' ').toLowerCase();
const canonical=v=>v===null||typeof v!=='object'?JSON.stringify(v):Array.isArray(v)?'['+v.map(canonical).join(',')+']':'{'+Object.keys(v).sort().map(k=>JSON.stringify(k)+':'+canonical(v[k])).join(',')+'}';
const hash=s=>createHash('sha256').update(s).digest('hex');
const keyFor=name=>hash('reviewer-nickname-v1:'+norm(name));
function groupProfiles(records){const groups=new Map();for(const r of records){if(r.deleted)continue;const p=JSON.parse(r.payload);const name=norm(p.name);if(!name||p.name.length>40||typeof p.createdAt!=='string')throw Error('Malformed profile '+r.id+'; stop to inspect.');if(!groups.has(name))groups.set(name,[]);groups.get(name).push({...r,p});}return groups;}
function planSession(actor,data,original,forkRecord){const payload=canonical(data);const receipt=hash(payload);const fork='merge_'+hash(actor+':'+receipt);const collision=original&&(original.deleted||canonical(JSON.parse(original.payload))!==payload);const id=collision?fork:data.id;return {receipt,fork,id,write:collision?!forkRecord:!original,payload:canonical({...data,id})};}
module.exports={norm,canonical,keyFor,groupProfiles,planSession};
async function main(){
 if(!PROJECT)throw Error("Set REVIEWER_PROJECT_ID explicitly.");
 const apply=process.argv.includes('--apply');
 if(process.argv.some(x=>x==='--apply')&&process.env.REVIEWER_CONFIRM_PROJECT!==PROJECT)throw Error('Set REVIEWER_CONFIRM_PROJECT to '+PROJECT+' before --apply.');
 const {initializeApp,applicationDefault}=require('firebase-admin/app');const {getFirestore}=require('firebase-admin/firestore');
 const db=getFirestore(initializeApp({credential:applicationDefault(),projectId:PROJECT}));
 const ref=(...p)=>db.doc(p.join('/'));const read=async(...p)=>{const s=await ref(...p).get();return s.exists?s.data():null;};
 const records=(await db.collection('profiles').get()).docs.map(d=>({id:d.id,...d.data()}));const groups=groupProfiles(records);
 const plans=[];
 for(const [name,rows] of groups){if(rows.length<2)continue;const key=keyFor(name),idx=await read('nicknameIndex',key);const ordered=[...rows].sort((a,b)=>a.p.createdAt.localeCompare(b.p.createdAt)||a.id.localeCompare(b.id));const target=idx?.uid||ordered[0].id;
  const targetProfile=rows.find(r=>r.id===target);if(!targetProfile)throw Error('Nickname index points outside the matching group: '+name+'; inspect before merging.');
  if(!await read('members',target))throw Error('Canonical account is not enrolled: '+name);
  const targetBinding=await read('nicknameBindings',target);if(targetBinding&&(targetBinding.uid!==target||targetBinding.key!==key))throw Error('Canonical binding mismatch: '+name);
  const sources=[];for(const row of ordered.filter(r=>r.id!==target)){
   if(!await read('members',row.id))throw Error('Legacy member missing: '+row.id);
   const binding=await read('nicknameBindings',row.id),marker=await read('nicknameMerges',row.id);
   if(binding&&(binding.uid!==target||binding.key!==key))throw Error('Legacy binding mismatch: '+row.id);
   if(marker&&(marker.uid!==target||marker.key!==key))throw Error('Legacy merge target mismatch: '+row.id);
   const sessions=(await ref('profiles',row.id).collection('sessions').get()).docs.filter(d=>!d.data().deleted).map(d=>{const s=JSON.parse(d.data().payload);if(s.id!==d.id||!/^[A-Za-z0-9_-]{1,120}$/.test(s.id)||typeof s.examId!=='string')throw Error('Malformed session '+d.id);return s;});
   for(const eid of new Set(sessions.map(s=>s.examId)))if(!await read('exams',eid))throw Error('Missing shared exam '+eid+'; stop before merge.');
   sources.push({actor:row.id,marker,sessions});
  }plans.push({name,key,target,sources});
 }
 console.log('Project:',PROJECT,apply?'APPLY':'DRY RUN — no writes');
 for(const p of plans)console.log(JSON.stringify({nickname:p.name,canonical:p.target,duplicates:p.sources.map(s=>({uid:s.actor,liveSessions:s.sessions.length,alreadyMerged:!!s.marker}))}));
 if(!apply){console.log('Review this plan. Stop old reviewer tabs and back up before --apply.');return;}
 for(const {key,target,sources} of plans){
  await db.runTransaction(async tx=>{const idx=ref('nicknameIndex',key),b=ref('nicknameBindings',target);const [i,a]=await Promise.all([tx.get(idx),tx.get(b)]);if(i.exists&&i.data().uid!==target||a.exists&&(a.data().uid!==target||a.data().key!==key))throw Error('Nickname registration changed. Rerun dry run.');if(!i.exists)tx.create(idx,{uid:target});if(!a.exists)tx.create(b,{uid:target,key});});
  for(const {actor,marker,sessions} of sources){
   await db.runTransaction(async tx=>{const b=ref('nicknameBindings',actor);const s=await tx.get(b);if(s.exists&&(s.data().uid!==target||s.data().key!==key))throw Error('Binding changed; stop.');if(!s.exists)tx.create(b,{uid:target,key});});
   if(!marker)for(const data of sessions){const pre=planSession(actor,data,null,null),mark=ref('nicknameMerges',actor,'receipts',pre.receipt),orig=ref('profiles',target,'sessions',data.id),fork=ref('profiles',target,'sessions',pre.fork);
    await db.runTransaction(async tx=>{const [m,o,a]=await Promise.all([tx.get(mark),tx.get(orig),tx.get(fork)]);if(m.exists)return;const p=planSession(actor,data,o.exists?o.data():null,a.exists?a.data():null);if(Buffer.byteLength(p.payload)>800000)throw Error('Checkpoint too large; source retained.');if(p.write)tx.create(p.id===data.id?orig:fork,{rev:1,payload:p.payload,deleted:false});tx.create(mark,{id:p.id});});
   }
   for(const d of (await db.collection('exams').where('owner','==',actor).get()).docs)await db.runTransaction(async tx=>{const s=await tx.get(d.ref);if(s.exists&&s.data().owner===actor)tx.update(d.ref,{owner:target,rev:s.data().rev+1});});
   for(const d of (await db.collection('exams').get()).docs){const r=ref('leaderboards',d.id,'entries',actor);await db.runTransaction(async tx=>{const s=await tx.get(r);if(s.exists)tx.delete(r);});}
   await db.runTransaction(async tx=>{const r=ref('nicknameMerges',actor),s=await tx.get(r);if(s.exists&&(s.data().uid!==target||s.data().key!==key))throw Error('Merge marker changed.');if(!s.exists)tx.create(r,{uid:target,key});});
   console.log('Merged:',actor,'→',target,'; source records retained.');
  }
 }
 console.log('Finished. Open v1.7.2 under each canonical nickname and Sync now to republish merged rankings. Unsynced browser-only data still need their original device.');
}
if(require.main===module)main().catch(e=>{console.error(e.message);process.exitCode=1;});
