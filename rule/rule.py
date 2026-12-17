from typing import Literal
from pydantic import BaseModel, Field


class Condition(BaseModel):
    """One rule the trader uses to enter or exit a trade."""

    description: str = Field(description="What the trader said about this rule, in plain words")

    category: Literal["indicator", "candle_pattern", "level", "structure", "other"] = Field(
        description="Kind of rule: an indicator, a candlestick pattern, a price level, market structure, or other"
    )

    concept: str = Field(description="The specific concept, e.g. 'RSI', 'bullish_engulfing', 'swing_high', 'break_of_structure'")

    action: Literal["above", "below", "crosses_above", "crosses_below", "breaks", "retests", "rejects", "forms"] | None = Field(
        description="What price does relative to the concept"
    )

    params: dict | None = Field(description=(
        "Settings, e.g. {'period': 14} for RSI or {'candles_each_side': 1} for a swing high "
        "(a 3-candle pattern means 1 candle on each side)"
    ))

    timeframe: str | None = Field(description="Candle timeframe this rule is checked on, e.g. '1d', '4h', '1h'")

    status: Literal["explicit", "assumed"] = Field(description=(
        "'explicit' = a programmer could implement this rule without asking any questions: "
        "the concept, its settings, the action and any value were all said or shown. "
        "On-screen text counts as shown. "
        "'assumed' = the trader mentioned this rule, but at least one detail was not given "
        "and had to be filled in. List those details in inferred_details."
    ))

    inferred_details: list[str] = Field(description=(
        "Details not given by the trader that had to be filled in, e.g. ['candles_each_side', 'period']. "
        "Empty if status is 'explicit'."
    ))

    evidence: str | None = Field(description="Timestamp and short quote or on-screen detail supporting this rule")


class Exit(BaseModel):
    """How a stop-loss or take-profit level is set."""

    type: Literal["percent", "swing_low", "swing_high", "candle_low", "candle_high", "structure", "atr", "risk_reward"] | None = Field(
        description="Method used to set the level"
    )

    value: float | None = Field(description="Numeric value for the method, e.g. 2.0 for 2 percent or 2.0 for a 1:2 risk-reward")

    status: Literal["explicit", "assumed", "missing"] = Field(description=(
        "'explicit' = the trader gave both the method and the value. "
        "'assumed' = the trader mentioned it, but the method or value had to be filled in. "
        "'missing' = the trader never mentioned it at all. A missing detail is NOT 'missing'; it is 'assumed'."
    ))

    inferred_details: list[str] = Field(description="Details that had to be filled in. Empty if explicit or missing.")

    evidence: str | None = Field(description="Timestamp and short quote supporting this level")


class Scenario(BaseModel):
    """One complete way to take a trade, e.g. 'reversal short' or 'continuation long'."""

    name: str = Field(description="Short name for this setup, e.g. 'Reversal short after rejection of an old high'")

    direction: Literal["long", "short"] = Field(description="Whether this scenario buys or sells short")

    execution_timeframe: str | None = Field(description="Timeframe on which this scenario's trades are entered and exited")

    bias_logic: Literal["all", "any"] = Field(description="'all' if every bias condition must be true, 'any' if one is enough")

    bias: list[Condition] = Field(description=(
        "Higher-timeframe context that must be true before looking for an entry, "
        "e.g. a weekly level being rejected. These do not trigger a trade on their own"
    ))

    trigger_logic: Literal["all", "any"] = Field(description="'all' if every trigger condition must be true, 'any' if one is enough")

    triggers: list[Condition] = Field(description=(
        "The exact signal that opens the trade once the bias is in place, "
        "e.g. a swing failure pattern on the 1h chart"
    ))

    invalidation: list[Condition] = Field(description=(
        "Conditions that cancel this trade idea entirely, e.g. a close above 50% of a fair value gap. "
        "Do not repeat these in exit"
    ))

    exit: list[Condition] = Field(description="Conditions for closing an open trade, apart from stop-loss, take-profit and invalidation")

    stop_loss: Exit = Field(description="Stop-loss rule for this scenario. Use status 'missing' if never mentioned")

    take_profit: Exit = Field(description="Take-profit rule for this scenario. Use status 'missing' if never mentioned")


class StrategyRules(BaseModel):
    """A trading strategy extracted from a YouTube video."""

    assets: list[str] = Field(description="Assets the strategy is applied to, e.g. ['BTCUSD']. Empty if none mentioned")

    scenarios: list[Scenario] = Field(description=(
        "Each distinct setup the trader describes. If the trader gives alternatives "
        "('if rejected... / if accepted...'), create a separate scenario for each. "
        "If the trader shows only one direction but says the strategy works both ways, "
        "create the mirrored scenario too and mark its conditions 'assumed'"
    ))

    untestable_rules: list[str] = Field(description=(
        "Rules that need outside information (news, economic calendar, sessions) or personal "
        "judgement, so they cannot be checked from price data alone. Describe each one with its timestamp"
    ))

    unclear_points: list[str] = Field(description="Anything vague, contradictory or missing that does not fit the fields above")

