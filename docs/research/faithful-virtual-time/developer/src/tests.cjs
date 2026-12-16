const path=require('node:path')
const assert=require('node:assert/strict')
const races=require('./timeouts.json')
const data=require('./observations.json')
module.exports=async (open,out)=>{
  const page=await open(), plain=await open(false)
  // Only the test page loads this separate native-timer illustration.
  const script=require('node:fs').readFileSync(path.resolve('turn.mjs'),'utf8')
  const sample=await page.evaluate(async text => {
    const demo=await import('data:text/javascript;charset=utf-8,'+encodeURIComponent(text))
    return demo.default
  },script)
  assert.deepEqual(sample.events.map(e=>e.event),['start','resolve','return','reply','control'])
  assert.ok(sample.events[0].ms<100 && sample.events[1].ms>=110)
  console.log('Native timer illustration in Chrome',JSON.stringify(sample))
  const btn=(id,value)=>page.locator('#'+id+' button[data-value="'+value+'"]')
  const answer=id=>page.locator('#'+id+' [role=status]').textContent()
  const choose=(id,value)=>btn(id,value).click({timeout:3000})
  const pick=async (id,row,value)=>page.locator('#'+id+' .buttons').nth(row).locator('[data-value="'+value+'"]').click({timeout:3000})
  const through=page.locator('nav details > button.plain')
  const summary=page.locator('nav summary')
  async function checkSwitch() {
    assert.ok(await through.isVisible())
    assert.ok((await through.boundingBox()).height>=44)
    await through.click()
    assert.equal(await page.locator('.widget:visible').count(),0)
    assert.equal(await page.locator('.solution:visible').count(),8)
    await through.click()
    assert.equal(await page.locator('.widget:visible').count(),10)
    assert.equal(await page.locator('.solution:visible').count(),8)
  }
  assert.equal(await page.locator('.solution:visible').count(),8)
  assert.equal(await plain.locator('.solution:visible').count(),8)
  assert.equal(await page.locator('.widget [role=status]:empty').count(),10)
  await checkSwitch()
  for (const w of [1440,1280,768,390,320]) {
    for(const p of [page,plain]) {
      await p.setViewportSize({width:w,height:895})
      const metrics=await p.evaluate(()=>{
        const n=[...document.querySelectorAll('section,table,pre,svg,.widget:not(:empty),body,main,nav')].filter(t=>t.scrollWidth>t.clientWidth+1).map(t=>t.tagName+' '+t.id)
        const a=[...document.querySelectorAll('a[href^="#"]')].filter(a=>!document.getElementById(a.hash.slice(1)))
        const overlap=[...document.querySelectorAll('svg')].flatMap(svg=>{
          const texts=[...svg.querySelectorAll('text')].map(t=>[t.textContent,t.getBoundingClientRect()])
          return texts.flatMap(([t,b],i)=>texts.slice(0,i).filter(([s,r])=>b.left+1<r.right && b.right>r.left+1 && b.top+1<r.bottom && b.bottom>r.top+1).map(([s])=>[s,t]))
        })
        const nav=document.querySelector('nav').getBoundingClientRect(), main=document.querySelector('main').getBoundingClientRect()
        return {n,bad:a.length,overlap,nav:nav.right>main.left&&nav.bottom>main.top+1,
            art:document.querySelectorAll('figure svg[aria-label]').length,
            topics:document.querySelectorAll('section').length,
            quotes:document.querySelectorAll('[data-note]').length,
            widgets:document.querySelectorAll('.widget:not(:empty)').length}
      })
      assert.deepEqual(metrics,{n:[],bad:0,overlap:[],nav:false,art:10,topics:15,quotes:17,widgets:p===page?10:0},'layout at '+w+' '+JSON.stringify(metrics))
    }
    if(w===320){
      await summary.click()
      await checkSwitch()
      assert.ok(await page.evaluate(()=>document.body.scrollWidth<=innerWidth))
      await summary.click()
    }
    if(w===1440||w===390||w===320){
      await page.evaluate(()=>window.scrollTo(0,0))
      await page.screenshot({path:path.join(out,'top'+w+'.png')})
      await page.locator('#start').screenshot({path:path.join(out,'story'+w+'.png')})
    }
    console.log(w+' px checked with and without scripts, ten diagrams and local links')
  }
  const noJS=await plain.locator('main [data-note]').allTextContents()
  assert.deepEqual(noJS,await page.locator('main [data-note]').allTextContents())
  const links=page.locator('.widget a')
  assert.equal(await links.count(),10)
  assert.equal(await page.locator('#race a').getAttribute('href'),'#timeout')
  assert.equal(await page.locator('#compare a').getAttribute('href'),'#times')
  for (let i=0;i<10;i++){
    const a=links.nth(i)
    await a.click()
    const href=await a.getAttribute('href')
    assert.equal(new URL(page.url()).hash,href)
    assert.ok(await page.locator(href).isVisible())
  }
  await page.reload()
  await page.evaluate(()=>history.replaceState(null,'',location.pathname))
  await page.reload()
  const listing=page.locator('#start pre code')
  const printed=await plain.locator('#start pre code').innerText()
  const source=require('node:fs').readFileSync(path.resolve('try-it.mjs'),'utf8').trim()
  assert.equal(printed,source)
  assert.equal(await listing.innerText(),printed)
  const alternate=printed.replace('demo(90)','demo(110)')
  assert.notEqual(alternate,printed)
  function checkLog(rows) {
    assert.equal(rows.length,3)
    const names=rows.map(r=>r[0]), times=rows.map(r=>r[1])
    assert.deepEqual([...names].sort(),['result','timer','work'])
    assert.ok(times.every((v,i)=>Number.isInteger(v) && v>=0 && (!i||v>=times[i-1])))
    assert.ok(times[names.indexOf('result')]>=110)
    assert.ok(names.indexOf('work') < names.indexOf('result'))
    if (names[0]==='work') assert.deepEqual(names,['work','result','timer'])
    return names[0]==='work'?'result':'timer'
  }
  for(const [index,at] of ['90','110'].entries()) {
    if(index===0) {
      await btn('race',at).focus()
      await page.keyboard.press('Enter')
    } else await choose('race',at)
    await page.locator('#race [data-outcome]').waitFor({timeout:5000})
    const log=(await page.locator('#race [role=status] code').innerText()).split('\n').map(row=>{
      const [,event,t]=row.match(/^(\w+)\s+(\d+) ms$/)
      return [event,Number(t)]
    })
    const winner=checkLog(log)
    assert.equal(await page.locator('#race [role=status]').getAttribute('data-outcome'),winner)
    assert.ok((await answer('race')).includes(winner==='result'?'result handler ran first':'timer ran first'))
    const code=await listing.innerText()
    assert.equal(code,at==='90'?printed:alternate)
    // A fresh blank tab cannot supply functions or variables from the article.
    const blank=await page.context().browser().newPage()
    const messages=[]
    blank.on('console',m=>messages.push(m))
    const done=blank.waitForEvent('console',{predicate:()=>messages.length===3,timeout:5000})
    await blank.evaluate(async text=>{
      await import('data:text/javascript;charset=utf-8,'+encodeURIComponent(text))
    },code)
    await done
    const standalone=await Promise.all(messages.map(m=>Promise.all(m.args().map(arg=>arg.jsonValue()))))
    checkLog(standalone)
    await blank.close()
    console.log('Chrome demo('+at+')',JSON.stringify({widget:log,standalone}))
  }
  await summary.click()
  await through.click()
  assert.equal(await listing.innerText(),printed)
  await through.click()
  assert.equal(await listing.innerText(),alternate)
  await summary.click()
  for(const [mode,run] of Object.entries(races)){
    await choose('compare',mode)
    const result=await answer('compare')
    const [,attempt,start,age,end]=result.match(/Attempt (\d) starts at (\d+) ms\. Its result is ready (\d+) ms later(?:, at (\d+) ms)?\./)
    assert.equal(Number(attempt),run.attempt)
    assert.equal(Number(age),run.age)
    assert.ok(run.trace.includes('start'+attempt+'@'+start))
    assert.ok(run.trace.includes('reply'+attempt+'@'+(Number(start)+Number(age))))
    if(run.attempt===2) assert.equal(Number(end),Number(start)+run.age)
    assert.equal(result.includes('cancels the timer'),run.attempt===1)
  }
  await choose('guess','R')
  assert.match(await answer('guess'),/^Yes/)
  await choose('guess','W')
  assert.match(await answer('guess'),/cache/)
  for(const mask of ['00','10','01','11']){
    await choose('sweep',mask)
    const text=await answer('sweep')
    for(const key of ['split','cached']){
      const actual=data[key][mask].replaceAll('-','·').replace('/',' / ')
      assert.ok(text.includes(actual),text+' '+actual)
    }
  }
  for (const s of ['W/-','WR/-','RW/-']){
    await choose('move',s)
    assert.equal((await answer('move')).startsWith('Yes.'),s===data.cachedEarly['11'])
    assert.match(await answer('move'),/WR \/ · fails/)
  }
  for(const pair of Object.keys(data.send)){
    await pick('decision',0,pair)
    for(const [mask,send] of Object.entries(data.send[pair])){
      await pick('decision',1,mask)
      assert.equal((await answer('decision')).startsWith('Send.'),send)
      assert.equal((await answer('decision')).includes('R ran.'),mask!=='00')
    }
  }
  for (const info of ['none','0','1']){
    await pick('commit',0,info)
    for(const n of ['0','1','2']){
      await pick('commit',1,n)
      const result=await answer('commit')
      const original=info==='none'?n==='0':info==='1'
      assert.equal(result.includes('takes its second chance'),original)
      assert.equal(result.includes('replay runs neither callback'),n==='0')
      assert.equal(result.includes('Both runs retry.'),original&&n!=='0')
      assert.equal(result.includes('Neither run retries.'),!original&&n==='0')
    }
  }
  for (const b of ['a','b','wait']){
    await choose('save',b)
    assert.equal((await answer('save')).startsWith('Yes.'),b==='wait')
  }
  for(const b of ['yes','no']){
    await choose('last',b)
    assert.equal((await answer('last')).startsWith('Yes.'),b==='yes')
  }
  // Every possible play against the adaptive opponent, then repair with one preview.
  const letter=bits=>{
    const [a,b,c,d,e]=Array.from(bits,Number)
    const cell=(a?'XXYZ':'XYXZ')[2*b+c]
    return {X:['AB','AC'],Y:['AB','BC'],Z:['AC','BC']}[cell][d][e]
  }
  for(let i=0;i<16;i++){
    const bits=i.toString(2).padStart(4,'0')
    for(const bit of bits) await choose('picker',bit)
    const miss=await answer('picker')
    const [,real,l,own,y]=miss.match(/Miss\. They played (\d+) and got (.)\. You played (\d+) and got (.)\./)
    assert.equal(own,'0'+bits)
    assert.notEqual(l,y)
    assert.equal(letter(real),l)
    assert.equal(letter(own),y)
    await choose('picker','0')
    const [,a,b,c]=(await answer('picker')).match(/(\d{5}) and (\d{5}) both select .+, then (.)\./)
    assert.equal(a,real)
    assert.equal(b,'0'+real[2]+real[1]+real.slice(3))
    assert.equal(letter(b),l)
    assert.equal(c,l)
    if (i<15) await choose('picker','0')
  }
  assert.equal(await page.locator('.solution:visible').count(),8)
  for(const w of [320,390,1280]){
    await page.setViewportSize({width:w,height:900})
    for (const id of ['race','compare','decision','picker']) {
      const el=page.locator('#'+id)
      await el.scrollIntoViewIfNeeded()
      await el.screenshot({path:path.join(out,id+w+'.png')})
    }
    assert.ok(await page.evaluate(()=>document.body.scrollWidth<=innerWidth))
  }
  console.log('All controls, 10 answer links, 16 send choices and 16 plays with preview repairs passed.')
  await plain.emulateMedia({media:'print'})
  await page.emulateMedia({media:'print'})
  for(const p of [page,plain]) assert.equal(await p.locator('.widget:visible').count(),0)
  for(const format of ['Letter','A4']){
    await plain.pdf({path:path.join(out,format+'-nojs.pdf'),format,printBackground:true,tagged:true})
    await page.pdf({path:path.join(out,format+'-answered.pdf'),format,printBackground:true,tagged:true})
  }
  console.log('Printed both paper sizes without JavaScript and again after the interactions.')
}
