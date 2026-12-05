/* v0.6xx (task FT-F32d, lane I2): open a .dawproject from Finder or Explorer. The desktop app passes a double-clicked, Open With or
   Dock-dropped .dawproject to the page like a .421 (desktop/main.js: findAudiolabArg and the Mac's document types, rank Alternate, so
   Bitwig and other DAWs keep it as their own). Here pfOpenPath reads the whole file in 16 MB parts and openProjectBlob hands a
   .dawproject to FT-F32c's opener (FT-F32b's import, a new project with its report) instead of reading it as a song. FT_HOOKS.dawproject.openPath. */
const FTF32D={part:16<<20};
async function ftF32dPath(p,name){const F=window.audiolabDesktop&&window.audiolabDesktop.files;if(!F||!F.stat)return false;
  name=name||String(p).split(/[\\/]/).pop();const st=await F.stat(p),src=pfSrcHost(p,st.size),parts=[];
  for(let o=0;o<st.size;o+=FTF32D.part)parts.push(await src.read(o,Math.min(FTF32D.part,st.size-o)));
  await ftF32cOpen([new File(parts,name,{lastModified:st.mtime||Date.now()})]);return true}
{const _op=pfOpenPath;pfOpenPath=async function(p,name){if(ftF32cIs({name:name||String(p||'')}))return ftF32dPath(p,name);return _op.apply(this,arguments)}}
{const _ob=openProjectBlob;openProjectBlob=async function(f){if(ftF32cIs(f)&&!f.pfSrc){await ftF32cOpen([f]);return}return _ob.apply(this,arguments)}}
Object.assign(FT_HOOKS.dawproject,{openPath:ftF32dPath});
