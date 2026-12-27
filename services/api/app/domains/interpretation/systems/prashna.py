"""Praśna reads the moment a question is asked. There is no question flow or cleared source yet."""
from app.domains.interpretation.systems.base import Request, SystemReading, abstain


def read(request: Request) -> SystemReading:
    return SystemReading(abstain("no_question"))
