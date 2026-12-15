# People search in Python

These examples use the [PeopleSearch.im Python SDK](https://pypi.org/project/peoplesearch/). You can run all three without buying credits.

## Compare a search total with the rows you receive

[Open the notebook in Colab](https://colab.research.google.com/github/founden-bot/peoplesearch-python/blob/main/guides/kaggle/peoplesearch-quickstart.ipynb) or [download the notebook](kaggle/peoplesearch-quickstart.ipynb) for Kaggle.

Calculate the maximum cost of a batch, then compare a people search with a company search. The notebook runs with paid lookups off. Try the budget exercise even if you have no network access.

## Give an agent a spending limit

[Run the Python examples](devto/give-your-python-agent-b2b-people-search.md) to reject invalid counts, handle an HTTP 402 and test what happens if a response gets lost. The paid call uses a test double that counts how often it was called.

## Run a search interface

[The Gradio example](huggingface-space/) displays masked results. To run it locally, open the repository root in an environment with Python, then run these commands.

```sh
cd guides/huggingface-space
python -m pip install gradio -r requirements.txt
python app.py
```

Open the local address that Gradio prints. Try a role, industry and location, then compare the total with the number of previews. Keep any credentials in your environment or Space secrets.

## Pricing and keys

The [API documentation](https://peoplesearch.im/developers?utm_source=github&utm_medium=guide&utm_campaign=python) explains how to create a key. The examples calculate costs using the [base rate of $5 for 100 credits](https://peoplesearch.im/pricing?pack=starter&utm_source=github&utm_medium=guide&utm_campaign=python). A new full profile costs one credit. A verified email costs one more, refunded if no email is found.
