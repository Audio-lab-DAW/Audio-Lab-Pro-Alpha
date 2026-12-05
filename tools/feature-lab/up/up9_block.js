/* ===== v0.000 (task UP9, lane U, polish pass round 2, area 1: the transport bar, the top bar, the Performance screen).
   Found at 2194x1139 at 1.75x, dark and Light: the Performance screen's "Heaviest tracks" head said "web engine, per track (task FT-F37)",
   an internal task name in visible text, and the long line wrapped the head onto two lines. The same words went into Copy report.
   Fix: the task name is dropped where the costs leave ftF37Costs (lane I2's function stays as it is; this wraps it, so FT_HOOKS.cpu.costs,
   which keeps the original, is unchanged). Transport and top bar: no other text under AA, nothing cut (taskUP_1 and taskUP_9).
   Also (the release gate of 5 Dec, v0.668, taskUP_6): with Performance mode off, Settings > Performance dims its whole slider to .45,
   which takes the stop names down to 2.4:1 (Lighter, Full effects) and 3.4:1 (Lightest). The slider now dims to .82: still plainly off
   (grey track and rings), the names reach AA. */
{const up9Base=ftF37Costs;ftF37Costs=function(){const c=up9Base.apply(this,arguments);if(c&&typeof c.src==='string')c.src=c.src.replace(/\s*\(task [^)]*\)/g,'');return c}}
{const st=document.createElement('style');st.id='upCss9';st.textContent='#setBody section[data-page=perf].pmoff .pmsl{opacity:.82}';document.head.appendChild(st)}
/* ===== end of task UP9 ===== */
