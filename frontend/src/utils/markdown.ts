import DOMPurify from 'dompurify'
import hljs from 'highlight.js'
import { marked, Renderer } from 'marked'

marked.setOptions({
  gfm: true,
  breaks: true,
})

const renderer = new Renderer()
renderer.code = ({ text, lang }: { text: string; lang?: string }) => {
  const language = lang && hljs.getLanguage(lang) ? lang : 'plaintext'
  const highlighted = hljs.highlight(text, { language, ignoreIllegals: true }).value
  return `<pre><code class="hljs language-${language}">${highlighted}</code></pre>\n`
}
marked.use({ renderer })

/** 将 Markdown 文本渲染为安全的 HTML。 */
export function renderMarkdown(text: string): string {
  const raw = marked.parse(text || '') as string
  return DOMPurify.sanitize(raw, { ADD_ATTR: ['target', 'rel'] })
}
