import puppeteer from 'puppeteer-core'
import fs from 'node:fs'
import {spawn,execFileSync} from 'node:child_process'
import encoder from '@ffmpeg-installer/ffmpeg'
const server=spawn('python',['record_server.py'])
const browser=await puppeteer.launch({executablePath:'C:/Program Files/Google/Chrome/Application/chrome.exe',args:['--use-fake-ui-for-media-stream','--use-fake-device-for-media-stream']})
try{
const p=await browser.newPage()
p.on('pageerror',console.error)
await p.goto('http://127.0.0.1:8091')
await (await p.$('#pick')).uploadFile('Walkthrough-visuals.mp4')
await p.waitForSelector('#go:enabled')
await p.click('#go')
await new Promise(r=>setTimeout(r,3500))
console.log(await p.$eval('#state',e=>e.innerText))
await p.click('#stop')
await p.waitForSelector('#save:not([hidden])')
const bytes=await p.evaluate(async()=>Array.from(new Uint8Array(await (await fetch(document.getElementById('save').href)).arrayBuffer())))
fs.writeFileSync('shots/test.webm',Buffer.from(bytes))
execFileSync(encoder.path,['-loglevel','error','-i','shots/test.webm','-map','0:v','-map','0:a','-f','null','-'])
console.log('Both streams decoded')
}finally{server.kill();await browser.close()}
