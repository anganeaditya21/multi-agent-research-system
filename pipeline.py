from agents import (
    writer_chain,
    critic_chain,
    revision_chain
)
from tools import raw_search, scrape_url
import re 
def extract_score(feedback):
    match = re.search(r"Score:\s*(\d+(?:\.\d+)?)", feedback)

    if match:
        return float(match.group(1))

    return 0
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

    # critic + revision loop
    print("\n" + " =" * 50)
    print("step 4 - critic and revision loop")
    print("=" * 50)

    report = state["report"]
    if not report:
        raise ValueError("Writer returned an empty report.")
    state["feedback_history"] = []

    for i in range(3):

        print(f"\nIteration {i+1}")
        print("-" * 50)

        feedback = critic_chain.invoke({
            "report": report
        })
        state["feedback_history"].append(feedback)

        print("\nCritic Feedback:\n")
        print(feedback)

        score = extract_score(feedback)

        print(f"\nScore = {score}/10")

        if score >= 8:
            print("\nTarget quality reached.")
            break

        print("\nRevising report...")

        report = revision_chain.invoke({
            "topic": topic,
            "report": report,
            "feedback": feedback
        })

    state["feedback"] = feedback
    state["final_report"] = report

    print("\nFeedback History:")

    for idx, fb in enumerate(state["feedback_history"], start=1):
        score = extract_score(fb)
        print(f"Iteration {idx}: {score}/10")

    print("\n" + "=" * 50)
    print("FINAL REVISED REPORT")
    print("=" * 50)

    print(state["final_report"])

    return state



if __name__ == "__main__":
    topic = input("\n Enter a research topic : ")
    run_research_pipeline(topic)
