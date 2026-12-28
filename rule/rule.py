from typing import Literal
from pydantic import BaseModel, Field


class ConceptDefinition(BaseModel):
    """A concept the strategy uses, defined the way this trader uses it."""

    name: str = Field(description="Name of the concept as the trader calls it, e.g. 'fair value gap', 'old high'")

    definition: str | None = Field(description=(
        "The trader's own definition, in precise step-by-step terms, e.g. 'a gap between candle 1's low "
        "and candle 3's high in a three-candle sequence'. Null if the trader never defined it"
    ))

    status: Literal["defined_by_trader", "not_defined"] = Field(description=(
        "'defined_by_trader' = the trader explained or showed exactly what it means. "
        "'not_defined' = the trader used the term without explaining it"
    ))

    evidence: str | None = Field(description="Timestamp and short quote or on-screen detail where the concept is defined or used")


class Rule(BaseModel):
    """One step of a trade setup, written so a programmer could implement it."""

    description: str = Field(description=(
        "The rule in clear, step-by-step plain language, using names from the glossary, "
        "e.g. 'Price trades above the most recent old high, then the same 1h candle closes back below it'"
    ))

    timeframe: str | None = Field(description="Candle timeframe this rule is checked on, e.g. '1w', '1h'")

    status: Literal["explicit", "assumed"] = Field(description=(
        "'explicit' = a programmer could implement this rule without asking any questions. "
        "'assumed' = at least one detail was not given and had to be filled in"
    ))

    inferred_details: list[str] = Field(description="Details that were not given and had to be filled in. Empty if explicit")

    evidence: str | None = Field(description="Timestamp and short quote or on-screen detail supporting this rule")


class Level(BaseModel):
    """How a stop-loss or take-profit price is chosen."""

    description: str | None = Field(description="How the level is set, in plain language, e.g. 'just above the high of the SFP candle'. Null if missing")

    status: Literal["explicit", "assumed", "missing"] = Field(description=(
        "'explicit' = a programmer could compute this price without asking questions. "
        "'assumed' = mentioned, but a detail had to be filled in. "
        "'missing' = never mentioned at all"
    ))

    inferred_details: list[str] = Field(description="Details that had to be filled in. Empty if explicit or missing")

    evidence: str | None = Field(description="Timestamp and short quote supporting this level")


class Scenario(BaseModel):
    """One complete way to take a trade, e.g. 'reversal short' or 'continuation long'."""

    name: str = Field(description="Short, unique name for this setup, e.g. 'Reversal short after rejection of an old high'")

    direction: Literal["long", "short"] = Field(description="Whether this scenario buys or sells short")

    execution_timeframe: str | None = Field(description="Timeframe on which trades are entered and exited")

    bias: list[Rule] = Field(description=(
        "Higher-timeframe context that must be true before looking for an entry. "
        "All must be true unless a rule's description says otherwise"
    ))

    triggers: list[Rule] = Field(description=(
        "The exact sequence that opens the trade once the bias is in place, in order. "
        "Empty if the trader never explained how to enter"
    ))

    invalidation: list[Rule] = Field(description="What cancels the trade idea entirely")

    exit: list[Rule] = Field(description="Other reasons to close an open trade, apart from stop-loss and take-profit")

    stop_loss: Level = Field(description="How the stop-loss price is chosen")

    take_profit: Level = Field(description="How the take-profit price is chosen")


class ExampleTrade(BaseModel):
    """A trade the trader shows on a chart. Used to verify the generated strategy."""

    scenario_name: str | None = Field(description="Name of the scenario this trade demonstrates")

    asset: str | None = Field(description="Asset shown on the chart, e.g. 'NQ1!'")

    timeframe: str | None = Field(description="Chart timeframe the trade is shown on")

    direction: Literal["long", "short"] | None = Field(description="Whether the trade is a buy or a short")

    entry_datetime: str | None = Field(description="Date and time of entry as read from the chart axis, ISO format if possible, e.g. '2025-03-12T14:00'")

    entry_price: float | None = Field(description="Entry price as read from the chart")

    stop_price: float | None = Field(description="Stop-loss price as read from the chart")

    target_price: float | None = Field(description="Take-profit price as read from the chart")

    outcome: str | None = Field(description="What happened, e.g. 'hit target', 'stopped out', 'not shown'")

    precision: Literal["exact", "approximate", "unknown"] = Field(description=(
        "'exact' = date and prices were clearly readable. "
        "'approximate' = roughly readable, e.g. only the week or a price area. "
        "'unknown' = the trade was shown, but date or prices could not be read"
    ))

    video_timestamp: str = Field(description="Where in the video the trade is shown, e.g. '12:33-14:31'")


class StrategyRules(BaseModel):
    """Structured notes on a trading strategy from a YouTube video, for an agent that will implement it."""

    assets: list[str] = Field(description="Assets the strategy is applied to. Empty if none mentioned")

    glossary: list[ConceptDefinition] = Field(description="Every concept the scenarios rely on, defined as this trader uses it")

    scenarios: list[Scenario] = Field(description="Each distinct setup the trader describes")

    example_trades: list[ExampleTrade] = Field(description="Every trade the trader shows on a chart. Empty if none shown")

    untestable_rules: list[str] = Field(description=(
        "Rules that need outside information (news, economic calendar) or personal judgement. "
        "Trading sessions and times of day are testable, so they do not belong here. "
        "Describe each one with its timestamp"
    ))

    unclear_points: list[str] = Field(description="Anything vague, contradictory or missing that does not fit the fields above")