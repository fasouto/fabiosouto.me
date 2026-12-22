import type { APIRoute, GetStaticPaths } from 'astro'
import { getCollection } from 'astro:content'
import { readFile } from 'node:fs/promises'
import { join } from 'node:path'
import satori from 'satori'
import sharp from 'sharp'

// One 1200x630 social card per page, served at /og/<page path>.png.
// DefaultLayout points og:image here, so every page added below gets its card.

interface Card {
  title: string
  subtitle?: string
  meta?: string
  /** Screenshot under src/assets/ shown on the right; the avatar when absent. */
  picture?: string
}

export const getStaticPaths = (async () => {
  const articles = await getCollection('articles', ({ data }) => !data.draft)
  const projects = await getCollection('projects')
  const cards: Record<string, Card> = {
    index: { title: "Hey, I'm Fabio", subtitle: 'I build things for the web' },
    about: { title: 'About', subtitle: '15 years of this, still learning' },
    articles: { title: 'Articles' },
    projects: { title: 'Projects' },
    '404': { title: 'Page not found' },
  }
  for (const { id, data } of articles) {
    const date = data.date.toLocaleDateString('en-GB', { year: 'numeric', month: 'short' })
    cards[`articles/${id}`] = { title: data.title, subtitle: data.subtitle, meta: date }
  }
  for (const { id, data } of projects) {
    cards[`projects/${id}`] = { title: data.title, subtitle: data.subtitle, picture: `src/assets/projects/${id}.png` }
  }
  return Object.entries(cards).map(([route, card]) => ({ params: { route }, props: card }))
}) satisfies GetStaticPaths

const PAPER = '#fdfbf7'
const INK = '#1a1a1a'
const ACCENT = '#b85c38'
const FAINT = '#888888'
const BORDER = '#e0dcd4'

const font = (path: string) => readFile(join(process.cwd(), 'node_modules/@fontsource', path))
const fonts = Promise.all([
  font('inter/files/inter-latin-400-normal.woff'),
  font('inter/files/inter-latin-700-normal.woff'),
  font('caveat/files/caveat-latin-600-normal.woff'),
]).then(([inter400, inter700, caveat]) => [
  { name: 'Inter', data: inter400, weight: 400 as const },
  { name: 'Inter', data: inter700, weight: 700 as const },
  { name: 'Caveat', data: caveat, weight: 600 as const },
])

async function dataUri(path: string, width: number) {
  const png = await sharp(join(process.cwd(), path))
    .resize({ width })
    .png()
    .toBuffer()
  return { src: `data:image/png;base64,${png.toString('base64')}`, ...(await sharp(png).metadata()) }
}

type Node = { type: string; props: Record<string, unknown> }
const el = (type: string, style: Record<string, unknown>, children?: unknown, extra = {}): Node => ({
  type,
  props: { style, children, ...extra },
})

export const GET: APIRoute = async ({ props }) => {
  const { title, subtitle, meta, picture } = props as Card
  const textWidth = picture ? 560 : 800
  const titleSize = title.length > 24 ? 64 : 80

  const side = picture
    ? await dataUri(picture, 1000).then(({ src, width = 1000, height = 750 }) =>
        el('img', {
          position: 'absolute',
          left: 700,
          top: 110,
          width: 620,
          height: Math.round((620 * height) / width),
          borderRadius: 10,
          border: `1px solid ${BORDER}`,
          boxShadow: '0 20px 50px rgba(26, 26, 26, 0.12)',
        }, undefined, { src }),
      )
    : await dataUri('src/assets/avatar.png', 220).then(({ src, width = 220, height = 580 }) =>
        el('img', { position: 'absolute', right: 110, bottom: 0, width: 200, height: Math.round((200 * height) / width) }, undefined, { src }),
      )

  const text = el('div', { display: 'flex', flexDirection: 'column', width: textWidth }, [
    el('div', { fontFamily: 'Inter', fontWeight: 700, fontSize: titleSize, lineHeight: 1.08, letterSpacing: '-0.02em', color: INK }, title),
    subtitle &&
      el('div', { fontFamily: 'Caveat', fontWeight: 600, fontSize: 46, lineHeight: 1.15, color: ACCENT, marginTop: 22, transform: 'rotate(-1deg)' }, subtitle),
  ].filter(Boolean))

  const footer = el('div', { display: 'flex', fontFamily: 'Inter', fontSize: 26, color: FAINT }, meta ? `fabiosouto.me · ${meta}` : 'fabiosouto.me')

  const card = el('div', {
    boxSizing: 'border-box',
    width: 1200,
    height: 630,
    display: 'flex',
    flexDirection: 'column',
    justifyContent: 'space-between',
    padding: '56px 72px',
    background: PAPER,
    position: 'relative',
    overflow: 'hidden',
  }, [
    el('div', { fontFamily: 'Caveat', fontWeight: 600, fontSize: 44, color: INK }, 'Fabio Souto'),
    text,
    footer,
    side,
  ])

  const svg = await satori(card as never, { width: 1200, height: 630, fonts: await fonts })
  const png = await sharp(Buffer.from(svg)).png().toBuffer()
  return new Response(new Uint8Array(png), { headers: { 'Content-Type': 'image/png' } })
}
