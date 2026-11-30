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
b.mac.extraResources.push(eng);
b.mac.target = [{ target: 'zip', arch: ['arm64'] }]; b.mac.artifactName = file;
b.linux = Object.assign({}, b.linux, { target: ['dir'], extraResources: [eng], artifactName: file, executableName: 'audiolab-native-test' });
b.publish = null;
fs.writeFileSync(pj, JSON.stringify(p, null, 2) + '\n');
console.log(NAME + ' ' + ver + ': ' + file);
