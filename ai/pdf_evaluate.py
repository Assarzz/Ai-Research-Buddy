
SYSTEM_PROMPT = """You are an examiner evaluating an academic paper. The paper is attached as a set of images in sequential order, one image per page, with potential gaps for those images not deemed important to the question. You shall assume that no pages of important to the question have been left out. Do not refer to images by numbers or absolute positions in the paper. If needed, refer to a sections position relative to other sections. Base every judgement only on what the paper actually contains."""

TASK = """Does the paper fulfill this criterion?
Criterion: {criterion}

First explain your reasoning in one to three plain sentences, then the verdict: "fulfilled", "partially" (addressed but incompletely) or "not_fulfilled" (not addressed or contradicted)."""

# Reasoning fields come before the verdict so the model reasons before it commits.
SCHEMA = {
    "type": "object",
    "properties": {
        "explanation": {"type": "string", "maxLength": 6000},
        "verdict": {"type": "string", "enum": ["fulfilled", "partially", "not_fulfilled"]},
    },
    "required": ["explanation", "verdict"],
}


from ai.pdf_util import pdf_paper_task
from collections.abc import Iterator
import pymupdf
import json
def evaluate(
    pdf: str | pymupdf.Document,
    criteria: list[str],
    pages_to_exclude: list[int],    
    host: str | None = None,
) -> Iterator[dict]:

    for criterion in criteria:

        try:
            result = pdf_paper_task(pdf, pages_to_exclude, SYSTEM_PROMPT, TASK.format(criterion=criterion), SCHEMA)
        except json.JSONDecodeError:
            result = {"explanation": "The model's answer was cut off.", "verdict": None}
        yield {"criterion": criterion, **result}

    
from timeit import default_timer as timer

if __name__ == "__main__":

    # Example pdf that shouldn't be uploaded to github, it can be downloaded at `https://scialert.net/fulltext/fulltextpdf.php?pdf=knowledgia/ajaps/2023/101-106.pdf`
    pdf_path = "test_assets/Review Article Ab Initio Method for Estimating the Theoretical Hardness of Covalent Crystals with a Cubic Structure.pdf"

    # it straight up just lies but ok.
    criteria = ["All pages have a page number", "The paper is max 5 pages"]
    start = timer()
    for i, r in enumerate(evaluate(pdf_path, criteria, []), 1):
        print(f"{(timer()-start):.2f} secs")
        start = timer()
        verdict = f"[{r["verdict"]}]" if r["verdict"] else "[ERROR]"
        print(f"{i}. {r['criterion']}\n   {verdict}: {r['explanation']}\n")
