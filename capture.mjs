import puppeteer from 'puppeteer-core'
import fs from 'node:fs'
import {execFileSync} from 'node:child_process'
import encoder from '@ffmpeg-installer/ffmpeg'
const browser=await puppeteer.launch({executablePath:process.env.CHROME_PATH||'C:/Program Files/Google/Chrome/Application/chrome.exe'})
fs.mkdirSync('shots',{recursive:true})
const page=await browser.newPage()
await page.setViewport({width:1440,height:1000})
let list='',seconds=0,i=0
async function shot(duration,name=''){
 await new Promise(r=>setTimeout(r,150))
 const path='shots/'+(++i)+'.png'
 await page.screenshot({path})
 if(name)fs.copyFileSync(path,name+'.png')
 seconds+=duration
 list+="file '"+i+".png'\nduration "+duration+"\n"
}
const click=async text=>page.evaluate(t=>[...document.querySelectorAll('button')].find(b=>b.innerText.includes(t)).click(),text)
const wait=async text=>page.waitForFunction(t=>document.body.innerText.includes(t),{},text)
async function slide(title,items){
 await page.setContent('<body style="margin:0;background:#10191f;color:white;font:30px Segoe UI;padding:110px"><div style="color:#38c7a5;font-size:23px;letter-spacing:4px">SENTINEL AI &nbsp; / &nbsp; FIELD NOTES</div><h1 style="font-size:64px;margin:60px 0">'+title+'</h1>'+items.map((x,i)=>'<p style="padding:25px 0;border-top:1px solid #39474f"><span style="color:#38c7a5">0'+(i+1)+'</span> &nbsp; '+x+'</p>').join('')+'</body>')
}
try{
await page.goto('http://127.0.0.1:8080')
await wait('RUNNING')
await shot(12)
for(let t=2;t<=24;t++){
 await page.waitForFunction(n=>document.querySelector('.monitor b')?.innerText==='Frame '+String(n).padStart(2,'0'),{},t)
 await shot(t===10?12:t===14?10:1,t===10?'patrol':t===24?'dashboard':'')
}
await click('Missions');await wait('Mission history');await shot(20)
await click('Frame Explorer')
await page.select('[aria-label="object"]','truck')
await page.waitForFunction(()=>document.querySelectorAll('tbody tr').length===9)
await shot(11);await click('Grid');await shot(10)
await click('Object Intelligence');await wait('T1');await shot(21)
await click('Incident Center');await wait('Inspect decision trace');await page.click('summary');await shot(11)
await click('Evidence 10');await shot(12);await click('Close')
await click('Acknowledge');await wait('Acknowledged');await shot(18)
await click('AI Analyst');await click('Did any vehicle return?');await wait('2 explicit entries');await shot(22)
await click('What should I review first?');await new Promise(r=>setTimeout(r,500));await click('What happened before');await wait('Preceding observations');await shot(22)
await click('Mission Control');await page.select('[aria-label="Dwell threshold"]','6')
await page.select('[aria-label="Playback speed"]','8');await click('Replay')
await wait('Policy comparison');await shot(16,'comparison')
await click('Experimentation Lab');await click('Run experiment');await wait('Export JSON');await shot(24,'lab')
await page.evaluate(()=>window.scrollTo(0,document.body.scrollHeight));await shot(18)
await click('Missions');await page.select('[aria-label="Patrol scenario"]','combined')
await click('Replay');await wait('Critical battery');await shot(25)
await click('System Settings');await wait('SQLite');await shot(20)
await slide('From one patrol to many',['Ordered events per drone keep dwell timers consistent.','A single worker and SQLite suit this bounded demonstration.','Scale with stream partitions, GPU batches and shared storage.','Measure queue lag, alert latency and missed episodes.'])
await shot(336-seconds)
await slide('Starting with the assignment',['First prompt excerpt','“Prioritize a working simulation-based system before actual computer vision.”','“Do not start implementation until I approve the architecture.”','Codex compared three designs and mapped the rubric to tests.'])
await shot(28)
await slide('From one screen to eight',['The expanded brief added incident handling and experiments.','Codex wrote the reducer, API, UI and automated checks.','A test caught an incorrect reference label.','Four distinct tracks produce five visits when a truck returns.'])
await shot(28)
await slide('Verification and limits',['Python tests cover simulation, video and mission isolation.','Chrome checks the operator workflow across all eight screens.','Synthetic accuracy cannot establish field performance.','Next experiment   /   labeled drone footage with occlusions'])
await shot(28)
fs.writeFileSync('shots/list.txt',list+"file '"+i+".png'\n")
console.log(seconds)
}finally{await browser.close()}
execFileSync(encoder.path,['-loglevel','error','-y','-f','concat','-safe','0','-i','shots/list.txt','-vf','fps=5,scale=1556:1080,pad=1920:1080:182:0:color=0x0b111b','-c:v','libx264','-threads','4','-preset','veryfast','-crf','17','-pix_fmt','yuv420p','-t','420','-movflags','+faststart','Walkthrough-visuals.mp4'])
