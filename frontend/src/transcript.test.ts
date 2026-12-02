import { describe, expect, it } from 'vitest'
import { fileName, toMarkdown, transcript } from './transcript'

const VIDEO = {
  video_id: 'abc123',
  title: 'How to learn',
  channel: 'Talks',
  level: 'B1',
  lines: [
    { id: 11, start: 5, end: 8, text: 'You need time.' },
    { id: 12, start: 65, end: 70, text: 'And patience.' },
  ],
}

describe('transcript', () => {
  it('names the video, its source, and its level', () => {
    expect(transcript(VIDEO, { times: true, translations: null })).toMatchObject({
      title: 'How to learn',
      url: 'https://youtu.be/abc123',
      about: 'Talks · B1',
    })
  })

  it('leaves out a channel and a level the video does not have', () => {
    expect(transcript({ ...VIDEO, channel: '', level: null }, { times: true, translations: null }).about).toBe('')
  })

  it('has the times and translations only when they are wanted', () => {
    expect(transcript(VIDEO, { times: true, translations: { 11: '시간이 필요해요.' } }).rows).toEqual([
      { id: 11, time: '0:05', text: 'You need time.', translation: '시간이 필요해요.' },
      { id: 12, time: '1:05', text: 'And patience.', translation: '' },
    ])
    expect(transcript(VIDEO, { times: false, translations: null }).rows[0]).toEqual({
      id: 11,
      time: '',
      text: 'You need time.',
      translation: '',
    })
  })
})

describe('toMarkdown', () => {
  const markdown = (video: typeof VIDEO, times = true, translations: Record<number, string> | null = null) =>
    toMarkdown(transcript(video, { times, translations }))

  it('writes each sentence with its time and its translation on the next line', () => {
    expect(markdown(VIDEO, true, { 11: '시간이 필요해요.' })).toBe(
      '# How to learn\n\n<https://youtu.be/abc123>  \nTalks · B1\n\n' +
        '**0:05** You need time.  \n시간이 필요해요.\n\n**1:05** And patience.\n',
    )
  })

  it('writes plain sentences without the times', () => {
    expect(markdown(VIDEO, false)).toContain('\n\nYou need time.\n\nAnd patience.\n')
  })

  it('keeps characters of the subtitles from turning into formatting', () => {
    const said = (text: string) => markdown({ ...VIDEO, lines: [{ id: 1, start: 0, end: 1, text }] }, false)
    expect(said('a *b* [c] <d>')).toContain('a \\*b\\* \\[c\\] \\<d\\>')
    expect(said('- No.')).toContain('\n\\- No.')
    expect(said('# 1')).toContain('\n\\# 1')
    expect(said('1945. It ended.')).toContain('\n1945\\. It ended.')
  })
})

describe('fileName', () => {
  it('keeps the title readable, in any script', () => {
    expect(fileName('한국어 배우기', 'md')).toBe('한국어 배우기.md')
  })

  it('leaves out what a file name may not hold', () => {
    expect(fileName('What? A/B: "test"\n', 'pdf')).toBe('What A B test.pdf')
    expect(fileName('..hidden.', 'md')).toBe('hidden.md')
  })

  it('is cut short and never empty', () => {
    expect([...fileName('가'.repeat(300), 'md')].length).toBe(83)
    expect(fileName('???', 'md')).toBe('transcript.md')
  })
})
