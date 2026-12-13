// Run only against a local Firestore emulator; not executed during this build.
import fs from 'node:fs';
import {initializeTestEnvironment,assertSucceeds,assertFails} from '@firebase/rules-unit-testing';
import {doc,setDoc,getDoc,getDocs,collection,deleteDoc} from 'firebase/firestore';
const env=await initializeTestEnvironment({projectId:'demo-reviewer-schedule',firestore:{host:'127.0.0.1',port:8080,rules:fs.readFileSync(new URL('../firestore.rules',import.meta.url),'utf8')}});
try{
 await env.clearFirestore();
 await env.withSecurityRulesDisabled(async ctx=>{const d=ctx.firestore();for(const id of ['alice','bob'])await setDoc(doc(d,'members',id),{open:true});});
 const a=env.authenticatedContext('alice').firestore(),b=env.authenticatedContext('bob').firestore(),anon=env.unauthenticatedContext().firestore();
 const event=d=>doc(d,'studySchedule','exam1'),data={owner:'alice',title:'Exam',date:'2026-12-15',time:'09:00',kind:'exam',rev:1};
 await assertFails(setDoc(event(b),data));await assertFails(getDoc(event(anon)));await assertSucceeds(setDoc(event(a),data));await assertSucceeds(getDoc(event(b)));await assertSucceeds(getDocs(collection(b,'studySchedule')));await assertFails(setDoc(event(b),{...data,title:'Changed',rev:2}));await assertFails(setDoc(event(a),{...data,title:'Changed',rev:1}));await assertSucceeds(setDoc(event(a),{...data,title:'Changed',examId:'set1',rev:2}));await assertFails(setDoc(event(a),{...data,examId:'invalid id',rev:3}));await assertFails(deleteDoc(event(b)));await assertSucceeds(deleteDoc(event(a)));console.log('PASS shared reads, owner-only writes, revision checks, deletion and denied anonymous access');
}finally{await env.cleanup();}
