import {readFile,writeFile} from 'node:fs/promises';
import {debugVCD} from '/home/dev/chipsim-sync-20261027/src/hdl/debug/model.js';
import {validateDebugSession} from '/home/dev/chipsim-sync-20261027/src/hdl/debug/recording.js';
const dir=process.argv[2];
const session=JSON.parse(await readFile(dir+'/record-fetch.session.json','utf8'));
validateDebugSession(session);
await writeFile(dir+'/observer-projection.vcd',debugVCD(session.recording));
console.log('Portable session validated; observer timestamp projection exported (not event equivalence).');
