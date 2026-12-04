// Task AS: the small "Claude API key" window (desktop/as-assistant.js). It can only hand a key to the main process; it never reads one back.
const { contextBridge, ipcRenderer } = require('electron');
contextBridge.exposeInMainWorld('asKey', { save: (k) => ipcRenderer.invoke('al:as-key-save', String(k || '')) });
