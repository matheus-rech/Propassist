export interface WebSearchItem {
  id: string;
  name: string;
  url: string;
  displayUrl: string | null;
  snippet: string | null;
  siteName: string | null;
  siteIcon: string | null;
  datePublished: string | null;
  dateLastCrawled: string | null;
  cachedPageUrl: string | null;
  language: string | null;
  isFamilyFriendly: boolean | null;
  isNavigational: boolean | null;
}

export const mockSearchResults: WebSearchItem[] = [
  {
    id: "https://api.bochaai.com/v1/#WebPages.0",
    name: "计算机",
    url: "https://m.hujiang.com/ciku/w_25996_129602807/",
    displayUrl: "https://m.hujiang.com/ciku/w_25996_129602807/",
    snippet: "computer\ncalculator\ncalculating machine\ncomputing machinery\ncounting machine",
    siteName: "沪江网校",
    siteIcon: "https://th.bochaai.com/favicon?domain_url=https://m.hujiang.com/ciku/w_25996_129602807/",
    datePublished: "2025-04-16T15:36:30+08:00",
    dateLastCrawled: "2025-04-16T15:36:30Z",
    cachedPageUrl: null,
    language: null,
    isFamilyFriendly: null,
    isNavigational: null,
  },
  {
    id: "https://api.bochaai.com/v1/#WebPages.1",
    name: "人工智能",
    url: "https://baike.baidu.com/item/%E4%BA%BA%E5%B7%A5%E6%99%BA%E8%83%BD",
    displayUrl: "https://baike.baidu.com/item/人工智能",
    snippet: "Artificial Intelligence（AI）是研究、开发用于模拟、延伸和扩展人的智能的理论、方法、技术及应用系统的一门新的技术科学。",
    siteName: "百度百科",
    siteIcon: "https://th.bochaai.com/favicon?domain_url=https://baike.baidu.com/",
    datePublished: "2025-03-10T10:20:00+08:00",
    dateLastCrawled: "2025-03-15T09:00:00Z",
    cachedPageUrl: null,
    language: null,
    isFamilyFriendly: null,
    isNavigational: null,
  },
];