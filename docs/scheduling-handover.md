# Scheduling handover (28 November 2026, 22:05 Brussels)

For a fresh scheduling chat (the user's Q3): start by reading this file, then docs/streamline-2026-11-28.md and CLAUDE.md. The user is Ilja; keep replies short and simple, with a small table or tree; Brussels time.

## How the work runs
- Every lane is a scheduled task in its own session; each run does one or two steps, releases them, updates docs/lanes/<prefix>-next.md and fires itself again (self-continue, at most 8 runs a day).
- The hourly check is its own scheduled task in a fresh session: **trig_017N7XS9UA85oMj4xTjqa2e9** (Sonnet, push notifications to the user). The old in-chat check trig_01MYTnYEdZXzcsw4N6rifeBc is off.
- The release gate (task GT1 trig_018kvDDLkfvgmKXtipDCvrPX) is being moved to GitHub Actions: the light gate at the end of docs/release-gate.md, about 15 minutes, no freeze. Installed apps get only promoted builds.
- Models: Opus for building lanes and the native engine; Sonnet for winding-down lanes, chores and the hourly check; Fable only for design pick pages (the user's wish).

## Lanes and tasks (scheduled task ids)
| Lane | Task | Id | State |
|---|---|---|---|
| A | DS design round 2 | trig_01Y8jxPJ9eSjMyjmLDXy93yp | building |
| B | ST settings | trig_01XmrGM3c1AxsaKzUUtnPqDn | building |
| C | FT features | trig_01GAwPGGBRKe32TzPfFYnWFY | winding down (Push 1 next week with the user) |
| D | NI ideas | trig_01V3LsgQhVaJoskU4xPyFRpv | winding down |
| E | IN meters | trig_0169XLHGWx1cnEWrE4yxXp6o | building |
| F | OV menus and dialogs | trig_01H34Wy4rrogoA44Q3HyYDBo | building |
| G | SC science look | trig_01Tr63VWkJi3ra74RpG9S1FB | winding down |
| H | XT extensions | trig_01JobyVfhq4WzhEpBrsyZUiP | winding down |
| I | DV devices | trig_01EJrE1Z5WYdnaiZmXnRWEfW | building |
| J | LT live playing | trig_01Gq9939t6BmHZg2kDpTy1Ah | building |
| K | MX mixing (Dual Path Latency, tag AudioLab Pro Technology) | trig_014NeXLuFtzRXDrr41bJ65xx | building |
| L | SND sounds | trig_01Rg96icYraTsGvQAzch5ZEg | building |
| M | LM lessons | trig_01AxRMmsbLWpzmuj9z6QT1Wp | paused until next week |
| N | SQ sound quality (Hi-Fi) | trig_01WL1Zn6GLvmSUuNuvxa2YbH | building |
| O | UV view engine | trig_01QeWfXD4fE8h8GWBH5YtZG7 | building |
| P | CF comfort | trig_01WAyYDj226CQFZxXVYitYYE | winding down |
| Q | WS start screen (WS-F, WS-2, WS-3) | trig_01HJ5Yj5SzBwu12qBHJUmm2Z | building |
| R | SG stem split loading bar | trig_014TrfQnKFRTsWB4bxyKfbcf | done (switched off) |
| S | TM themes | trig_018xDJoHeyubbTH8BueenKpP | building |
| - | NB native: toolkit, effects, VST3, packaging | trig_01GZPED76DuzQ8QVHZ4w6Xyp | building |
| - | NB2 native: instruments | trig_01XG3K9942sX1vT8PNbHDtpB | building |
| - | IC14 ship icon (G3, picker E6d-1 and E6c-3, small S3e) | trig_01W2HWpmNy8BdNdEQq4CRuxY | finishing |
| - | AB2 About tabs (Design, AB2b, AB2c Sound engine) | trig_013MSukb2mvEwHEkHiZEUnRj | building |
| - | GT1 faster gate | trig_018kvDDLkfvgmKXtipDCvrPX | building |
| - | MB1 final desktop builds | trig_01RCsTxSiFwTukcJiR18QgYJ | waits for the end |
| - | RG old gate | trig_01DocQFFsdehNNRqpZZcqQEF | only for a stale freeze |

## What comes next
- Milestone 1 (a checkpoint, nothing waits for it): a GitHub release of the pre-native version when the building lanes are done; the hourly check starts task MR1.
- Then the final Mac DMG and Windows installer (MB1), and the native Mac app when NB and NB2 are ready.
- Next week: Push 1 with the user, extensions scripts and own themes, lessons, the science look, the remaining ideas and features, the other native devices.
- Open for the user: the ASIO licence (D7), any time.

## Switched off (finished one-off tasks, Q5)
IC5 to IC13, TH1, TH2, WS-0c, WS-0d, SG1, SG2, MG1, NL5, the old in-chat check. Kept: RG (stale freeze only), MB1 (final builds), LM (paused).

## Starting the fresh scheduling chat
Open a new chat in the AudioLab Pro project and say: "continue the AudioLab scheduling". It reads this file first.
