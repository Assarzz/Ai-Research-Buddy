import urllib.request
import xml.etree.ElementTree as ET
from collections.abc import Iterator

URL = (
    "https://export.arxiv.org/api/query"
    "?search_query=cat:{scientific_field}"
    "&sortBy=submittedDate"
    "&sortOrder=descending"
    "&start=0&max_results={PDFs_to_get}"
)
NS = {"atom": "http://www.w3.org/2005/Atom"}


def most_recent_PDFs_in_field(
    PDFs_to_get: int,
    scientific_field: str,
) -> Iterator[dict]:
    req = urllib.request.Request(
        URL.format(scientific_field=scientific_field, PDFs_to_get=PDFs_to_get),
        headers={"User-Agent": "AiResearchBuddy/1.0"},
    )
    with urllib.request.urlopen(req) as resp:
        root = ET.fromstring(resp.read())

    for entry in root.findall("atom:entry", NS):
        pdf_link = entry.find("atom:link[@title='pdf']", NS)
        if pdf_link is None:
            continue

        yield {
            "arxiv_id": entry.findtext("atom:id", namespaces=NS).split("/")[-1],
            "title": " ".join(entry.findtext("atom:title", namespaces=NS).split()),
            "abstract": " ".join(entry.findtext("atom:summary", namespaces=NS).split()),
            "published": entry.findtext("atom:published", namespaces=NS),
            "pdf_url": pdf_link.attrib["href"],
        }


if __name__ == "__main__":
    for p in most_recent_PDFs_in_field(5, "cs.AI"):
        print(f"Title: {p['title']}\nAbstract: {p['abstract']}\n")
