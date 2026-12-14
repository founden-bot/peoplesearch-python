# Guides for other platforms

Ready-to-publish copies of the PeopleSearch.im Python guides for platforms where the company's account is still being
set up. Each goes live with one command once its account exists.

| Platform | What | Publish |
|---|---|---|
| Hugging Face | Gradio Space: free plain-English people search on the `peoplesearch` SDK (`huggingface-space/`) | `hf upload <user>/b2b-people-search huggingface-space . --repo-type space`, then add the `PEOPLESEARCH_API_KEY` Space secret |
| Kaggle | Public notebook built from the quickstart (`kaggle/`) | set `id` in `kernel-metadata.json` to `<user>/...`, then `kaggle kernels push -p kaggle` |
| DEV.to | Tutorial article (`devto/`) | `POST https://dev.to/api/articles` with the markdown as `body_markdown` and an `api-key` header, then set `published: true` |
