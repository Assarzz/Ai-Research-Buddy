import json

import ollama

from ai.pdf_util import DEFAULT_MODEL
from api.arxiv import most_recent_PDFs_in_field

SYSTEM_PROMPT = (
    "You are a research assistant summarizing recent arXiv papers based on their "
    "titles and abstracts. Be concise and rely only on the provided text."
)

TASK = """Summarize the following {count} recent arXiv papers in `{scientific_field}`.
Provide:
1. A short overview across all papers (2-4 sentences).
2. A 2-3 sentence summary for each paper using its exact title.

{papers_text}"""

SCHEMA = {
    "type": "object",
    "properties": {
        "overview": {"type": "string", "maxLength": 4000},
        "paper_summaries": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "title": {"type": "string"},
                    "summary": {"type": "string", "maxLength": 3000},
                },
                "required": ["title", "summary"],
            },
        },
    },
    "required": ["overview", "paper_summaries"],
}


def summarize(
    scientific_field: str,
    papers_to_get: int = 5,
    model: str = DEFAULT_MODEL,
    host: str | None = None,
) -> dict:
    papers = list(most_recent_PDFs_in_field(papers_to_get, scientific_field))
    papers_text = "\n\n".join(
        f"Paper {i}:\nTitle: {p['title']}\nAbstract: {p['abstract']}"
        for i, p in enumerate(papers, 1)
    )
    task = TASK.format(count=len(papers), scientific_field=scientific_field, papers_text=papers_text)
    num_ctx = ((len(SYSTEM_PROMPT + task) // 3 + 1024) // 4096 + 1) * 4096

    response = ollama.Client(host=host).chat(
        model=model,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": task},
        ],
        format=SCHEMA,
        think=False,
        keep_alive="15m",
        options={"num_ctx": num_ctx, "temperature": 0.5},
    )
    result = json.loads(response.message.content)

    result["papers"] = [
        {
            **paper,
            "pdf_url": paper["pdf_url"],
        }
        for paper in papers
    ]

    return result


if __name__ == "__main__":

    summary = summarize("cs.AI", 5)
    print(f"{summary["overview"]} \n\n")

    for paper_summary in summary["paper_summaries"]:
        print(f"{paper_summary} \n")
