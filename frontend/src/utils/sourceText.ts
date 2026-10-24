export function sourceContent(text: string): string {
  const lines = text.split(/\r?\n/)
  if (lines[0]?.startsWith('Document: ') && lines[1]?.startsWith('Section: ')) {
    return lines.slice(2).join('\n').trimStart()
  }
  return text
}
