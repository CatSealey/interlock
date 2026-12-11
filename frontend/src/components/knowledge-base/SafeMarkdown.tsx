import { Fragment, ReactNode } from 'react'

/**
 * Minimal markdown renderer that builds React elements directly. Nothing is
 * ever passed to dangerouslySetInnerHTML, so raw HTML embedded in a document
 * is displayed as inert text and cannot execute. Only http(s)/mailto links are
 * rendered as anchors.
 *
 * Supports: headings, paragraphs, bullet/numbered lists, fenced code,
 * blockquotes, horizontal rules, pipe tables, **bold**, *italic*, `code`,
 * [links](url).
 */

const SAFE_URL = /^(https?:\/\/|mailto:)/i

function renderInline(text: string, keyPrefix: string): ReactNode[] {
  const out: ReactNode[] = []
  const re = /(`[^`]+`)|(\*\*[^*]+\*\*)|(\*[^*\s][^*]*\*)|(\[[^\]]+\]\([^)\s]+\))/g
  let last = 0
  let i = 0
  let m: RegExpExecArray | null
  while ((m = re.exec(text)) !== null) {
    if (m.index > last) out.push(text.slice(last, m.index))
    const tok = m[0]
    const key = `${keyPrefix}-${i++}`
    if (m[1]) {
      out.push(<code key={key} className="px-1 rounded bg-slate-100 dark:bg-slate-800 text-[0.9em]">{tok.slice(1, -1)}</code>)
    } else if (m[2]) {
      out.push(<strong key={key}>{renderInline(tok.slice(2, -2), key)}</strong>)
    } else if (m[3]) {
      out.push(<em key={key}>{renderInline(tok.slice(1, -1), key)}</em>)
    } else {
      const lm = /^\[([^\]]+)\]\(([^)\s]+)\)$/.exec(tok)
      if (lm && SAFE_URL.test(lm[2])) {
        out.push(
          <a key={key} href={lm[2]} target="_blank" rel="noopener noreferrer" className="text-primary-600 underline">
            {lm[1]}
          </a>,
        )
      } else {
        out.push(lm ? lm[1] : tok)
      }
    }
    last = m.index + tok.length
  }
  if (last < text.length) out.push(text.slice(last))
  return out
}

const splitRow = (line: string) =>
  line.trim().replace(/^\|/, '').replace(/\|$/, '').split('|').map((c) => c.trim())
const isTableSep = (line: string) => /^\s*\|?\s*:?-{2,}:?\s*(\|\s*:?-{2,}:?\s*)*\|?\s*$/.test(line)

export function SafeMarkdown({ content }: { content: string }) {
  const lines = content.replace(/\r\n/g, '\n').split('\n')
  const blocks: ReactNode[] = []
  let i = 0
  let k = 0

  while (i < lines.length) {
    const line = lines[i]
    const key = `b${k++}`

    if (line.trim() === '') { i++; continue }

    if (/^```/.test(line)) {
      const code: string[] = []
      i++
      while (i < lines.length && !/^```/.test(lines[i])) code.push(lines[i++])
      i++
      blocks.push(
        <pre key={key} className="p-3 rounded-lg bg-slate-100 dark:bg-slate-800 overflow-x-auto text-sm">
          <code>{code.join('\n')}</code>
        </pre>,
      )
      continue
    }

    const h = /^(#{1,6})\s+(.*)$/.exec(line)
    if (h) {
      const level = h[1].length
      const cls = ['text-2xl', 'text-xl', 'text-lg', 'text-base', 'text-sm', 'text-sm'][level - 1]
      const Tag = `h${level}` as 'h1'
      blocks.push(<Tag key={key} className={`${cls} font-bold mt-5 mb-2 text-slate-900 dark:text-white`}>{renderInline(h[2], key)}</Tag>)
      i++
      continue
    }

    if (/^\s*([-*_])\s*(\1\s*){2,}$/.test(line)) {
      blocks.push(<hr key={key} className="my-4 border-slate-200 dark:border-slate-700" />)
      i++
      continue
    }

    if (line.includes('|') && i + 1 < lines.length && isTableSep(lines[i + 1])) {
      const head = splitRow(line)
      i += 2
      const rows: string[][] = []
      while (i < lines.length && lines[i].includes('|') && lines[i].trim() !== '') rows.push(splitRow(lines[i++]))
      blocks.push(
        <div key={key} className="overflow-x-auto my-3">
          <table className="min-w-full text-sm border border-slate-200 dark:border-slate-700">
            <thead className="bg-slate-50 dark:bg-slate-800">
              <tr>{head.map((c, ci) => <th key={ci} className="px-3 py-2 text-left font-semibold border-b border-slate-200 dark:border-slate-700">{renderInline(c, `${key}h${ci}`)}</th>)}</tr>
            </thead>
            <tbody>
              {rows.map((r, ri) => (
                <tr key={ri}>{r.map((c, ci) => <td key={ci} className="px-3 py-2 border-b border-slate-100 dark:border-slate-800 align-top">{renderInline(c, `${key}r${ri}c${ci}`)}</td>)}</tr>
              ))}
            </tbody>
          </table>
        </div>,
      )
      continue
    }

    if (/^>\s?/.test(line)) {
      const q: string[] = []
      while (i < lines.length && /^>\s?/.test(lines[i])) q.push(lines[i++].replace(/^>\s?/, ''))
      blocks.push(<blockquote key={key} className="my-3 pl-4 border-l-4 border-primary-500 text-slate-600 dark:text-slate-400">{renderInline(q.join(' '), key)}</blockquote>)
      continue
    }

    const ul = /^\s*[-*+]\s+/
    const ol = /^\s*\d+[.)]\s+/
    if (ul.test(line) || ol.test(line)) {
      const ordered = ol.test(line)
      const re = ordered ? ol : ul
      const items: string[] = []
      while (i < lines.length && re.test(lines[i])) items.push(lines[i++].replace(re, ''))
      const Tag = ordered ? 'ol' : 'ul'
      blocks.push(
        <Tag key={key} className={`my-2 pl-6 space-y-1 ${ordered ? 'list-decimal' : 'list-disc'}`}>
          {items.map((it, ii) => <li key={ii}>{renderInline(it, `${key}i${ii}`)}</li>)}
        </Tag>,
      )
      continue
    }

    const para: string[] = []
    while (
      i < lines.length && lines[i].trim() !== '' &&
      !/^(#{1,6}\s|```|>\s?)/.test(lines[i]) && !ul.test(lines[i]) && !ol.test(lines[i])
    ) para.push(lines[i++])
    blocks.push(<p key={key} className="my-2 leading-relaxed">{renderInline(para.join(' '), key)}</p>)
  }

  return <Fragment>{blocks}</Fragment>
}
