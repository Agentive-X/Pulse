from fastapi import FastAPI, HTTPException

from .analysis import (
    LIMITATIONS,
    SUPPORTED_QUESTIONS,
    UnsupportedQuestionError,
    analyze_question,
    dataset_overview,
)
from .schemas import AnalysisRequest, AnalysisResponse, DatasetOverview

app = FastAPI(
    title="Pulse Synthetic Analytics API",
    version="0.1.0",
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
