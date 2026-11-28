# AudioLab release channel (written only by the release gate)

Installed desktop apps from task RG2 on read `app-version.json` here and download the `index.html` it names from this branch;
its sha256 must match. Every commit is one promotion of a build that passed every check of tools/release-gate on main.
Do not push to this branch by hand. See docs/release-gate.md on main.
