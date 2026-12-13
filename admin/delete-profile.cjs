/* Admin-only. Dry run unless explicitly requested. Never place under public/. */
const {createHash}=require('node:crypto');
const PROJECT=process.env.REVIEWER_PROJECT_ID || '';

const norm=s=>String(s??'').trim().replace(/\s+/g,' ').toLowerCase();
const keyFor=n=>createHash('sha256').update('reviewer-nickname-v1:'+norm(n)).digest('hex');
async function main(){
 if(!PROJECT)throw Error("Set REVIEWER_PROJECT_ID explicitly.");
 const argv=process.argv.slice(2),name=argv.find(x=>!x.startsWith('--')),apply=argv.includes('--apply');
 if(!name||!norm(name))throw Error('Usage: node delete-profile.cjs "nickname" [--apply]');
 if(apply&&(process.env.REVIEWER_CONFIRM_PROJECT!==PROJECT||process.env.REVIEWER_CONFIRM_DELETE!==name))throw Error('Set both confirmation variables exactly as documented.');
 const {initializeApp,applicationDefault}=require('firebase-admin/app');const {getFirestore}=require('firebase-admin/firestore');const db=getFirestore(initializeApp({credential:applicationDefault(),projectId:PROJECT}));
 const index=await db.doc('nicknameIndex/'+keyFor(name)).get();if(!index.exists)throw Error('No registered nickname. No records changed.');const uid=index.data().uid;if(!/^[A-Za-z0-9_-]{1,120}$/.test(uid))throw Error('Invalid UID');
 const aliases=(await db.collection('nicknameBindings').where('uid','==',uid).get()).docs.map(x=>x.id);const ids=[...new Set([uid,...aliases])];
 async function collect(){const docs=[];for(const id of ids){const root=db.doc('profiles/'+id);docs.push(...(await root.collection('sessions').get()).docs.map(d=>d.ref));for(const c of ['publicProfiles','bulletinRatings','bulletinCooldown','arcadeProgress','arcadeRankings','studyTools','studyPlanner']){const r=db.doc(c+'/'+id);if((await r.get()).exists)docs.push(r);}docs.push(...(await db.collection('publicAvatars').where('uid','==',id).get()).docs.map(d=>d.ref));docs.push(...(await db.collection('bulletinNotes').where('owner','==',id).get()).docs.map(d=>d.ref));}for(const e of (await db.collection('exams').get()).docs)for(const id of ids){const r=db.doc('leaderboards/'+e.id+'/entries/'+id);if((await r.get()).exists)docs.push(r);}return [...new Map(docs.map(r=>[r.path,r])).values()];}
 const planned=await collect();console.log(JSON.stringify({project:PROJECT,mode:apply?'APPLY':'DRY RUN',nickname:name,canonicalUid:uid,boundAccounts:ids.length,personalDocuments:planned.length,sharedExams:'preserved',aliases:'reserved'},null,2));if(!apply)return;
 for(const id of ids){const p=db.doc('profiles/'+id),t=db.doc('deletedProfiles/'+id);await db.runTransaction(async tx=>{const [r,m]=await Promise.all([tx.get(p),tx.get(t)]);if(!m.exists)tx.set(t,{deletedAt:new Date().toISOString()});if(!r.exists||!r.data().deleted)tx.set(p,{rev:(r.exists?r.data().rev:0)+1,payload:'{}',deleted:true});});}
 const docs=await collect();for(let i=0;i<docs.length;i+=400){const b=db.batch();docs.slice(i,i+400).forEach(r=>b.delete(r));await b.commit();}console.log('Personal data removed. Shared exams retained. Reserved aliases prevent stale clients from recreating deleted data. Remove local copies separately.');
}
main().catch(e=>{console.error(e.message);process.exitCode=1;});
