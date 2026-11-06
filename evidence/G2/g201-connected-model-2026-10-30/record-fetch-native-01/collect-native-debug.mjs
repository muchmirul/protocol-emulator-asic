import { readFile, writeFile } from "node:fs/promises";
import { join } from "node:path";
import { collectDebugRecording } from "/home/dev/chipsim-sync-20261027/src/hdl/debug/collector.js";
import { readWaveform } from "/home/dev/chipsim-sync-20261027/src/hdl/io.js";
import { inventoryStandalone } from "/home/dev/chipsim-sync-20261027/src/design/standalone.js";
const root = process.argv[2];
const readJSON = async name => JSON.parse(await readFile(join(root, name), "utf8"));
const project = await readJSON("project.json");
const sourceIdentity = await readJSON("source-identity.json");
const sources = await Promise.all(sourceIdentity.map(async item => ({
  id: "source:" + item.file, path: item.file, sha256: item.sha256,
  text: await readFile(join(root, "sources", item.file), "utf8")
})));
const stages = await readJSON("diagnostics.json");
const doctor = await readJSON("debug-doctor.json");
const recording = collectDebugRecording({
  project, sourceRoot: join(root, "sources"), sources,
  tools: doctor.tools.filter(item => item.language === "verilog"), stages,
  design: await readFile(join(root, "design.jsonl"), "utf8"),
  stream: await readFile(join(root, "events.jsonl"), "utf8")
});
await writeFile(join(root,"debug.json"), JSON.stringify(recording)+"\n");
const waveform = await readWaveform(join(root,"trace.vcd"));
await writeFile(join(root,"waveform.json"), JSON.stringify(waveform)+"\n");
const result = {format:"chipsim-hdl-result",version:1,ok:stages.every(s=>s.ok)&&recording.status.complete,
  root, project, sources: sourceIdentity, tools: recording.run.tools, stages,
  error: recording.status.complete ? null : recording.status.reason,
  captureMethod:"manual native +compact/+vcd with unchanged sources; existing ChipSim collector API",
  artifacts: {result:join(root,"result.json"),diagnostics:join(root,"diagnostics.json"),
    observer:join(root,"events.jsonl"),design:join(root,"design.jsonl"),debug:join(root,"debug.json"),
    vcd:join(root,"trace.vcd"),waveform:join(root,"waveform.json")},
  tui:["node","/home/dev/chipsim-sync-20261027/scripts/chipsim.mjs","--hdl-debug",join(root,"debug.json")]
};
await writeFile(join(root,"result.json"),JSON.stringify(result,null,2)+"\n");
await inventoryStandalone(root,"hdl",result);
console.log(JSON.stringify({ok:result.ok,status:recording.status,capabilities:recording.capabilities,
  sources:recording.sources.map(s=>({id:s.id,sha256:s.sha256})),objects:recording.design.objects.length,
  connections:recording.design.connections.length,events:recording.events.length,diagnostics:recording.diagnostics},null,2));
if(!result.ok) process.exitCode=1;
