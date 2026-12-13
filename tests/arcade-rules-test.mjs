// Optional local emulator test, never production. Requires Firebase SDK and @firebase/rules-unit-testing.
import fs from 'node:fs';
import {initializeTestEnvironment,assertSucceeds,assertFails} from '@firebase/rules-unit-testing';
import {doc,setDoc,getDoc,getDocs,collection,deleteDoc} from 'firebase/firestore';
const env=await initializeTestEnvironment({projectId:'demo-reviewer-arcade',firestore:{host:'127.0.0.1',port:8080,rules:fs.readFileSync(new URL('../firestore.rules',import.meta.url),'utf8')}});
try{
 await env.clearFirestore();
 await env.withSecurityRulesDisabled(async ctx=>{const d=ctx.firestore();for(const id of ['alice','bob','alias'])await setDoc(doc(d,'members',id),{open:true});await setDoc(doc(d,'nicknameBindings','alias'),{key:'a'.repeat(64),uid:'alice'});});
 const a=env.authenticatedContext('alice').firestore(),b=env.authenticatedContext('bob').firestore(),alias=env.authenticatedContext('alias').firestore(),anon=env.unauthenticatedContext().firestore();
 const p=d=>doc(d,'arcadeProgress','alice'),r=d=>doc(d,'arcadeRankings','alice');
 const payload={payload:'{"v":1,"legacyBest":{},"legacyWeak":{},"runs":{}}',rev:1},summary={name:'Alice',xp:145,level:2,games:1,best:{'exam|streak':12}};
 await assertFails(getDoc(p(anon)));await assertFails(getDoc(p(b)));await assertFails(setDoc(p(b),payload));await assertSucceeds(setDoc(p(a),payload));await assertSucceeds(getDoc(p(alias)));await assertSucceeds(setDoc(p(alias),{...payload,rev:2}));await assertFails(setDoc(p(a),{...payload,rev:2}));await assertFails(setDoc(p(a),{...payload,rev:3,extra:1}));await assertFails(deleteDoc(p(a)));await assertFails(getDocs(collection(a,'arcadeProgress')));
 await assertFails(setDoc(r(b),summary));await assertFails(setDoc(r(a),{...summary,xp:-1}));await assertFails(setDoc(r(a),{...summary,privateLedger:'no'}));await assertSucceeds(setDoc(r(a),summary));await assertSucceeds(getDoc(r(b)));await assertSucceeds(getDocs(collection(b,'arcadeRankings')));await assertFails(getDoc(r(anon)));await assertSucceeds(setDoc(r(alias),{...summary,xp:155}));
 await env.withSecurityRulesDisabled(async ctx=>setDoc(doc(ctx.firestore(),'deletedProfiles','alice'),{deletedAt:'test'}));await assertFails(setDoc(p(alias),{...payload,rev:3}));await assertFails(setDoc(r(alias),summary));
 console.log('PASS Arcade rules: canonical nickname, unauthorized access, revision, public aggregate, deletion guard');
}finally{await env.cleanup();}
