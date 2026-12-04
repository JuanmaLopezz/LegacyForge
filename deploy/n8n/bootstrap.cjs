// Runs in the optional initialization container while the n8n service is stopped.
const fs = require("node:fs");
const crypto = require("node:crypto");
const { execFileSync } = require("node:child_process");
const workflow = "/opt/forge/search.json";
const marker = "/home/node/.n8n/legacyforge-bootstrap.sha256";
function key(name) {
  const value = fs.readFileSync("/run/secrets/" + name, "utf8").trim();
  if (!/^[!-~]{32,256}$/.test(value)) throw new Error("Invalid local service credential");
  return value;
}
const credentials = [
  {id:"LegacyForgeHook01", name:"LegacyForge webhook", type:"httpHeaderAuth",
   data:{name:"X-LegacyForge-Webhook", value:key("webhook_key")}},
  {id:"LegacyForgeRead01", name:"LegacyForge API reader", type:"httpHeaderAuth",
   data:{name:"Authorization", value:"Bearer " + key("api_reader")}}
];
const serialized = JSON.stringify(credentials);
const fingerprint = crypto.createHash("sha256").update(serialized).update(fs.readFileSync(workflow)).digest("hex");
if (fs.existsSync(marker) && fs.readFileSync(marker,"utf8") === fingerprint) {
  console.log("Local search workflow already provisioned.");
} else {
  const dir = fs.mkdtempSync("/tmp/legacyforge-");
  const file = dir + "/credentials.json";
  try {
    fs.writeFileSync(file,serialized,{mode:0o600,flag:"wx"});
    execFileSync("n8n",["import:credentials","--input",file],{stdio:"inherit"});
    execFileSync("n8n",["import:workflow","--input",workflow],{stdio:"inherit"});
    execFileSync("n8n",["publish:workflow","--id","LegacyForgeSearch01"],{stdio:"inherit"});
    fs.writeFileSync(marker,fingerprint,{mode:0o600});
  } finally {
    if (fs.existsSync(file)) fs.unlinkSync(file);
    fs.rmdirSync(dir);
  }
}
