#!/usr/bin/env node
/** Export an editable SVG as a native-resolution PNG and a vector PDF.
 * Usage: node scripts/export_svg_publication.cjs input.svg output_prefix [width=3840] [height=2160] [dpi=600]
 * Requires playwright and sharp; NODE_PATH may point to the bundled runtime.
 * The SVG viewBox must match the requested aspect ratio.
 */
const fs = require('node:fs/promises');
const path = require('node:path');
const { chromium } = require('playwright');
const sharp = require('sharp');

async function main() {
  const [input, outputPrefix, widthArg='3840', heightArg='2160', dpiArg='600'] = process.argv.slice(2);
  if (!input || !outputPrefix) throw new Error('Specify input.svg and output_prefix.');
  const [width, height, dpi] = [widthArg, heightArg, dpiArg].map(Number);
  if (![width, height, dpi].every(v => Number.isFinite(v) && v > 0)) throw new Error('Invalid dimensions or DPI.');
  const svg = await fs.readFile(input, 'utf8');
  const viewBox = svg.match(/viewBox\s*=\s*["']\s*[-\d.]+\s+[-\d.]+\s+([\d.]+)\s+([\d.]+)\s*["']/);
  if (!viewBox || Math.abs(Number(viewBox[1])/Number(viewBox[2])-width/height) > 0.001) {
    throw new Error('SVG viewBox aspect ratio differs from the requested output.');
  }
  await fs.mkdir(path.dirname(path.resolve(outputPrefix)), { recursive: true });
  const browser = await chromium.launch({ channel: 'msedge', headless: true });
  try {
    const page = await browser.newPage({ viewport: { width, height }, deviceScaleFactor: 1 });
    await page.setContent(`<html><head><meta charset="UTF-8"><style>
      @page { size: ${width/dpi}in ${height/dpi}in; margin: 0; }
      html,body { margin:0; padding:0; width:100%; height:100%; background:white; }
      svg { display:block; width:100vw; height:100vh; }
      @media print { svg { width:${width/dpi}in; height:${height/dpi}in; } }
      </style></head><body>${svg}</body></html>`, { waitUntil:'load' });
    await page.evaluate(() => document.fonts.ready);
    const png = await page.screenshot({ type:'png', fullPage:false });
    await sharp(png).withMetadata({ density:dpi }).png().toFile(outputPrefix+'.png');
    await page.pdf({ path:outputPrefix+'.pdf', width:`${width/dpi}in`, height:`${height/dpi}in`,
      printBackground:true, preferCSSPageSize:true, margin:{ top:0, right:0, bottom:0, left:0 } });
    const meta = await sharp(outputPrefix+'.png').metadata();
    if (meta.width !== width || meta.height !== height || Math.abs(meta.density-dpi)>1) {
      throw new Error('PNG metadata verification failed.');
    }
    console.log(JSON.stringify({ input:path.resolve(input), png:path.resolve(outputPrefix+'.png'),
      pdf:path.resolve(outputPrefix+'.pdf'), width:meta.width, height:meta.height, dpi:meta.density },null,2));
  } finally { await browser.close(); }
}
main().catch(error => { console.error(error); process.exitCode=1; });
