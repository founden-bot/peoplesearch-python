"""B2B people search in plain English, on the official PeopleSearch.im Python SDK.

The search is free. Set PEOPLESEARCH_API_KEY as a Space secret to lift the keyless limit (3 results a search,
10 searches a day per address); without it the Space runs keyless.
"""

from __future__ import annotations

import gradio as gr
from peoplesearch import run_tool_dict

UTM = "utm_source=huggingface&utm_medium=space&utm_campaign=people-search"
DEVELOPERS = f"https://peoplesearch.im/developers?{UTM}"
PACK = f"https://peoplesearch.im/pricing?pack=starter&{UTM}"
COLUMNS = ["Name", "Title", "Industry", "Company size", "Location"]

EXAMPLES = [
    "Heads of growth at fintech companies in New York",
    "HR managers at hospitals in Texas",
    "CTOs of Series A startups in Berlin",
    "Founders of B2B SaaS companies in London",
]


def search(query: str):
    query = (query or "").strip()
    if not query:
        return "Describe who you are looking for.", []
    data = run_tool_dict("search_people", {"query": query})
    if data.get("status") == 429:
        return "The shared search limit has been reached. Try again later or run the SDK with your own key.", []
    if not data.get("ok"):
        return "Search is unavailable. Try a more specific description or try again later.", []
    rows = [
        [r.get("maskedName") or "", r.get("title") or "", r.get("industry") or "",
         r.get("companySize") or "", r.get("location") or ""]
        for r in (data.get("results") or [])
    ]
    total = data.get("total") or 0
    return f"**{total:,} people match.** Showing {len(rows)} previews.", rows


with gr.Blocks(title="B2B People Search") as demo:
    gr.Markdown(
        "# B2B People Search\n"
        "Search by role, industry and location. The results show masked previews. "
        "[Python examples](https://github.com/founden-bot/peoplesearch-python)\n\n"
        f"[API keys and documentation]({DEVELOPERS}) · [100 credits for $5]({PACK}) "
        "(one-time pack, select Buy to open Stripe)."
    )
    query = gr.Textbox(label="Who are you looking for?", placeholder=EXAMPLES[0])
    run = gr.Button("Search", variant="primary")
    summary = gr.Markdown()
    table = gr.Dataframe(headers=COLUMNS, interactive=False, wrap=True)
    gr.Examples(EXAMPLES, inputs=query)
    run.click(search, inputs=query, outputs=[summary, table])
    query.submit(search, inputs=query, outputs=[summary, table])

if __name__ == "__main__":
    demo.launch()
