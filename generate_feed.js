const https = require('https');
const fs = require('fs');

const config = JSON.parse(fs.readFileSync('config.json', 'utf8'));
const API_KEY = config.api_key;

function fetch(url) {
  return new Promise((resolve, reject) => {
    https.get(url, (res) => {
      let data = '';
      res.on('data', chunk => data += chunk);
      res.on('end', () => resolve(JSON.parse(data)));
      res.on('error', reject);
    }).on('error', reject);
  });
}

async function getPopularVideos() {
  const url = `https://www.googleapis.com/youtube/v3/videos?part=snippet,statistics&chart=mostPopular&regionCode=BR&maxResults=25&key=${API_KEY}`;
  return fetch(url);
}

function formatFeed(data) {
  const feed = {
    version: '1.0.0',
    title: 'YouTube Feed',
    items: []
  };

  for (const item of (data.items || [])) {
    const snippet = item.snippet || {};
    const videoId = (item.id && typeof item.id === 'string') ? item.id : '';

    feed.items.push({
      title: snippet.title || '',
      description: snippet.description || '',
      channel_title: snippet.channelTitle || '',
      published_at: snippet.publishedAt || '',
      thumbnail: (snippet.thumbnails && snippet.thumbnails.high) ? snippet.thumbnails.high.url : '',
      video_id: videoId,
      url: `https://www.youtube.com/watch?v=${videoId}`
    });
  }

  feed.total = feed.items.length;
  return feed;
}

async function main() {
  console.log('=== YouTube Feed Generator ===\n');

  console.log('1. Populares no Brasil...');
  const popular = await getPopularVideos();
  const feed = formatFeed(popular);

  console.log(`   ${feed.items.length} vídeos encontrados`);

  fs.writeFileSync('feed.json', JSON.stringify(feed, null, 2), 'utf8');

  console.log(`\nFeed salvo em feed.json (${feed.total} itens)`);
  console.log('\nLink para MSX:');
  console.log('https://raw.githubusercontent.com/HernCst2007/youtube-feed-msx/master/feed.json');
}

main().catch(console.error);
