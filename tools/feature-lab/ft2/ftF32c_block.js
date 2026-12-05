/* v0.6xx (task FT-F32c, lane I2): drop a .dawproject file to open it. A .dawproject dropped on the arrangement, the start screen or anywhere
   else in the window opens as a new project through FT-F32b's import (FT_HOOKS.dawproject.import), as a dropped .421 does; several open one
   after the other; audio and .421 files dropped with it go on as before. importFiles is wrapped (the arrangement's drop and every caller),
   and a document drop listener catches drops outside the arrangement that nothing else took. FT_HOOKS.dawproject.drop(files[,go]): go(rest) first, then the DAWproject files open. */
const FTF32C={busy:false};
function ftF32cIs(f){return !!(f&&/\.dawproject$/i.test(String(f.name||'')))}
async function ftF32cOpen(fs){fs=[...(fs||[])].filter(ftF32cIs);if(!fs.length)return 0;if(FTF32C.busy){toast('Still opening the last DAWproject file.');return 0}
  FTF32C.busy=true;let n=0;try{for(const f of fs)if(await FT_HOOKS.dawproject.import(f))n++}finally{FTF32C.busy=false}return n}
/* the other files first (they land in the project they were dropped on), then each .dawproject opens as its own project */
async function ftF32cDrop(files,go){const all=[...(files||[])],dp=all.filter(ftF32cIs),rest=all.filter(f=>!ftF32cIs(f));let r;if(rest.length&&go)r=await go(rest);if(dp.length)await ftF32cOpen(dp);return go?r:rest}
{const _imp=importFiles;importFiles=async function(files,tid,at,idx){const all=[...(files||[])];if(!all.some(ftF32cIs))return _imp.apply(this,arguments);
  return ftF32cDrop(all,rest=>_imp.call(this,rest,tid,at,idx))}}
document.addEventListener('drop',e=>{if(e.defaultPrevented)return;const fs=e.dataTransfer?[...e.dataTransfer.files].filter(ftF32cIs):[];if(!fs.length)return;e.preventDefault();ftF32cOpen(fs)});
Object.assign(FT_HOOKS.dawproject,{drop:ftF32cDrop,isFile:ftF32cIs});
