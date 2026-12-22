// schema.org nodes for the JSON-LD block DefaultLayout writes into <head>.

const SITE = 'https://fabiosouto.me/'
const PERSON_ID = `${SITE}#person`
const WEBSITE_ID = `${SITE}#website`

export type SchemaNode = Record<string, unknown>

const author = { '@type': 'Person', '@id': PERSON_ID, name: 'Fabio Souto', url: SITE }

export const person = (): SchemaNode => ({
  ...author,
  image: `${SITE}avatar.png`,
  sameAs: ['https://github.com/fasouto', 'https://linkedin.com/in/fabiosouto'],
})

export const website = (): SchemaNode => ({
  '@type': 'WebSite',
  '@id': WEBSITE_ID,
  url: SITE,
  name: 'Fabio Souto',
  inLanguage: 'en',
  publisher: { '@id': PERSON_ID },
})

export const blogPosting = (post: {
  url: string
  title: string
  description?: string
  image: string
  published: Date
  modified?: Date
}): SchemaNode => ({
  '@type': 'BlogPosting',
  '@id': `${post.url}#article`,
  mainEntityOfPage: post.url,
  url: post.url,
  headline: post.title,
  description: post.description,
  image: post.image,
  datePublished: post.published.toISOString(),
  dateModified: (post.modified ?? post.published).toISOString(),
  inLanguage: 'en',
  author,
  publisher: author,
  isPartOf: { '@id': WEBSITE_ID },
})

/** Home › section › page; the last crumb is the page itself and carries no link. */
export const breadcrumbs = (section: { name: string; path: string }, page: string): SchemaNode => ({
  '@type': 'BreadcrumbList',
  itemListElement: [
    { '@type': 'ListItem', position: 1, name: 'Home', item: SITE },
    { '@type': 'ListItem', position: 2, name: section.name, item: new URL(section.path, SITE).href },
    { '@type': 'ListItem', position: 3, name: page },
  ],
})
