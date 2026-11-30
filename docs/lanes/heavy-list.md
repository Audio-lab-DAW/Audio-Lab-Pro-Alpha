# Heavy list (too big for the live fix session)

Handed to the tasks manager chat on 30 Nov and removed here, so nothing is planned twice. New items go under "New items".
On 1 Dec the Planned and Done entries were cleared (earlier numbers H1 to H22 are taken; the old text is in git history). The next free number is H24.

## New items
- H23 windows' glass shows controls too (live session, user, 1 Dec): a window over the app (Settings with Glass transparency) shows clips and device display canvases blurred, but not the devices' dials and values, the transport bar buttons, the device chain tabs or the track headers. They are page elements, and the floating glass (GLF: glfSrc, glfFlats, glfCands; devices DVG) only samples the arrangement scene and canvases. Wanted: just these four, blurred, without live backdrop-filter and with no extra CPU while no window covers them (e.g. cheap painted copies redrawn only when they change). Widened by the user, 1 Dec: this is for EVERY glass UI element, not only windows: each shows what is behind it, blurred, and is quite clear at Glass transparency 100%, including the track headers with the arrangement running behind them (build together with H19, already with the tasks manager, which draws the clips and grid under the header column).
