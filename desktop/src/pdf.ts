import { basename, join } from 'node:path'

interface Deps {
  /** Where the file is suggested to be saved. */
  folder: string
  /** Asks where to save; null when the learner cancels. */
  choose(suggested: string): Promise<string | null>
  print(): Promise<Uint8Array>
  write(path: string, data: Uint8Array): Promise<void>
}

/** Saves the page as it is printed; false when the learner cancels. */
export async function savePdf(name: string, { folder, choose, print, write }: Deps): Promise<boolean> {
  // Printed before asking, so the page cannot change while the dialog is open.
  const pdf = await print()
  const path = await choose(join(folder, basename(name)))
  if (!path) return false
  await write(path, pdf)
  return true
}
