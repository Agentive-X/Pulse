from datetime import datetime
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, field_validator


class AnalysisRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    question: str = Field(min_length=8, max_length=300)

    @field_validator("question")
    @classmethod
    def normalize_question(cls, value: str) -> str:
        question = value.strip()
        if len(question) < 8:
            raise ValueError("Ask a question using at least 8 non-whitespace characters.")
        return question


class ChartPoint(BaseModel):
    label: str
    value: float


class DatasetOverview(BaseModel):
    dataset_id: str
    label: str
    synthetic: bool
    record_count: int
    product_count: int
    period_start: str
    period_end: str
    missing_value_rows: int
    invalid_rows: int
    duplicate_keys: int


class AnalysisResponse(BaseModel):
    analysis_id: UUID
    generated_at: datetime
    question: str
    title: str
    answer: str
    metric_label: str
    metric_value: str
    chart_type: Literal["line", "bar", "none"]
    chart_unit: Literal["usd", "percent"]
    series: list[ChartPoint]
    rows_considered: int
    query_preview: str
    notes: list[str]
    limitations: list[str]
