from typing import List
from agent import OpenPathAgent, WebSource


def mock_open_web_search(query: str) -> List[WebSource]:
    """Sample open-web retriever for local testing and demo walkthroughs."""
    return [
        WebSource(
            title="Official Guidelines & Step-by-Step Reference",
            url="https://docs.example.org/open-web-guide",
            snippet="Provides official requirements, step-by-step instructions, and verification checklist.",
        ),
        WebSource(
            title="Community Troubleshooting & Common Pitfalls",
            url="https://example.com/common-mistakes",
            snippet="Highlights frequent errors users encounter and how to resolve them quickly.",
        ),
        WebSource(
            title="Unverified Forum Snippet",
            url="http://random-blog.example.net/post",
            snippet="Short note.",
        ),
    ]


def main() -> None:
    agent = OpenPathAgent(search_fn=mock_open_web_search, min_reliability=0.6)
    goal = "Verify requirements and complete an urgent multi-step task accurately"

    result = agent.run(goal)

    print("=== OpenPath Agent Execution Report ===")
    print(f"Goal: {result.goal}\n")

    print("1. Planned Sub-Goals:")
    for idx, sg in enumerate(result.sub_goals, start=1):
        print(f"   - [{idx}] {sg}")

    print("\n2. Verified Open-Web Sources:")
    for src in result.verified_sources:
        print(f"   - {src.title} ({src.url}) | Reliability: {src.reliability_score}")

    print("\n3. Structured Action Plan:")
    for step in result.action_plan:
        print(f"   Step {step.step_number}: {step.title}")
        print(f"     Action: {step.action}")
        print(f"     Check : {step.verification_note}")

    print(f"\nSummary: {result.summary}")


if __name__ == "__main__":
    main()
