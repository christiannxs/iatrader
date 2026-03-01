"""Gera sinal de trading (CALL/PUT) a partir de velas ou modelo."""
import random
from typing import Literal
from enum import Enum


class SignalType(str, Enum):
    CALL = "CALL"
    PUT = "PUT"
    HOLD = "HOLD"


def probabilistic_signal(last_prices: list[float], threshold: float = 0.02) -> SignalType:
    """
    Estratégia probabilística simples: tendência recente.
    Se preço subiu acima do threshold -> CALL, senão PUT.
    """
    if len(last_prices) < 2:
        return SignalType.HOLD
    current = last_prices[-1]
    previous = last_prices[-2]
    change = (current - previous) / previous if previous else 0
    if change >= threshold:
        return SignalType.CALL
    if change <= -threshold:
        return SignalType.PUT
    return SignalType.HOLD


def ai_signal_simulated(last_prices: list[float]) -> SignalType:
    """
    Simula saída de modelo de IA (placeholder para modelo real).
    Em produção: substituir por inferência de modelo treinado.
    """
    if len(last_prices) < 3:
        return SignalType.HOLD
    # Simulação: pequena aleatoriedade + tendência
    trend = sum(last_prices[-1] - last_prices[i] for i in range(max(0, len(last_prices) - 4), len(last_prices) - 1))
    r = random.random()
    if r < 0.4:
        return SignalType.CALL
    if r < 0.8:
        return SignalType.PUT
    return SignalType.HOLD


def get_signal(
    last_prices: list[float],
    strategy: Literal["ai", "probabilistic"] = "probabilistic",
) -> dict:
    """
    Retorna sinal para o Execution Engine.
    {"action": "CALL"|"PUT"|"HOLD", "strategy_source": "ai"|"probabilistic", "confidence": 0.0-1.0}
    """
    if strategy == "ai":
        signal = ai_signal_simulated(last_prices)
        source = "ai"
    else:
        signal = probabilistic_signal(last_prices)
        source = "probabilistic"

    if signal == SignalType.HOLD:
        return {"action": "HOLD", "strategy_source": source, "confidence": 0.0}

    return {
        "action": signal.value,
        "strategy_source": source,
        "confidence": round(random.uniform(0.5, 0.95), 2),
    }
