// The microphone, a video in full screen, and copying the link to share the app.
const ALLOWED = ['media', 'fullscreen', 'clipboard-sanitized-write']

export function isAllowed(permission: string): boolean {
  return ALLOWED.includes(permission)
}
