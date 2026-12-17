// node --test autosave.mjs
// You send revision A, then B. A's success arrives while B is in flight.
// What should the badge say then? Which bug could a final check miss?
// These tests cover the editor badge. Server write order is outside their scope.
import assert from 'node:assert/strict'
import test from 'node:test'

function makeEditor() {
  let current, badge
  return {
    edit(revision) { // Each edit has a unique ID, even if the text repeats.
      current = revision
      badge = `Unsaved ${revision}`
    },
    async onDebounce(reply) {
      const sent = current
      badge = `Saving ${sent}`
      await reply
      if (sent === current) badge = `Saved ${sent}`
    },
    badge: () => badge
  }
}

// Fire the debounce callback by hand. Awaiting replyA() or replyB() also
// waits for the editor to handle that reply.
function startSave(editor) {
  const { promise, resolve } = Promise.withResolvers()
  const handled = editor.onDebounce(promise)
  return () => {
    resolve()
    return handled
  }
}

test('B replies first. A cannot roll the badge back.', async () => {
  const editor = makeEditor()
  editor.edit('A')
  const replyA = startSave(editor)
  editor.edit('B')
  const replyB = startSave(editor)

  await replyB()
  assert.equal(editor.badge(), 'Saved B')
  await replyA()
  assert.equal(editor.badge(), 'Saved B')
})

test('A replies first. B is still saving.', async () => {
  const editor = makeEditor()
  editor.edit('A')
  const replyA = startSave(editor)
  editor.edit('B')
  const replyB = startSave(editor)

  await replyA()
  assert.equal(editor.badge(), 'Saving B')
  await replyB()
  assert.equal(editor.badge(), 'Saved B')
})

test('A replies while B is still waiting for the debounce delay.', async () => {
  const editor = makeEditor()
  editor.edit('A')
  const replyA = startSave(editor)
  editor.edit('B')

  await replyA()
  assert.equal(editor.badge(), 'Unsaved B')
})
