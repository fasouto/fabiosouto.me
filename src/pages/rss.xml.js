import rss from '@astrojs/rss';
import { getCollection } from 'astro:content';

export async function GET(context) {
  const articles = await getCollection('articles', ({ data }) => !data.draft);
  const sortedArticles = articles.sort((a, b) => b.data.date.getTime() - a.data.date.getTime());

  return rss({
    title: 'Fabio Souto',
    description: "I'm Fabio Souto, a product manager with a technical background and 15+ years building for the web. I write about AI, data and code, and build small tools.",
    site: context.site,
    items: sortedArticles.map((article) => ({
      title: article.data.title,
      pubDate: article.data.date,
      description: article.data.subtitle || '',
      link: `/articles/${article.id}/`,
    })),
  });
}
