from googlesearch import search

query = "Bitcoin Price"
print(f"Searching for: {query}")
try:
    # Just try to get URLs first
    results = search(query, num_results=5)
    for r in results:
        print(f"URL: {r}")
except Exception as e:
    print(f"Error: {e}")
