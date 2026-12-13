// Optional local emulator test; not run as part of RC1.3.
import fs from 'node:fs';
import {initializeTestEnvironment,assertSucceeds,assertFails} from '@firebase/rules-unit-testing';
import {doc,setDoc,getDoc,getDocs,collection,deleteDoc,serverTimestamp} from 'firebase/firestore';
const env=await initializeTestEnvironment({projectId:'demo-reviewer-presets',firestore:{host:'127.0.0.1',port:8080,rules:fs.readFileSync(new URL('../firestore.rules',import.meta.url),'utf8')}});
try{
 await env.clearFirestore();
 await env.withSecurityRulesDisabled(async ctx=>{for(const id of ['alice','bob'])await setDoc(doc(ctx.firestore(),'members',id),{open:true});});
 const a=env.authenticatedContext('alice').firestore(),b=env.authenticatedContext('bob').firestore(),anon=env.unauthenticatedContext().firestore();
 const ref=(d,id='preset1')=>doc(d,'appearancePresets',id),data={owner:'alice',title:'Rose paper',author:'Alice',style:{theme:'rose',font:'serif',size:16,spacing:'compact',pattern:'gingham'},createdAt:serverTimestamp()};
 await assertFails(setDoc(ref(b),data));await assertFails(getDoc(ref(anon)));await assertSucceeds(setDoc(ref(a),data));await assertSucceeds(getDoc(ref(b)));await assertSucceeds(getDocs(collection(b,'appearancePresets')));await assertFails(setDoc(ref(a,'private'),{...data,style:{...data.style,bio:'secret'}}));await assertFails(setDoc(ref(a),{...data,title:'Edited'}));await assertFails(deleteDoc(ref(b)));await assertSucceeds(deleteDoc(ref(a)));console.log('PASS preset membership, ownership, allowed visual fields, immutability and deletion');
}finally{await env.cleanup();}
