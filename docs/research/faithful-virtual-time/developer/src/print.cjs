const {chromium}=require('playwright')
const path=require('node:path')
const {pathToFileURL}=require('node:url')
const out=process.argv[2]
const url=pathToFileURL(path.resolve('what-your-fake-timers-arent-testing.html')).href
const assert=require('node:assert/strict')
async function run() {
  const browser=await chromium.launch({executablePath:process.env.BROWSER_PATH||undefined,headless:true})
  try{
    const errors=[]
    async function open(js=true){
      const page=await browser.newPage({javaScriptEnabled:js})
      page.on('pageerror',e=>errors.push(e.message))
      await page.route(/^(https?:|wss?:)/,r=>{errors.push(r.request().url());return r.abort()})
      await page.goto(url)
      await page.evaluate(()=>document.fonts.ready)
      return page
    }
    const page=await open()
    await page.emulateMedia({media:'print'})
    await page.setViewportSize({width:658,height:912})
    const height=await page.locator('section').evaluateAll(all=>all.map(s=>[s.id, Math.ceil(s.getBoundingClientRect().height)]))
    console.log('Section heights for 912px',height)
    for(const format of ['Letter','A4']){
      await page.pdf({path:path.join(out,format+'.pdf'),format,printBackground:true,tagged:true,outline:true})
    }
    if(process.argv[3]==='all') await require('./tests.cjs')(open,out)
    assert.deepEqual(errors,[])
  }finally{await browser.close()}
}
run().catch(e=>{console.error(e);process.exitCode=1})
