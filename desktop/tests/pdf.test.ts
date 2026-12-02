import { join } from 'node:path'
import { expect, test, vi } from 'vitest'
import { savePdf } from '../src/pdf'

const deps = (path: string | null) => ({
  folder: 'downloads',
  choose: vi.fn(async (_suggested: string) => path),
  print: vi.fn(async () => Buffer.from('%PDF')),
  write: vi.fn(async (_path: string, _data: Uint8Array) => {}),
})

test('the page is saved as a PDF where the learner chooses', async () => {
  const d = deps('/chosen/talk.pdf')
  expect(await savePdf('talk.pdf', d)).toBe(true)
  expect(d.choose).toHaveBeenCalledWith(join('downloads', 'talk.pdf'))
  expect(d.write).toHaveBeenCalledWith('/chosen/talk.pdf', Buffer.from('%PDF'))
})

test('nothing is written when the learner cancels', async () => {
  const d = deps(null)
  expect(await savePdf('talk.pdf', d)).toBe(false)
  expect(d.write).not.toHaveBeenCalled()
})

test('the suggested name cannot lead out of the folder', async () => {
  const d = deps(null)
  await savePdf('../../etc/talk.pdf', d)
  expect(d.choose).toHaveBeenCalledWith(join('downloads', 'talk.pdf'))
})
