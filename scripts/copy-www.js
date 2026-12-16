// 把網頁檔複製到 www/（Capacitor 打包用）與 _site/（GitHub Pages 用），並寫入版本號
//   BUILD  = 環境變數 BUILD（GitHub Actions 的 run_number），沒有就是開發版
//   NATIVE = App 本體相關檔案的雜湊；這些檔案有改，已安裝的 App 才會提示重新安裝 APK
const fs = require('fs'), path = require('path'), crypto = require('crypto');
const ITEMS = ['index.html', 'manifest.webmanifest', 'icons', 'vendor'];
// vendor（內建地圖程式與台灣輪廓）也算 App 本體：舊 APK 沒有這些檔，改了要提示重裝
const NATIVE_FILES = ['vendor', 'capacitor.config.json', 'package.json', 'package-lock.json', 'android-res', 'native', '.github/workflows/build.yml'];

function walk(p, out) {
  if (!fs.existsSync(p)) return out;
  if (fs.statSync(p).isDirectory()) for (const f of fs.readdirSync(p).sort()) walk(path.join(p, f), out);
  else out.push(p);
  return out;
}
const h = crypto.createHash('sha256');
for (const f of NATIVE_FILES.flatMap(x => walk(x, []))) {
  h.update(f.split(path.sep).join('/'));
  h.update(fs.readFileSync(f).toString('binary').replace(/\r\n/g, '\n'));
}
const NATIVE = h.digest('hex').slice(0, 12);
const BUILD = process.env.BUILD || '0';

for (const out of process.argv.slice(2).length ? process.argv.slice(2) : ['www']) {
  fs.rmSync(out, { recursive: true, force: true });
  for (const it of ITEMS) fs.cpSync(it, path.join(out, it), { recursive: true });
  const ix = path.join(out, 'index.html');
  // 啟動器與主程式各有一組版本號，全部換掉
  let html = fs.readFileSync(ix, 'utf8').split("'__BUILD__'").join(`'${BUILD}'`).split("'__NATIVE__'").join(`'${NATIVE}'`);
  // App 內建版加上 Capacitor 的 JS（呼叫 App 內下載安裝的原生功能用）
  const cap = 'node_modules/@capacitor/core/dist/capacitor.js';
  if (out === 'www' && fs.existsSync(cap)) {
    fs.copyFileSync(cap, path.join(out, 'capacitor.js'));
    html = html.replace(/<script>\r?\n\{/,'<script src="capacitor.js"></script>\n<script>\n{');
  }
  fs.writeFileSync(ix, html);
  fs.writeFileSync(path.join(out, 'version.json'), JSON.stringify({ build: Number(BUILD), native: NATIVE }) + '\n');
  console.log('copied to', out, 'build', BUILD, 'native', NATIVE);
}
