// pixelfx 이펙트 하나를 정해 둔 버전으로 렌더해 Unity로 넘긴다.
//   node Tools/pixelfx/export.mjs <id> [--name 이름] [--opts JSON] [--seed N]
//   예) node Tools/pixelfx/export.mjs ice/frost-nova --opts '{"palette":["#102","#215","#43a","#8cf","#fff"]}'
// 결과: Assets/Resources/Art/FX/<이름>.png + .json (Unity에서는 PixelFxImporter가 프레임을 자른다)
import { execFileSync } from "node:child_process";
import { existsSync, mkdirSync, readdirSync, readFileSync, writeFileSync, copyFileSync, rmSync } from "node:fs";
import { dirname, join, resolve } from "node:path";
import { fileURLToPath } from "node:url";

// 버전을 올릴 때는 이 두 줄만 바꾼다
const REPO = "https://github.com/patch-gg/pixelfx";
const COMMIT = "5294518ce7c72e48b6100a744596e0acf57f2826";

const here = dirname(fileURLToPath(import.meta.url));
const project = resolve(here, "../..");
const vendor = join(here, "vendor");
const outDir = join(project, "Assets/Resources/Art/FX");

const args = process.argv.slice(2);
const id = args.find((a, i) => !a.startsWith("--") && !args[i - 1]?.startsWith("--"));
const flag = (k) => { const i = args.indexOf(`--${k}`); return i >= 0 ? args[i + 1] : undefined; };
if (!id) {
  console.error("usage: node Tools/pixelfx/export.mjs <category/name> [--name 이름] [--opts JSON] [--seed N]");
  process.exit(1);
}
const name = flag("name") ?? "fx_" + id.replace(/[^a-zA-Z0-9]+/g, "_");
if (!/^[A-Za-z0-9_-]+$/.test(name)) { console.error(`이름에 쓸 수 없는 글자: ${name}`); process.exit(1); }

const git = (...a) => execFileSync("git", a, { cwd: vendor, encoding: "utf8", stdio: "pipe" }).trim();

// 1. 고정 버전 받기 (이미 그 커밋이면 건너뜀)
if (!existsSync(join(vendor, ".git"))) {
  mkdirSync(vendor, { recursive: true });
  git("init", "-q");
  git("remote", "add", "origin", REPO);
}
// Patch Pixel 폰트는 MIT 대상이 아니라 쓰지 않는다 → 받지 않는다 (렌더는 src/core/font.js 글자만 씀)
git("sparse-checkout", "set", "--no-cone", "/*", "!/gallery/fonts/");
let head = "";
try { head = git("rev-parse", "HEAD"); } catch {}
if (head !== COMMIT) {
  console.log(`pixelfx ${COMMIT.slice(0, 7)} 받는 중...`);
  git("fetch", "-q", "--depth", "1", "origin", COMMIT);
  git("checkout", "-q", "--force", COMMIT);
}

// 2. 스프라이트 시트 렌더
const tmp = join(vendor, ".export");
rmSync(tmp, { recursive: true, force: true });
const renderArgs = ["tools/render.mjs", id, "--sheet", "--no-actor", "--out", tmp];
if (flag("opts")) renderArgs.push("--opts", flag("opts"));
if (flag("seed")) renderArgs.push("--seed", flag("seed"));
execFileSync(process.execPath, renderArgs, { cwd: vendor, stdio: "inherit" });

// 3. Unity로 복사 (JSON의 image 이름도 맞춘다)
const dir = join(tmp, ...id.split("/"));
const json = existsSync(dir) && readdirSync(dir).find((f) => f.endsWith(".json"));
if (!json) { console.error(`시트를 찾지 못함: ${dir}`); process.exit(1); }
const sheet = JSON.parse(readFileSync(join(dir, json), "utf8"));
mkdirSync(outDir, { recursive: true });
copyFileSync(join(dir, sheet.meta.image), join(outDir, `${name}.png`));
sheet.meta.image = `${name}.png`;
writeFileSync(join(outDir, `${name}.json`), JSON.stringify(sheet, null, 1));
const p = sheet.meta.pixelfx;
console.log(`-> Assets/Resources/Art/FX/${name}.png  ${p.frames}프레임 ${p.frameSize.join("x")} ${p.fps}fps ${p.loop ? "반복" : "1회"}`);
