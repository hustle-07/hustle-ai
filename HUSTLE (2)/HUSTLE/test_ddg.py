from duckduckgo_search import DDGS

with DDGS() as ddgs:
    for r in ddgs.text("Bitcoin Price", max_results=5):
        print(r)
