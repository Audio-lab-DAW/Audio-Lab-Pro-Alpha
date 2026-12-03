/* v0.568 (task FT-F11): the project key. One key per song (S.prKey, set in the piano roll, Settings or the Push). FT_HOOKS.projectKey() reads it;
   the MIDI Toolkit's Scale list gets "Project key (follows the song)"; setProjectKey changes it from other code (generators, chords). */
{const NMS={none:'off','harmonic minor':'harmonic','minor pentatonic':'pentmin','major pentatonic':'pentmaj'};
 FT_HOOKS.projectKey=()=>({root:((PR.root|0)%12+12)%12,scale:PR.scale});
 FT_HOOKS.setProjectKey=k=>{if(!k)return false;let ch=false;if(Number.isInteger(k.root)&&k.root>=0&&k.root<12&&PR.root!==k.root){PR.root=k.root;ch=true}
  if(typeof k.scale==='string'&&Object.prototype.hasOwnProperty.call(SCALES,k.scale)&&PR.scale!==k.scale){PR.scale=k.scale;ch=true}
  if(ch){try{STS2.prSync()}catch(e){}try{changed(false)}catch(e){}dirty=true}return ch};
 FT_HOOKS.keyName=()=>{const k=FT_HOOKS.projectKey();return NN[k.root]+(k.scale==='none'?'':' '+k.scale)};
 window.ftKeyTk=function(p){const sc=p.scale||'off';if(sc!=='project')return{sc,root:p.root|0};const k=FT_HOOKS.projectKey();return{sc:NMS[k.scale]||k.scale,root:k.root}};}
