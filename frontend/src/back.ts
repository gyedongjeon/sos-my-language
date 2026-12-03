// What is open on a page and closed by the back button of the phone, in the Android app.
const closers: (() => boolean)[] = []

/** Asks `close` first, before those added earlier, whether it has something to close; it says
 * whether it had. Returns what takes it off again. */
export function onBack(close: () => boolean): () => void {
  closers.unshift(close)
  window.sosBack = () => closers.some((each) => each())
  return () => {
    const at = closers.indexOf(close)
    if (at >= 0) closers.splice(at, 1)
  }
}
