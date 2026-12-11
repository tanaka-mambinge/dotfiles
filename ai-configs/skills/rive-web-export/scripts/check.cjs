// Loads .riv files with the same player a website uses, without opening a browser.
//
//   cd <website folder with @rive-app/canvas-single installed>
//   node check.cjs file.riv [more.riv ...]
//
// Exits 1 if any file does not load. The player never says why, so to find the cause,
// cut entries from the file until it loads (see SKILL.md).
const fs = require("fs");
const files = process.argv.slice(2);
if (!files.length) {
  console.error("usage: node check.cjs file.riv [more.riv ...]");
  process.exit(1);
}

// just enough of a browser for the player to start
global.window = global;
global.self = global;
global.document = {
  currentScript: null,
  createElement: () => ({ getContext: () => null, style: {}, addEventListener() {} }),
  body: { appendChild() {} },
};
global.addEventListener = () => {};
global.requestAnimationFrame = () => 0;
global.cancelAnimationFrame = () => {};
// pictures only have to arrive, not be drawn: say each one loaded
global.Image = class {
  set src(_) {
    this.width = this.height = 1;
    setTimeout(() => this.onload && this.onload());
  }
};

const player = require(require.resolve("@rive-app/canvas-single", { paths: [process.cwd()] }));

player.RuntimeLoader.awaitInstance().then(async (runtime) => {
  let failed = 0;
  for (const path of files) {
    const file = await runtime.load(new Uint8Array(fs.readFileSync(path)), undefined, false).catch(() => null);
    const loaded = Boolean(file && file.artboardCount());
    failed += !loaded;
    console.log(`${loaded ? "loads" : "DOES NOT LOAD"}  ${path}`);
  }
  process.exit(failed ? 1 : 0);
});
