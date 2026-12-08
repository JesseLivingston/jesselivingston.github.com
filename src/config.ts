export const SITE = {
  title: '收盘手记',
  titleEn: 'AFTER THE CLOSE',
  description:
    '关于股票与期货的个人观察：盘后复盘、品种研究、少量选股，以及交易里的杂想。',
  author: 'Jesse',
  email: '',
  url: 'https://jesselivingston.github.io',
  locale: 'zh-CN',
  period: '丙午年 · 冬',
  location: '上海',
  issue: '第 012 期',
};

export const CATEGORIES = {
  commentary: { label: '市场观察', en: 'MARKET NOTES' },
  review: { label: '交易复盘', en: 'REVIEW' },
  picks: { label: '选股笔记', en: 'SCREENING' },
  notes: { label: '交易随笔', en: 'JOURNAL' },
} as const;

export type CategoryKey = keyof typeof CATEGORIES;

export const NAV = [
  { label: '市场观察', href: '/categories/commentary/' },
  { label: '交易复盘', href: '/categories/review/' },
  { label: '选股笔记', href: '/categories/picks/' },
  { label: '交易随笔', href: '/categories/notes/' },
  { label: '关于', href: '/about/' },
];
