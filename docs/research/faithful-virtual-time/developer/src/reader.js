// Changing any selection updates an optional worked example. All answers are in the essay.
'use strict'
const observations = /*OBSERVATIONS*/
const races = /*TIMEOUTS*/
const $ = q => document.querySelector(q)
const make = (kind,text) => {
  const node = document.createElement(kind)
  if (text !== undefined) node.textContent = text
  return node
}
const sections = [...document.querySelectorAll('main section')]
const toc = $('.nav details')
const desktop = matchMedia('(min-width:1241px)')
function adapt() { toc.open = desktop.matches }
adapt()
desktop.addEventListener?.('change',adapt)
function locate(){
  let active = sections[0]
  for (const s of sections) if(s.getBoundingClientRect().top < innerHeight * .3) active = s
  for (const link of toc.querySelectorAll('a')) {
    if (link.hash === '#' + active.id) link.setAttribute('aria-current','location')
    else link.removeAttribute('aria-current')
  }
}
addEventListener('scroll',locate,{passive:true})
locate()

// Grouped native buttons are also reachable using Tab and Enter or Space.
function play(id,title,groups,answer) {
  const root = $('#'+id), status = make('div')
  const state = {}
  status.setAttribute('role','status')
  status.setAttribute('aria-atomic','true')
  root.append(make('h3',title))
  async function update() {
    if (Object.values(state).some(v => v === null)) return
    const response = await answer(state)
    status.replaceChildren(response)
  }
  for (const [key,label,options,initial=null] of groups) {
    state[key] = initial
    const row = make('div'), buttons = make('div')
    row.className = 'row'
    if (label) {
      const heading = make('div',label)
      heading.className='label'
      row.append(heading)
    }
    buttons.className = 'buttons'
    buttons.setAttribute('role','group')
    buttons.setAttribute('aria-label',label||title)
    for (const [value,caption] of options) {
      const button = make('button',caption)
      button.type='button'
      button.dataset.value=value
      button.setAttribute('aria-pressed',String(value===initial))
      button.onclick = () => {
        state[key]=value
        for(const b of buttons.children) b.setAttribute('aria-pressed',String(b===button))
        update()
      }
      buttons.append(button)
    }
    row.append(buttons)
    root.append(row)
  }
  finish(root,status)
}

function finish(root,status) {
  const next = root.nextElementSibling || root.parentElement.nextElementSibling
  if (!next.id) next.id = root.id+'-answer'
  const jump = make('a',root.id==='compare'?'See the timeline ↓':'Read the explanation ↓')
  jump.href = '#'+next.id
  root.append(status,jump)
}

// Inline the same function as the listing. Nothing starts until the reader clicks.
/*DEMO*/
const alternate = make('span','110')
alternate.className = 'ms alt'
$('#start .at').after(alternate)
play('race','Run the example here',[
  ['at','Start the work at', [['90','90 ms'],['110','110 ms']]]
],async ({at}) => {
  const status=$('#race [role=status]')
  const buttons=$('#race').querySelectorAll('button')
  $('#start').classList.toggle('free',at==='110')
  status.textContent='Measuring…'
  status.removeAttribute('data-outcome')
  buttons.forEach(b=>b.disabled=true)
  try {
    const events=await new Promise(complete=>{
      const log=[]
      demo(Number(at),(event,ms)=>{
        log.push({event,ms})
        if(log.length===3) complete(log)
      })
    })
    const time=name=>events.find(e=>e.event===name).ms
    const first=events.find(e=>e.event!=='work').event
    const lines=events.map(e=>e.event.padEnd(8)+e.ms+' ms').join('\n')
    status.dataset.outcome=first
    let message=first==='result'?'The result handler ran first.':'The timer ran first.'
    if(time('result')<110) message+=' The loop hit its safety limit before 110 ms.'
    else if(at==='90' && time('work')>=100) message+=' Work started late. Try again in a foreground tab.'
    else if(at==='90' && first==='result') message+=' The timer came due while JavaScript was busy.'
    else if(at==='110' && first==='timer') message+=' The work hadn’t started yet.'
    const readout=document.createDocumentFragment()
    readout.append(make('code',lines),message)
    return readout
  } finally {
    buttons.forEach(b=>b.disabled=false)
  }
})

play('compare','Try the three timings',[
  ['mode','',[['punctual','Timer at 100 ms'],['wake-first','Timer first at 110 ms'],['reply-first','Result first at 110 ms']]]
],({mode})=>{
  const {attempt,age,trace}=races[mode]
  const start=trace.split(' ').find(event=>event.startsWith('start'+attempt+'@')).split('@')[1]
  const timing='Attempt '+attempt+' starts at '+start+' ms. Its result is ready '+age+' ms later'
  if(attempt===1) return timing+'. The result handler cancels the timer.'
  return timing+', at '+(Number(start)+age)+' ms.'
})

play('guess','Which job runs first with the extra call?',[
  ['pick','',[['W','Expiry (W)'],['R','Retry (R)']]]
],({pick}) => (pick==='R'?'Yes. ':'W would win with the cache. ') +
  'The extra wall check moves W into a tie with R at 1. R was already there, so it goes first.')

function logFor(k,mask) {
  return observations[k][mask].replaceAll('-','·').replace('/',' / ')
}
const turns=[['00','Neither'],['10','First only'],['01','Second only'],['11','Both']]
play('sweep','Compare the two clocks',[
  ['mask','Which chances do you take?',turns]
],({mask}) => {
  const row = turns.findIndex(pair=>pair[0]===mask)
  document.querySelectorAll('#schedules tbody tr').forEach((tr,i)=>tr.classList.toggle('emph',i===row))
  const real=logFor('split',mask)
  return 'Real read gives '+real+(real.includes('R')?' and fails. ':' and passes. ')+
    'Cached zero gives '+logFor('cached',mask)+' and passes. The slash marks the check.'
})

play('move','Predict the cached log with both chances up front',[
  ['answer','',[['W/-','W / ·  passes'],['WR/-','WR / ·  fails'],['RW/-','RW / ·  fails']]]
],({answer})=>{
  const result=observations.cachedEarly['11']
  return (answer===result?'Yes. ':answer==='W/-'?'That would require a check after W. ':'W still goes first. ')+
    logFor('cachedEarly','11')+' fails because R gets a turn before the check.'
})

play('decision','Test the send rule',[
  ['pair','Raw wall samples in milliseconds',[['00','0, 0'],['03','0, 3'],['30','3, 0'],['33','3, 3']]],
  ['mask','Chances used',turns,'11']
],({pair,mask})=>{
  const peak=Math.max(...pair)
  return (observations.send[pair][mask]?'Send. ':'Hold. ')+(mask!=='00'?'R ran. ':'R never ran. ')+
    'The highest observed wall time is '+peak+' ms. '+(peak?'The window expired.':'The window is open.')+
    ' The cache makes the same send decision.'
})

play('commit','The original run skipped its first chance',[
  ['preview','What can you see?',[['none','Just this round'],['0','Another skip next'],['1','A callback next']],'none'],
  ['count','How many callbacks will you run now?',[['0','None'],['1','One'],['2','Both']]]
],({count,preview}) => {
  const retry=count!=='0'
  const second=preview==='none'?!retry:preview==='1'
  const result=retry?'Your replay logs '+(count==='1'?'R':'RW')+'. ':'Your replay runs neither callback. '
  const original=second?'The original run takes its second chance and logs R. ':'The original run skips again. '
  if(preview==='none') return result+(second?'If the original run takes its second chance, it retries and you don’t.':'If the original run skips again, only you retry.')
  if(second!==retry) return result+original+'Only one run retries.'
  return result+original+(retry?'Both runs retry.':'Neither run retries.')
})

play('save','The first save (A) finishes while the second (B) is pending',[
  ['badge','Choose a badge',[['a','Saved A'],['b','Saved B'],['wait','Saving B']]]
],({badge}) => ({
  a:'A succeeded, but the badge follows the current edit. B is still saving.',
  b:'B has yet to succeed. You would be telling the user it’s safe to leave.',
  wait:'Yes. A’s reply must leave the badge alone. B’s success changes it to Saved B.'
}[badge]))

play('last','Can the caller use the result?',[
  ['verdict','The Promise resolved at 99 ms. The handler ran at 110 ms.',[['yes','Yes'],['no','No']]]
],({verdict}) => (verdict==='yes'?'Yes. ':'Check when the Promise resolved. ')+
  'The result was ready with a millisecond to spare. The handler ran later.')

// For every choice the live opponent can pick a legal continuation that wins.
// A replay with preview keeps that very input and changes only the helper bits.
function game() {
  const root=$('#picker')
  const choices=make('div'), prompt=make('div'), status=make('div')
  const entries={X:['AB','AC'],Y:['AB','BC'],Z:['AC','BC']}
  const halves=['XY','XZ']
  choices.className='buttons'
  choices.setAttribute('role','group')
  prompt.className='label'
  status.setAttribute('role','status')
  status.setAttribute('aria-atomic','true')
  root.append(make('h3','Try to match the last letter'),prompt,choices)
  finish(root,status)
  function step(question,options,fn,focus=true) {
    prompt.textContent=question
    choices.replaceChildren()
    choices.setAttribute('aria-label',question)
    options.forEach((text,i)=>{
      const button=make('button',text)
      button.type='button'
      button.dataset.value=String(i)
      button.onclick=()=>fn(i)
      choices.append(button)
    })
    if(focus) choices.firstChild.focus({preventScroll:true})
  }
  function start(focus) {
    status.textContent=''
    step('The real run starts 11. You skipped first, so you’re on the bottom row. Pick your half.',
      ['0 · Keep X and Y','1 · Keep X and Z'],half=>{
        const other=half?'Y':'Z'
        let real='11'+(half?'0':'1'), own='0'+half
        status.textContent='The real run reaches '+other+'. You can still choose '+[...halves[half]].join(' or ')+'.'
        step('Round 3. The real run chose '+other+'. Choose your entry.',[...halves[half]],index=>{
          own+=index
          const mine=halves[half][index]
          const pair=entries[other].find(p=>!entries[mine].includes(p))
          real+=entries[other].indexOf(pair)
          status.textContent='You picked '+mine+'. The real run picks '+pair+' from '+other+'.'
          step('Round 4. They have '+pair+'. Which pair do you keep?',entries[mine],which=>{
            own+=which
            const yours=entries[mine][which]
            const letter=[...pair].find(l=>!yours.includes(l))
            real+=pair.indexOf(letter)
            status.textContent='The real run picks '+letter+'. You have '+yours+'.'
            step('Round 5. Match '+letter+' if you can.',[...yours],pos=>{
              own+=pos
              status.textContent='Miss. They played '+real+' and got '+letter+'. You played '+own+' and got '+yours[pos]+'.'
              step('Run that exact input again?', ['Replay with one round of preview','Play again'],again=>{
                if(again) return start(true)
                const repaired='0'+real[2]+real[1]+real.slice(3)
                status.textContent='Match. Seeing bit 3 before choosing bit 2 lets you swap them. '+real+' and '+repaired+' both select '+other+', then '+pair+', then '+letter+'.'
                step('Try the other half.', ['Play again'],()=>start(true))
              })
            })
          })
        })
      },focus)
  }
  start(false)
}
game()

// Keep the plain, uninterrupted article available with a single switch.
const simple=make('button','Read without exercises')
simple.className='plain'
simple.type='button'
simple.onclick=()=>{
  const on=document.body.classList.toggle('plain-reading')
  simple.textContent=on?'Show the exercises':'Read without exercises'
}
toc.append(simple)
