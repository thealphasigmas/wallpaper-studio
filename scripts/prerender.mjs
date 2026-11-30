import { mkdir, readFile, writeFile } from 'node:fs/promises'
import { dirname, join } from 'node:path'
import { origin, pages, render, sitePath } from '../.prerender/render.js'

const template = await readFile('dist/index.html', 'utf8')
const entities = { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }
const escape = value => value.replace(/[&<>"']/g, character => entities[character])

for (const [path, page] of Object.entries(pages)) {
  const image = page.image ?? '/media/jupiter/share.webp'
  const metadata = [
    `<title>${escape(page.title)}</title>`,
    `<meta name="description" content="${escape(page.description)}" />`,
    `<link rel="canonical" href="${escape(origin + sitePath(path))}" />`,
    '<meta property="og:type" content="website" />',
    `<meta property="og:title" content="${escape(page.title)}" />`,
    `<meta property="og:description" content="${escape(page.description)}" />`,
    `<meta property="og:image" content="${escape(origin + sitePath(image))}" />`,
  ].join('\n    ')
  const document = template.replace('<!--page-head-->', () => metadata).replace('<!--page-body-->', () => render(path))
  const destination = join('dist', path, 'index.html')
  await mkdir(dirname(destination), { recursive: true })
  await writeFile(destination, document)
}

const notFound = template
  .replace('<!--page-head-->', '<title>Page Not Found — THE SIGMAS</title><meta name="robots" content="noindex" />')
  .replace('<!--page-body-->', () => render('/404/'))
await writeFile('dist/404.html', notFound)
const urls = Object.keys(pages).map(path => `<url><loc>${escape(origin + sitePath(path))}</loc></url>`)
await writeFile('dist/sitemap.xml', `<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n${urls.join('\n')}\n</urlset>\n`)
await writeFile('dist/robots.txt', `User-agent: *\nAllow: /\nSitemap: ${origin + sitePath('/sitemap.xml')}\n`)
