import os
import random
import re
import sys

DAMPING = 0.85
SAMPLES = 10000


def main():
    if len(sys.argv) != 2:
        sys.exit("Usage: python pagerank.py corpus")
    corpus = crawl(sys.argv[1])
    ranks = sample_pagerank(corpus, DAMPING, SAMPLES)
    print(f"PageRank Results from Sampling (n = {SAMPLES})")
    for page in sorted(ranks):
        print(f"  {page}: {ranks[page]:.4f}")
    ranks = iterate_pagerank(corpus, DAMPING)
    print(f"PageRank Results from Iteration")
    for page in sorted(ranks):
        print(f"  {page}: {ranks[page]:.4f}")


def crawl(directory):
    """
    Parse a directory of HTML pages and check for links to other pages.
    Return a dictionary where each key is a page, and values are
    a list of all other pages in the corpus that are linked to by the page.
    """
    pages = dict()

    # Extract all links from HTML files
    for filename in os.listdir(directory):
        if not filename.endswith(".html"):
            continue
        with open(os.path.join(directory, filename)) as f:
            contents = f.read()
            links = re.findall(r"<a\s+(?:[^>]*?)href=\"([^\"]*)\"", contents)
            pages[filename] = set(links) - {filename}

    # Only include links to other pages in the corpus
    for filename in pages:
        pages[filename] = set(
            link for link in pages[filename]
            if link in pages
        )

    return pages


def transition_model(corpus, page, damping_factor):
    """
    Return a probability distribution over which page to visit next,
    given a current page.

    With probability `damping_factor`, choose a link at random
    linked to by `page`. With probability `1 - damping_factor`, choose
    a link at random chosen from all pages in the corpus.
    """
    distribution = {}
    num_pages = len(corpus)

    if corpus[page]:
        distribution = {}
    num_pages = len(corpus)
    
    # If the page has outgoing links
    if corpus[page]:
        # Initialize the distribution for each page
        for linked_page in corpus:
            distribution[linked_page] = (1 - damping_factor) / num_pages
            
        # Add probabilities for linked pages
        linked_pages = corpus[page]
        for linked_page in linked_pages:
            distribution[linked_page] += damping_factor / len(linked_pages)
    
    # If the page has no outgoing links, distribute uniformly
    else:
        for linked_page in corpus:
            distribution[linked_page] = 1 / num_pages
    
    return distribution


def sample_pagerank(corpus, damping_factor, n):
    """
    Return PageRank values for each page by sampling `n` pages
    according to transition model, starting with a page at random.

    Return a dictionary where keys are page names, and values are
    their estimated PageRank value (a value between 0 and 1). All
    PageRank values should sum to 1.
    """
    pagerank = {page: 0 for page in corpus}
    num_pages = len(corpus)

    # First sample: choose a random page
    current_page = random.choice(list(corpus.keys()))
    
    # Generate n samples
    for i in range(n):
        pagerank[current_page] += 1
        
        # Get the transition model for the current page
        next_page_distribution = transition_model(corpus, current_page, damping_factor)
        
        # Select the next page based on the distribution
        current_page = random.choices(list(next_page_distribution.keys()), 
                                      weights=next_page_distribution.values(), 
                                      k=1)[0]
    
    # Normalize the pagerank values
    for page in pagerank:
        pagerank[page] /= n
    
    return pagerank


def iterate_pagerank(corpus, damping_factor):
    """
    Return PageRank values for each page by iteratively updating
    PageRank values until convergence.

    Return a dictionary where keys are page names, and values are
    their estimated PageRank value (a value between 0 and 1). All
    PageRank values should sum to 1.
    """
    num_pages = len(corpus)
    page_rank = {page: 1 / num_pages for page in corpus}
    new_page_rank = page_rank.copy()
    
    change = float('inf')
    
    while change > 0.001:
        for page in corpus:
            total_rank = 0
            for linking_page in corpus:
                if page in corpus[linking_page]:
                    total_rank += page_rank[linking_page] / len(corpus[linking_page])
                if len(corpus[linking_page]) == 0:  # Handle no outgoing links
                    total_rank += page_rank[linking_page] / num_pages
            new_page_rank[page] = (1 - damping_factor) / num_pages + damping_factor * total_rank
        
        change = max(abs(new_page_rank[page] - page_rank[page]) for page in corpus)
        page_rank = new_page_rank.copy()
    
    return page_rank


if __name__ == "__main__":
    main()
