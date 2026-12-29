import { chromium } from 'playwright-core'
import fs from 'node:fs'
import path from 'node:path'
import {pathToFileURL, fileURLToPath} from 'node:url'
const here = path.dirname(fileURLToPath(import.meta.url))
const model = path.resolve(process.argv[2]??path.join(here,'../../index.html'))
const fallback=path.join(process.env.HOME,'Library/Caches/ms-playwright/chromium_headless_shell-1259/chrome-headless-shell-mac-arm64/chrome-headless-shell')
const browser=await chromium.launch({headless:true,executablePath:fs.existsSync(fallback)?fallback:undefined,args:['--enable-unsafe-swiftshader','--use-angle=swiftshader']})
const p=await browser.newPage({viewport:{width:1140,height:840},reducedMotion:'reduce'})
const errors=[]
p.on('pageerror',e=>errors.push(String(e)))
p.on('console',e=>{if(e.type()==='error')errors.push(e.text());if(['error','warning'].includes(e.type()))console.log(e.type(),e.text().slice(0,350))})
p.on('request',r=>{if(!/^(blob:|file:|data:)/i.test(r.url()))errors.push('unexpected request: '+r.url())})
try{
await p.goto(pathToFileURL(model).href)
await p.waitForSelector('#status[aria-busy="false"]',{state:'attached',timeout:70000})
if(await p.isVisible('#status'))throw Error(await p.innerText('#status'))
console.log('Loaded',model)
async function snap(view){
  await p.waitForTimeout(120)
  await p.screenshot({path:path.join(here,'preview_'+view+'.png'),timeout:60000})
  console.log('Saved '+view)
}
await snap('front')
for(let name of ['back','side','face']){
  await p.locator('[data-view='+name+']').click()
  await p.locator('[data-view='+name+'][aria-pressed=true]').waitFor()
  await snap(name)
}
await p.locator('#home').click()
await p.locator('[data-view=front][aria-pressed=true]').waitFor()
await p.waitForTimeout(120)
await p.mouse.move(505,470);await p.mouse.down();await p.mouse.move(575,470,{steps:3});await p.mouse.up()
await p.mouse.wheel(0,-340)
await p.mouse.down({button:'right'});await p.mouse.move(605,560,{steps:2});await p.mouse.up({button:'right'})
if(await p.locator('[data-view][aria-pressed=true]').count())errors.push('Failed to release selected view')
await p.locator('#spin').click()
await p.locator('#spin[aria-pressed=true]').waitFor()
await p.locator('#home').click()
await p.setViewportSize({width:390,height:844})
await snap('mobile')
if(errors.length)throw Error(errors.join('\n'))
console.log('PASS')
}finally{await browser.close()}
