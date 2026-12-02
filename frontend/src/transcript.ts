import type { SavedVideoLine, Video } from './types'
import { clock } from './video'

/** A video's sentences as they are written to a file or on paper. */
export interface Transcript {
  title: string
  url: string
  /** The channel and the level, as far as the video has them. */
  about: string
  /** An empty time or translation is not written. */
  rows: { id: number; time: string; text: string; translation: string }[]
}

type Source = Pick<Video, 'video_id' | 'title' | 'channel' | 'level'> & {
  lines: Pick<SavedVideoLine, 'id' | 'start' | 'text'>[]
}

export function transcript(
  video: Source,
  options: { times: boolean; translations: Record<number, string> | null },
): Transcript {
  return {
    title: video.title,
    url: `https://youtu.be/${video.video_id}`,
    about: [video.channel, video.level].filter(Boolean).join(' · '),
    rows: video.lines.map((line) => ({
      id: line.id,
      time: options.times ? clock(line.start) : '',
      text: line.text,
      translation: options.translations?.[line.id] ?? '',
    })),
  }
}

/** Text that Markdown shows as it is. */
const escape = (text: string): string =>
  text
    .replace(/[\\`*_[\]<>~|&]/g, '\\$&')
    .replace(/^(\s*)([#+=-])/, '$1\\$2')
    .replace(/^(\s*\d+)([.)])/, '$1\\$2')

// Two spaces at the end of a line keep the next one on a line of its own.
const together = (...lines: string[]): string => lines.filter(Boolean).join('  \n')

export function toMarkdown({ title, url, about, rows }: Transcript): string {
  const sentences = rows.map((row) =>
    together((row.time && `**${row.time}** `) + escape(row.text), escape(row.translation)),
  )
  return [`# ${escape(title)}`, together(`<${url}>`, escape(about)), ...sentences].join('\n\n') + '\n'
}

/** A file name made from a video's title that every system accepts. */
export function fileName(title: string, extension: string): string {
  const name = title
    .replace(/[\\/:*?"<>|\p{Cc}]/gu, ' ')
    .replace(/\s+/g, ' ')
    .replace(/^[. ]+/, '')
  const short = [...name].slice(0, 80).join('').replace(/[. ]+$/, '')
  return `${short || 'transcript'}.${extension}`
}
