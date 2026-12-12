from fastapi import FastAPI, HTTPException

from .analysis import (
    LIMITATIONS,
    SUPPORTED_QUESTIONS,
    UnsupportedQuestionError,
    analyze_question,
    dataset_overview,
)
from .query import QueryRejected, QueryRequest, QueryResult, run_query
from .drivers import (
    AnomalyReport,
    ChangeBreakdown,
    ChangeBreakdownRequest,
    Metric,
    UnknownMonthError,
    change_breakdown,
    find_anomalies,
)
from .schemas import AnalysisRequest, AnalysisResponse, DatasetOverview

app = FastAPI(
    title="Pulse Synthetic Analytics API",
    version="0.2.0",
    description="Local-only analytics over a deterministic synthetic dataset.",
)


@app.get("/api/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/api/dataset", response_model=DatasetOverview)
def get_dataset() -> DatasetOverview:
    return dataset_overview()


@app.post("/api/analyze", response_model=AnalysisResponse)
def analyze(request: AnalysisRequest) -> AnalysisResponse:
    try:
        return analyze_question(request.question)
    except UnsupportedQuestionError as error:
        raise HTTPException(
            status_code=422,
            detail={
                "message": str(error),
                "supported_questions": SUPPORTED_QUESTIONS,
                "limitations": LIMITATIONS,
            },
        ) from error


@app.post("/api/change-breakdown", response_model=ChangeBreakdown)
def create_change_breakdown(request: ChangeBreakdownRequest) -> ChangeBreakdown:
    try:
        return change_breakdown(request)
    except UnknownMonthError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc


@app.get("/api/anomalies", response_model=AnomalyReport)
def get_anomalies(metric: Metric = "revenue") -> AnomalyReport:
    return find_anomalies(metric)


@app.post("/api/query", response_model=QueryResult)
def query_csv(request: QueryRequest) -> QueryResult:
    try:
        return run_query(request)
    except QueryRejected as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
