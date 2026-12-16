// Run from renderer/. Bundle and open Chrome once for the whole review.
const {createRequire} = require("node:module");
const path = require("node:path");
const local = createRequire(path.resolve("package.json"));
const {bundle} = local("@remotion/bundler");
const {openBrowser, selectComposition, renderMedia} = local("@remotion/renderer");
const {readFileSync} = require("node:fs");
const read = file => JSON.parse(readFileSync(file, "utf8"));

async function main() {
  const {props, jobs} = read(process.argv[2]);
  const serveUrl = await bundle({entryPoint: path.resolve("src/index.ts")});
  const browser = await openBrowser("chrome");
  try {
    const options = {serveUrl, inputProps: props, puppeteerInstance: browser};
    const composition = await selectComposition({...options, id: "MainVideo"});
    for (const job of jobs) {
      console.log(job.file);
      await renderMedia({...options, composition, codec:"h264", scale: 1/3,
        frameRange: [job.start, job.end], outputLocation:job.file,
        isProduction:false, overwrite:true, concurrency:4, crf:16});
    }
  } finally {
    await browser.close({silent:true});
  }
}
main().catch(e=>{console.error(e); process.exitCode=1;});
