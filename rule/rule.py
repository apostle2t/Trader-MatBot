from typing import Literal
from pydantic import BaseModel, Field

Status = Literal["explicit", "assumed", "missing"]


class Condition(BaseModel):
    """One rule the trader uses to enter or exit a trade."""

    description: str = Field(description="What the trader said about this rule, in plain words")

    indicator: str | None = Field(description="Indicator used, e.g. 'RSI', 'EMA', 'MACD', or 'price' if it is a pure price rule")

    params: dict | None = Field(description="Indicator settings, e.g. {'period': 14}")

    operator: Literal["above", "below", "crosses_above", "crosses_below"] | None = Field(
        description="How the indicator is compared to its target"
    )

    compare_to: str | None = Field(description="What it is compared to, e.g. '70', 'EMA_200', 'price'")

    timeframe: str | None = Field(description="Candle timeframe this rule is checked on, e.g. '1d', '4h', '1h'")

    status: Status = Field(description=(
        "'explicit' = the trader said or showed ALL details of this rule: the indicator, "
        "its settings, the comparison (above/below/crosses) and the value. On-screen text "
        "such as 'RSI (14)' counts as shown. "
        "'assumed' = the trader mentioned the idea, but at least one of those details "
        "had to be inferred, e.g. 'when it's overbought' without a number. "
        "'missing' = the trader never mentioned this rule at all."
    ))

    evidence: str | None = Field(description="Timestamp and short quote from the video supporting this rule, e.g. \"03:12: 'when RSI goes over 70'\"")


class Exit(BaseModel):
    """How a stop-loss or take-profit level is set."""

    type: Literal["percent", "swing_low", "swing_high", "atr", "indicator"] | None = Field(
        description="Method used to set the level"
    )

    value: float | None = Field(description="Numeric value for the method, e.g. 2.0 for 2 percent or 1.5 for 1.5x ATR")

    status: Status = Field(description="'explicit', 'assumed', or 'missing'")

    evidence: str | None = Field(description="Timestamp and short quote supporting this level")


class StrategyRules(BaseModel):
    """A trading strategy extracted from a YouTube video."""

    assets: list[str] = Field(description="Assets the strategy is applied to, e.g. ['BTCUSD', 'ETHUSD']. Empty if none mentioned")

    execution_timeframe: str | None = Field(description="Timeframe on which trades are entered and exited")

    direction: Literal["long", "short", "both"] | None = Field(description="Whether the strategy buys, sells short, or both")

    entry_logic: Literal["all", "any"] = Field(description="'all' if every entry condition must be true, 'any' if one is enough")

    entry: list[Condition] = Field(description="Conditions for entering a trade")

    exit_logic: Literal["all", "any"] = Field(description="'all' if every exit condition must be true, 'any' if one is enough")

    exit: list[Condition] = Field(description="Conditions for exiting a trade, apart from stop-loss and take-profit")

    stop_loss: Exit | None = Field(description="Stop-loss rule, or null if never mentioned")

    take_profit: Exit | None = Field(description="Take-profit rule, or null if never mentioned")

    unclear_points: list[str] = Field(description="Anything vague, contradictory, or not testable that does not fit the fields above")


