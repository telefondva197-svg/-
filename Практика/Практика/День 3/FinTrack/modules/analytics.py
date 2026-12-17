# modules/analytics.py
from typing import List, Dict
from models import Transaction


def calculate_totals(transactions: List[Transaction]) -> Dict[str, float]:
    """Возвращает словарь с ключами 'income', 'expense', 'balance'."""
    income = 0.0
    expense = 0.0
    for tx in transactions:
        if tx.tx_type == "income":
            income += tx.amount
        elif tx.tx_type == "expense":
            expense += tx.amount
    return {
        "income": income,
        "expense": expense,
        "balance": income - expense,
    }


def expenses_by_category(transactions: List[Transaction]) -> Dict[str, float]:
    summary: Dict[str, float] = {}
    for tx in transactions:
        if tx.tx_type == "expense":
            summary[tx.category] = summary.get(tx.category, 0.0) + tx.amount
    return summary