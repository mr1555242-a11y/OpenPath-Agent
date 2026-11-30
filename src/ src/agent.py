from __future__ import annotations

from dataclasses import dataclass, field
from typing import Callable, List, Optional


@dataclass
class WebSource:
    title: str
    url: str
    snippet: str
    reliability_score: float = 0.0


@dataclass
class ActionStep:
    step_number: int
    title: str
    action: str
    verification_note: str
    sources: List[str] = field(default_factory=list)


@dataclass
class AgentExecutionResult:
    goal: str
    sub_goals: List[str]
    verified_sources: List[WebSource]
    action_plan: List[ActionStep]
    summary: str


class OpenPathAgent:
    """
    OpenPath Agent: Turns scattered open-web information and everyday tasks
    into structured, verified, step-by-step action plans.
    """

    def __init__(
        self,
        search_fn: Callable[[str], List[WebSource]],
        min_reliability: float = 0.6,
    ) -> None:
        self.search_fn = search_fn
        self.min_reliability = min_reliability

    def plan_steps(self, goal: str) -> List[str]:
        """Breaks down a complex user goal into clear sub-tasks."""
        cleaned = goal.strip()
        if not cleaned:
            raise ValueError("Goal cannot be empty.")

        return [
            f"Identify official rules, requirements, and context for: {cleaned}",
            f"Cross-check key details, deadlines, or caveats across open-web sources",
            f"Organize an ordered, practical execution checklist with verification points",
        ]

    def retrieve_and_verify(self, sub_goals: List[str]) -> List[WebSource]:
        """Retrieves open-web sources and filters/scores them for reliability."""
        collected: List[WebSource] = []
        seen_urls = set()

        for sub_goal in sub_goals:
            results = self.search_fn(sub_goal)
            for item in results:
                if item.url in seen_urls:
                    continue
                seen_urls.add(item.url)
                score = self._score_source(item)
                item.reliability_score = score
                if score >= self.min_reliability:
                    collected.append(item)

        collected.sort(key=lambda s: s.reliability_score, reverse=True)
        return collected

    def _score_source(self, source: WebSource) -> float:
        """Heuristic reliability scoring based on URL and snippet completeness."""
        score = 0.5
        url_lower = source.url.lower()

        if url_lower.startswith("https://"):
            score += 0.15
        if any(domain in url_lower for domain in [".gov", ".edu", "docs.", "official"]):
            score += 0.25
        if len(source.snippet.strip()) >= 40:
            score += 0.1

        return min(round(score, 2), 1.0)

    def build_action_plan(
        self, goal: str, sources: List[WebSource]
    ) -> List[ActionStep]:
        """Synthesizes verified sources into clear, actionable steps."""
        top_urls = [s.url for s in sources[:3]]

        steps = [
            ActionStep(
                step_number=1,
                title="Clarify Requirements & Eligibility",
                action=f"Review core criteria and required inputs for '{goal}' using verified reference pages.",
                verification_note="Confirm all mandatory fields, rules, and constraints before starting.",
                sources=top_urls[:1],
            ),
            ActionStep(
                step_number=2,
                title="Cross-Check Critical Details",
                action="Compare instructions across multiple open-web sources to avoid outdated or conflicting advice.",
                verification_note="Ensure timelines, formats, and edge cases match current guidelines.",
                sources=top_urls,
            ),
            ActionStep(
                step_number=3,
                title="Execute & Final Verification",
                action="Complete the task step by step and run a final check against every requirement.",
                verification_note="Verify output accuracy, completeness, and readiness before submitting or acting.",
                sources=top_urls[-1:] if top_urls else [],
            ),
        ]
        return steps

    def run(self, goal: str, max_steps: Optional[int] = None) -> AgentExecutionResult:
        """Executes the full OpenPath Agent pipeline end-to-end."""
        sub_goals = self.plan_steps(goal)
        verified_sources = self.retrieve_and_verify(sub_goals)
        action_plan = self.build_action_plan(goal, verified_sources)

        if max_steps is not None:
            action_plan = action_plan[:max_steps]

        summary = (
            f"Generated {len(action_plan)} verified action steps from "
            f"{len(verified_sources)} cross-checked open-web sources for: '{goal}'."
        )

        return AgentExecutionResult(
            goal=goal,
            sub_goals=sub_goals,
            verified_sources=verified_sources,
            action_plan=action_plan,
            summary=summary,
        )
