import {parseMarketIndex} from '@deepseek-ai/dsh-plugin-market-index';
import {readFileSync} from 'node:fs';
for(const url of ['https://chosenecho.github.io/dsh-plugin-index/index.json','git+https://github.com/ChosenEcho/dsh-plugin-index.git']) {
  const index = parseMarketIndex(JSON.parse(readFileSync('index.json','utf8')),url);
  console.log(url,index.plugins.length);
}
