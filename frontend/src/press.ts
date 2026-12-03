/** Whether a `contextmenu` event comes from holding a finger or a pen on something, not from a
 * mouse or the keyboard. Such a press is not followed by a click. */
export function isLongPress(event: object): boolean {
  const { pointerType } = event as { pointerType?: string }
  return pointerType === 'touch' || pointerType === 'pen'
}
