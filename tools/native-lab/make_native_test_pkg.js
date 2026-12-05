// task NB: turns desktop/package.json into the native test app's (used by .github/workflows/native-app.yml and by the
// packaged-app check on Linux). The name: "AudioLab Pro Native Test" (the user, 30 Nov 07:36) until the user confirms on
// his Mac that VST3 plug-ins load and play through the native engine; then "AudioLab Pro Native" (AL_NATIVE_NAME).
// Kept exactly: the appId com.audiolab.nativetest (macOS keys its permissions on it) and the settings folder, which
// desktop/main.js sets to '<appData>/AudioLab Studio' whatever the app is called.
//   node tools/native-lab/make_native_test_pkg.js            (in the repo root; writes desktop/package.json)
'use strict';
const fs = require('fs'), path = require('path');
const ROOT = path.join(__dirname, '..', '..'), D = path.join(ROOT, 'desktop');
const NAME = process.env.AL_NATIVE_NAME || 'AudioLab Pro Native Test';
const ver = (/const VERSION='([\d.]+)'/.exec(fs.readFileSync(path.join(ROOT, 'index.html'), 'utf8')) || [])[1];
if (!ver) throw new Error('VERSION not found in index.html');
const pj = path.join(D, 'package.json'), p = JSON.parse(fs.readFileSync(pj, 'utf8')), b = p.build;
p.productName = b.productName = NAME; b.appId = 'com.audiolab.nativetest';
const file = NAME.replace(/\s+/g, '-') + '-' + ver + '-${arch}.${ext}';   // e.g. AudioLab-Pro-Native-Test-0.387-arm64.zip
const eng = { from: 'bin/alengine', to: 'bin/alengine' };
b.mac.extraResources = (b.mac.extraResources || []).filter(x => fs.existsSync(path.join(D, typeof x === 'string' ? x : x.from)));
// task NB H25: the engine's version and protocol beside it, so the update window and About can say which engine this app carries
const src = fs.readFileSync(path.join(ROOT, 'native', 'engine', 'engine_main.cpp'), 'utf8');
const rd = /\\"ev\\":\\"ready\\",\\"engine\\":\\"alengine ([\d.]+)\\".*?\\"protocol\\":(\d+)/.exec(src);
if (!rd) throw new Error('engine ready line not found in engine_main.cpp');
fs.mkdirSync(path.join(D, 'bin'), { recursive: true });
fs.writeFileSync(path.join(D, 'bin', 'alengine-version.json'), JSON.stringify({ engine: 'alengine ' + rd[1], engineVersion: rd[1], protocol: +rd[2] }) + '\n');
const engV = { from: 'bin/alengine-version.json', to: 'bin/alengine-version.json' };
// task RN: the Fortuan icon next to 421Brain, so the plug-in host (alengine's plug-in windows) shows it (plug_ui_mac.mm)
const rnIcon = { from: 'icon-assets/fortuan-icon.png', to: 'bin/fortuan-icon.png' };
b.mac.extraResources.push(eng, engV, rnIcon);
b.mac.target = [{ target: 'zip', arch: ['arm64'] }]; b.mac.artifactName = file;
b.linux = Object.assign({}, b.linux, { target: ['dir'], extraResources: [eng, engV], artifactName: file, executableName: 'audiolab-native-test' });
// task NB N3 W6 part 1: the Windows Native Test installer (NSIS, a normal full installer per user; built for information on
// GitHub's Windows machine in native-ci.yml, not published yet). Its own appId keeps it apart from the Developer Release.
const engW = { from: 'bin/alengine.exe', to: 'bin/alengine.exe' };
if (b.win) {
  b.win = Object.assign({}, b.win, { target: [{ target: 'nsis', arch: ['x64'] }], artifactName: file,
    extraResources: (b.win.extraResources || []).filter(x => fs.existsSync(path.join(D, typeof x === 'string' ? x : x.from))).concat([engW, engV]) });
  b.nsis = Object.assign({}, b.nsis, { artifactName: NAME.replace(/\s+/g, '-') + '-Setup-' + ver + '.${ext}', shortcutName: NAME, uninstallDisplayName: NAME });
}
b.publish = null;
fs.writeFileSync(pj, JSON.stringify(p, null, 2) + '\n');
console.log(NAME + ' ' + ver + ': ' + file);
