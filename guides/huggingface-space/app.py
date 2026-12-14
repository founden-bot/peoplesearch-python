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
    if not data.get("ok"):
        note = data.get("error") or "The search did not run."
        if data.get("top_up_url"):
            note += f" [Add credits]({data['top_up_url']})"
        return note, []
    rows = [
        [r.get("maskedName") or r.get("name") or "", r.get("title") or "", r.get("industry") or "",
         r.get("companySize") or "", r.get("location") or ""]
        for r in (data.get("results") or [])
    ]
    total = data.get("total") or 0
    summary = (
        f"**{total:,} people match.** Understood as: {data.get('summary') or query}\n\n"
        f"Full names, profiles and verified work emails: [get a free API key]({DEVELOPERS}) "
        f"or [buy 100 credits for $5]({PACK}) (Stripe checkout, no subscription)."
    )
    return summary, rows


with gr.Blocks(title="B2B People Search") as demo:
    gr.Markdown(
        "# B2B People Search\n"
        "Describe who you want in plain English. Searching is free; see "
        "[the Python SDK and agent framework packages](https://github.com/founden-bot/peoplesearch-python)."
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
