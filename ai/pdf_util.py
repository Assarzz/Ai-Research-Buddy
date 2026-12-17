import json
import ollama
import pymupdf



# So basically qwen3-vl and qwen3.5 models both support text as well as images natively. So we just divide the pdf into a couple of images and pass them. 
# qwen3.5 is seemingly better and faster but it refuses to cache the loaded pdf.
# Caching means the pdf only needs to be loaded once for the first chat, and doesn't have to be reloaded for every new message in the chat (which would be the case with qwen3.5 models that fail to cache), saving like 20 seconds for every chat after the first one. (It takes a long time to read a pdf full of images)
# If we had all criteria bunched together from the start, we could just pass them all at once and then caching doesn't matter and qwen3.5 is for sure better.
DEFAULT_MODEL = "qwen3-vl:2b-instruct-q8_0"



def render_pages(doc: pymupdf.Document, pages_to_use: list[int], max_side: int = 1024) -> list[tuple[bytes, int, int]]:
    """Render every page to PNG with its longest side at most max_side pixels. Returns (png, width, height)."""
    pages = []
    page_num = 1
    for page in doc:
        if page_num in pages_to_use:
            page_num += 1
            continue
        zoom = min(max_side / max(page.rect.width, page.rect.height), 200 / 72)  # cap at 200 dpi
        pix = page.get_pixmap(matrix=pymupdf.Matrix(zoom, zoom))
        pages.append((pix.tobytes("png"), pix.width, pix.height))
        page_num += 1

    return pages



import math

def qwen3vl_image_tokens(
    w: int,
    h: int,
    factor: int = 32,
    min_pixels: int = 1024 * 32 * 32,
    max_pixels: int = 16384 * 32 * 32,
) -> int:
    """Estimates how many tokens some page with certain width and height will take up in the context window. Ollama requires that we pass the context size, `num_ctx`, otherwise by default it has a very short context window and basically all of the pdf gets truncated/not known about"""
    h_bar = round(h / factor) * factor
    w_bar = round(w / factor) * factor
    if h_bar * w_bar > max_pixels:
        beta = math.sqrt((h * w) / max_pixels)
        h_bar = max(factor, math.floor(h / beta / factor) * factor)
        w_bar = max(factor, math.floor(w / beta / factor) * factor)
    elif h_bar * w_bar < min_pixels:
        beta = math.sqrt(min_pixels / (h * w))
        h_bar = math.ceil(h * beta / factor) * factor
        w_bar = math.ceil(w * beta / factor) * factor
    return (h_bar // factor) * (w_bar // factor) + 2  # +2 for vision start/end tokens


def context_size(pages: list[tuple[bytes, int, int]]) -> int:
    """Context window for the paper plus room for a criterion and answer, rounded up.

    It depends only on the paper, so all criteria use the same value: changing num_ctx
    reloads the model and discards the cached pages. Ollama silently truncates prompts
    that don't fit"""
    tokens = sum(qwen3vl_image_tokens(w, h) for _, w, h in pages) + 4096
    
    print("context_size: ",int(tokens // 4096 + 1) * 4096)
    return int(tokens // 4096 + 1) * 4096


def pdf_paper_task(
    pdf: str | pymupdf.Document,
    pages_to_exclude: list[int],
    system_prompt: str,
    task: str,
    schema: str,
    model: str = DEFAULT_MODEL,
    max_side: int = 1024,
    host: str | None = None,
) -> dict:
    """
    Given some pages from a scientific paper in PDF format, a task, a system prompt, and a schema it generates a single response following the schema

    verdict is None if the model's answer was cut off (no usable judgement).
    Raises ollama.ResponseError (e.g. model not pulled) or ConnectionError (Ollama not running).
    """

    if isinstance(pdf, str):
        try:
            doc = pymupdf.open(pdf)
        except Exception as e:
            print(f"Failed to open PDF document from path: {e}")
    else:
        doc = pdf

    pages = render_pages(doc, pages_to_exclude, max_side)
    client = ollama.Client(host=host)
    paper = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": f"The set of available pages from the paper ({len(pages)} pages):", "images": [png for png, _, _ in pages]},
    ]
    options = {"num_ctx": context_size(pages), "temperature": 0.5, "num_predict": 1024}

    response = client.chat(
        model=model,
        messages=paper + [{"role": "user", "content": task}],
        format=schema,
        think=False,
        keep_alive="15m",
        options=options,
    )
    try:
        result = json.loads(response.message.content)
    except json.JSONDecodeError:  # only if the answer was cut off at num_predict
        print(response.message.content)
        raise
    return result
