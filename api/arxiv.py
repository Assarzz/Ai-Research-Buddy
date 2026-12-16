from functools import lru_cache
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
OAI_URL = "https://oaipmh.arxiv.org/oai?verb=ListSets"
OAI_NS = {"oai": "http://www.openarchives.org/OAI/2.0/"}


@lru_cache(maxsize=1)
def get_valid_fields() -> list[list[str]]:
    sets = []
    url: str | None = OAI_URL
    while url:
        req = urllib.request.Request(
            url,
            headers={"User-Agent": "AiResearchBuddy/1.0"},
        )
        with urllib.request.urlopen(req) as resp:
            root = ET.fromstring(resp.read())

        for s in root.findall(".//oai:set", OAI_NS):
            spec = s.findtext("oai:setSpec", namespaces=OAI_NS)
            name = s.findtext("oai:setName", namespaces=OAI_NS)
            if spec and name:
                sets.append((spec.split(":"), name.strip()))

        token = root.findtext(".//oai:resumptionToken", namespaces=OAI_NS)
        url = f"{OAI_URL}&resumptionToken={token}" if token else None

    parents_with_children = {(p[0], p[1]) for p, _ in sets if len(p) == 3}

    fields = []
    for parts, name in sets:
        if len(parts) == 3:
            fields.append([f"{parts[1]}.{parts[2]}", name])
        elif len(parts) == 2 and (parts[0], parts[1]) not in parents_with_children:
            fields.append([parts[1], name])

    return sorted(fields, key=lambda item: item[1])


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
