import { marked } from 'marked'

/**
 * Format markdown text to HTML
 */
export function formatMarkdown(text) {
  if (!text) return ''
  return marked(text)
}

/**
 * Strip markdown and return plain text
 */
export function stripMarkdown(text) {
  if (!text) return ''
  return text
    .replace(/#{1,6}\s?/g, '')
    .replace(/\*\*([^*]+)\*\*/g, '$1')
    .replace(/\*([^*]+)\*/g, '$1')
    .replace(/\[([^\]]+)\]\([^)]+\)/g, '$1')
    .replace(/`([^`]+)`/g, '$1')
}

/**
 * Truncate text to specified length
 */
export function truncateText(text, maxLength = 200) {
  if (!text || text.length <= maxLength) return text
  return text.substring(0, maxLength) + '...'
}

export default {
  formatMarkdown,
  stripMarkdown,
  truncateText
}

