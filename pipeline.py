from agents import writer_chain, critic_chain
from tools import raw_search, scrape_url
def run_research_pipeline(topic : str) -> dict:

    state = {}

    #search agent working 
    print("\n"+" ="*50)
    print("step 1 - search agent is working ...")
    print("="*50)

    search_result = raw_search(topic)

    state["search_results"] = search_result

    print("\n search result ",state['search_results'])

    #step 2 - reader agent 
    print("\n"+" ="*50)
    print("step 2 - Reader agent is scraping top resources ...")
    print("="*50)

    urls = [r["url"] for r in state["search_results"]["results"]]

    print("\nURLs Found:")
    for u in urls:
        print(u)

    all_content = []

    for url in urls:
        content = scrape_url.invoke({"url": url})

        all_content.append(
            f"\n\nSOURCE: {url}\n\n{content}"
        )

    state["scraped_content"] = "\n".join(all_content)

    print(
        "\nScraped characters:",
        len(state["scraped_content"])
    )
    #step 3 - writer chain 

    print("\n"+" ="*50)
    print("step 3 - Writer is drafting the report ...")
    print("="*50)

    research_combined = state["scraped_content"]

    state["report"] = writer_chain.invoke({
        "topic" : topic,
        "research" : research_combined
    })

    print("\n Final Report\n",state['report'])

    #critic report 

    print("\n"+" ="*50)
    print("step 4 - critic is reviewing the report ")
    print("="*50)

    state["feedback"] = critic_chain.invoke({
        "report":state['report']
    })

    print("\n critic report \n", state['feedback'])

    return state



if __name__ == "__main__":
    topic = input("\n Enter a research topic : ")
    run_research_pipeline(topic)