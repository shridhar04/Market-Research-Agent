from __future__ import annotations

import xml.etree.ElementTree as ET
from dataclasses import dataclass

import httpx

try:
    from bs4 import BeautifulSoup
except Exception:
    BeautifulSoup = None


@dataclass
class Article:
    title: str
    link: str
    source: str
    summary: str


class ExternalDataCollector:
    def __init__(self, timeout_seconds: float = 8.0):
        self.timeout_seconds = timeout_seconds

    def fetch(self, url: str) -> str:
        with httpx.Client(timeout=self.timeout_seconds, follow_redirects=True) as client:
            response = client.get(url)
            response.raise_for_status()
            return response.text

    def fetch_rss_articles(self, feeds: list[str], max_items: int = 10) -> list[Article]:
        output: list[Article] = []
        for feed in feeds:
            try:
                xml_text = self.fetch(feed)
                root = ET.fromstring(xml_text)
                channel = root.find("channel")
                items = channel.findall("item") if channel is not None else root.findall(".//item")
                for item in items[:max_items]:
                    title = (item.findtext("title") or "").strip()
                    link = (item.findtext("link") or "").strip()
                    summary = (item.findtext("description") or "").strip()
                    if not title:
                        continue
                    if BeautifulSoup is not None:
                        clean_summary = BeautifulSoup(summary, "html.parser").get_text()
                    else:
                        clean_summary = summary
                    output.append(Article(title=title, link=link, source=feed, summary=clean_summary))
            except Exception:
                continue
        return output[:max_items]

    def collect_quick_commerce_data(self, region: str, max_items: int = 10) -> list[Article]:
        query = f"quick commerce {region} grocery delivery"
        google_news_rss = f"https://news.google.com/rss/search?q={query.replace(' ', '+')}"
        return self.fetch_rss_articles([google_news_rss], max_items=max_items)

    def normalize_feedback(self, raw_feedback: list[str]) -> list[str]:
        cleaned: list[str] = []
        for text in raw_feedback:
            s = " ".join(text.split())
            if s:
                cleaned.append(s)
        return cleaned
