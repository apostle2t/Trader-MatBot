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

    params: dict | None = Field(description="Settings, e.g. {'period': 14} for RSI or {'lookback': 20} for a swing high")

    timeframe: str | None = Field(description="Candle timeframe this rule is checked on, e.g. '1d', '4h', '1h'")

    status: Literal["explicit", "assumed"] = Field(description=(
        "'explicit' = the trader said or showed every detail of this rule: the concept, its settings, "
        "the action and any value. On-screen text counts as shown. "
        "'assumed' = the trader mentioned this rule, but at least one detail was not given and had to "
        "be filled in. List those details in inferred_details."
    ))

    inferred_details: list[str] = Field(description=(
        "Details not given by the trader that had to be filled in, e.g. ['lookback', 'period']. "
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


class StrategyRules(BaseModel):
    """A trading strategy extracted from a YouTube video."""

    assets: list[str] = Field(description="Assets the strategy is applied to, e.g. ['BTCUSD']. Empty if none mentioned")

    execution_timeframe: str | None = Field(description="Timeframe on which trades are entered and exited")

    direction: Literal["long", "short", "both"] | None = Field(description="Whether the strategy buys, sells short, or both")

    entry_logic: Literal["all", "any"] = Field(description="'all' if every entry condition must be true, 'any' if one is enough")

    entry: list[Condition] = Field(description="Conditions for entering a trade")

    exit_logic: Literal["all", "any"] = Field(description="'all' if every exit condition must be true, 'any' if one is enough")

    exit: list[Condition] = Field(description="Conditions for exiting a trade, apart from stop-loss and take-profit")

    stop_loss: Exit = Field(description="Stop-loss rule. Use status 'missing' if never mentioned")

    take_profit: Exit = Field(description="Take-profit rule. Use status 'missing' if never mentioned")

    unclear_points: list[str] = Field(description="Anything vague, contradictory, discretionary or not testable")


