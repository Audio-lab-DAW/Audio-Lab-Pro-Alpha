/* task OV6b (lane F, overlays, pick T3): texts for the controls that had none, as entries of the tooltip table (TIPS, read by
   tipText), only where the control has no text of its own (:not([data-tip])); and a last resort for any other labelled control
   (aria-label or its <label>): the callout shows its name and its value now. Nothing is written into other lanes' markup. */
const OV_TIPS={
 '#bpm:not([data-tip])':'Tempo|Beats per minute of the song. Type a new tempo, or use the arrows next to it.',
 '#bpmUp:not([data-tip])':'Tempo up|Makes the song a little faster.',
 '#bpmDn:not([data-tip])':'Tempo down|Makes the song a little slower.',
 '.addfxb:not([data-tip])':'Add effect|Opens the effects browser to add an effect at the end of this track\'s chain.',
 '.fwc:not([data-tip])':'Close window|Closes this window. Open it again from the same button or menu.',
 '#setX:not([data-tip])':'Close|Closes Settings. Every change is already applied, so there is nothing to save.',
 '#setDone:not([data-tip])':'Done|Closes Settings. Every change is already applied, so there is nothing to save.',
 '#setQ:not([data-tip])':'Search settings|Type a word to find a setting on any page.',
 '.pmlink button:not([data-tip])':'Performance|Opens the Performance page: Light mode, effects and frame rate.',
 '#genTour:not([data-tip])':'Guided tour (F1)|Walks you through the main parts of AudioLab, one step at a time.',
 '#genKeys:not([data-tip])':'Keyboard shortcuts (⌘/)|Every shortcut at a glance, and where you change them.',
 '#pmSl:not([data-tip])':'How light|How far Light mode goes: each step draws less, so a slower computer stays smooth.',
 '#presBtn:not([data-tip])':'Layout presets|Saved layouts of the panels. Pick one, or keep the layout you have now as a new preset.',
 '#set .zm button:not([data-tip])':'Preview|A picture of a track header at this size. Its buttons do nothing here.',
 '#phRst:not([data-tip])':'Standard playhead|Puts the playhead back to how it looks when AudioLab is new.',
 '#ttPre button:not([data-tip])':'Test tone pitch|Sets the test tone to this pitch at once.',
 '#ifdProfSel:not([data-tip])':'Device profile|Tells AudioLab which audio device you use, so its notes and limits fit. Automatic reads the device name.',
 '#pfSave:not([data-tip])':'Save (⌘S)|Saves the project to its file.',
 '#pfSaveAs:not([data-tip])':'Save as (⇧⌘S)|Saves a copy of the project under a new name or in a new place.',
 '#pfOpen:not([data-tip])':'Open (⌘O)|Opens a project file from your computer.',
 '#exGo:not([data-tip])':'Export mix|Renders the song with these settings and saves the audio file.',
 '.kbm [data-km=piano]:not([data-tip])':'Piano|Shows the keyboard piano as piano keys.',
 '.kbm [data-km=qwerty]:not([data-tip])':'QWERTY|Shows which key of your computer keyboard plays which note.',
 '.kbm [data-km=pads]:not([data-tip])':'Pads|Shows the keys as drum pads.',
 '.ibgo:not([data-tip])':'|Jumps to this group in the list.',
 '#ibPlane .ibc:not([data-tip])':'|Click to hear it, double-click to use it. Enter does the same as a click.',
 '#ibGrpOn:not([data-tip])':'Groups|Sorts the list into groups, with a button for each group.',
 '#ibAutoOn:not([data-tip])':'Autoplay|Plays a short phrase with each sound you select.',
 '#ibPh:not([data-tip])':'Phrase to play|What Autoplay plays when you select a sound.',
 '#ibKeys .wk:not([data-tip])':'|Plays this note with the selected sound.',
 '#exFastB:not([data-tip])':'Fast render|Uses every CPU core and the app waits until it is done. Off: a gentle render in the background while you keep working.',
 '.ibzoom button:not([data-tip])':'|Changes how large the sounds in the list are drawn. Fit shows them all.',
 '#ibCancel:not([data-tip])':'Cancel|Closes the browser without changing the track.',
 '#ibAdd:not([data-tip])':'Add|Puts the selected sound on the track.'};
try{Object.assign(TIPS,OV_TIPS)}catch(e){}
/* a labelled control with no text: its name (aria-label, or the text of its label) and its value now */
function ovT3Named(t){const c=t&&t.closest&&t.closest('button,select,input[type=checkbox],input[type=range],[role=slider],[role=switch]');if(!c||c.closest('#tip,#ctxm'))return null;
  let n=(c.getAttribute('aria-label')||'').trim();if(!n){const l=c.closest('label');if(l){const s=l.querySelector('span,b');n=((s?s.textContent:[...l.childNodes].filter(x=>x.nodeType===3).map(x=>x.textContent).join(' '))||'').replace(/\s+/g,' ').trim()}}
  if(!n||n.length>34||/^[a-z]{1,2}$/.test(n))return null;OV_T3.rt.set(c,n+'|');return c}
