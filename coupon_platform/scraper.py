"""
即時網路優惠情報抓取模組 (Live Web Deals Scraper)
透過台灣公開 RSS 來源即時抓取最新「速食優惠代碼」與「手搖飲料買一送一」情報，
自動分類為「速食」或「飲料」並萃取優惠代碼，寫入 LiveDealNews 資料表。
"""
import re
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from email.utils import parsedate_to_datetime
from extensions import db
from models import LiveDealNews
from utils import TAIPEI_TZ, tw_now

COMBINED_QUERY = '(肯德基 OR 漢堡王 OR 麥當勞 OR 摩斯漢堡 OR 必勝客 OR 拿坡里 OR 迷客夏 OR 麻古 OR 星巴克 OR 可不可 OR CoCo OR 手搖飲) (優惠代碼 OR 買一送一 OR 優惠券) when:14d'

BEVERAGE_KEYWORDS = ('飲料', '手搖', '星巴克', '迷客夏', '麻古', 'coco', '50嵐', '可不可', '清心', '珍奶', '拿鐵', '咖啡', '紅茶', '綠茶')
CODE_PATTERN = re.compile(r'\b(P\d{4}|122\d{3}|[1-5]\d{4})\b')


def _classify_category(title: str) -> str:
    lower_title = title.lower()
    if any(kw in lower_title for kw in BEVERAGE_KEYWORDS):
        return '飲料'
    return '速食'


def _format_pub_date(pub_raw: str) -> str:
    if not pub_raw:
        return ''
    try:
        dt = parsedate_to_datetime(pub_raw)
        if dt.tzinfo is not None:
            dt = dt.astimezone(TAIPEI_TZ)
        return dt.strftime('%m/%d %H:%M')
    except Exception:
        return pub_raw[:16]


def fetch_and_sync_live_deals(limit_per_query: int = 15, timeout: int = 6) -> dict:
    """
    從網路抓取最新台灣速食與手搖飲料優惠快訊，更新資料庫並回傳同步結果。
    """
    fetched_items = []
    seen_titles = set()
    errors = []

    encoded_q = urllib.parse.quote(COMBINED_QUERY)
    rss_url = f'https://news.google.com/rss/search?q={encoded_q}&hl=zh-TW&gl=TW&ceid=TW:zh-Hant'
    req = urllib.request.Request(
        rss_url,
        headers={'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'}
    )

    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            xml_bytes = resp.read()
        root = ET.fromstring(xml_bytes)
        items = root.findall('./channel/item')[:limit_per_query]
        for item in items:
            raw_title = (item.findtext('title') or '').strip()
            link = (item.findtext('link') or '').strip()
            pub_raw = (item.findtext('pubDate') or '').strip()
            source_el = item.find('source')
            source_name = source_el.text.strip() if (source_el is not None and source_el.text) else ''

            clean_title = raw_title
            if ' - ' in raw_title:
                parts = raw_title.rsplit(' - ', 1)
                clean_title = parts[0].strip()
                if not source_name:
                    source_name = parts[1].strip()

            if not clean_title or not link or clean_title in seen_titles:
                continue
            seen_titles.add(clean_title)

            codes = CODE_PATTERN.findall(clean_title)
            fetched_items.append({
                'title': clean_title[:250],
                'source_name': (source_name or '網路情報')[:100],
                'category_tag': _classify_category(clean_title),
                'link': link[:600],
                'published_str': _format_pub_date(pub_raw),
                'extracted_codes': ', '.join(dict.fromkeys(codes))[:120],
            })
    except Exception as exc:
        errors.append(str(exc))

    inserted = 0
    updated = 0
    now = tw_now()

    if fetched_items:
        for data in fetched_items:
            existing = LiveDealNews.query.filter_by(link=data['link']).first()
            if existing:
                existing.title = data['title']
                existing.source_name = data['source_name']
                existing.category_tag = data['category_tag']
                existing.published_str = data['published_str']
                existing.extracted_codes = data['extracted_codes']
                existing.fetched_at = now
                updated += 1
            else:
                dup_title = LiveDealNews.query.filter_by(title=data['title']).first()
                if dup_title:
                    dup_title.fetched_at = now
                    continue
                news = LiveDealNews(
                    title=data['title'],
                    source_name=data['source_name'],
                    category_tag=data['category_tag'],
                    link=data['link'],
                    published_str=data['published_str'],
                    extracted_codes=data['extracted_codes'],
                    fetched_at=now
                )
                db.session.add(news)
                inserted += 1

        all_rows = LiveDealNews.query.order_by(LiveDealNews.fetched_at.desc(), LiveDealNews.id.desc()).all()
        for old_row in all_rows[30:]:
            db.session.delete(old_row)

        db.session.commit()

    return {
        'success': len(fetched_items) > 0,
        'fetched': len(fetched_items),
        'inserted': inserted,
        'updated': updated,
        'errors': errors,
        'synced_at': now.strftime('%Y-%m-%d %H:%M')
    }
