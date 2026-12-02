"""Pydantic schemas for the KPRA RAG FastAPI backend.

Response shapes follow the S7 contract in
~/workspace/research_notes/react-fastapi-kpra-ui-research-20261130-2148/report.md
and the rules in ~/workspace/custom-skills/kpra-ui/SKILL.md:
- sources arrive before the first token on the stream;
- every computed number comes from rate_table.py, never from the LLM;
- every answer carries full citations (reference strings) and the disclaimer.
"""
from typing import Any, Optional
from pydantic import BaseModel, Field


class AskRequest(BaseModel):
    question: str = Field(..., min_length=1, max_length=2000)
    conversation_id: Optional[str] = None
    k: int = Field(5, ge=1, le=10, description="chunks to retrieve")
    include_past: Optional[bool] = None
    mode: Optional[str] = Field(None, description="tfidf | dense | blend (default tfidf)")
    filters: Optional[dict] = Field(
        None,
        description="Optional filters, e.g. {service_category: 'restaurant'}. "
                    "Currently only service_category is honoured, as an extra "
                    "retrieval keyword; anything else is ignored.")


class SourceOut(BaseModel):
    id: str
    n: int
    title: str
    document: str
    section: str
    page: int
    excerpt: str
    reference: str
    score: float


class CalculationOut(BaseModel):
    kind: str = Field(..., description="tax | late_return_penalty | late_deposit_penalty | surcharge | withholding")
    label: str = "Calculated, not AI-generated"
    headline: str = Field(..., description="the figure, human readable, e.g. 'Rs 6,000'")
    headline_pkr: Optional[float] = None
    formula: str
    inputs: dict = {}
    citation: str
    law_as_of: str
    input_tax_adjustable: Optional[bool] = None
    ambiguous: Optional[Any] = None


class AskResponse(BaseModel):
    conversation_id: str
    question: str
    answer: str
    mode: str
    sources: list[SourceOut] = []
    calculations: list[CalculationOut] = []
    rate_card: Optional[CalculationOut] = None
    conflict: Optional[str] = None
    past_year: Optional[int] = None
    disclaimer: str


class CalculateRequest(BaseModel):
    kind: str = Field("tax", description="tax | withholding | late_return | late_deposit | surcharge")
    question: Optional[str] = Field(None, description="free text; used for lookup + amount parsing when the structured fields are absent")
    service: Optional[str] = None
    amount_pkr: Optional[float] = Field(None, ge=0)
    payment_mode: Optional[str] = None
    corporate: Optional[bool] = None
    days_late: Optional[int] = Field(None, ge=0)
    months_late: Optional[float] = Field(None, ge=0)
    tax_payable: Optional[float] = Field(None, ge=0)
    tax_due: Optional[float] = Field(None, ge=0)
    fraud: bool = False
    first_miscalculation: bool = False
    service_kind: Optional[str] = None
    supplier_status: Optional[str] = None
    recipient: Optional[str] = None


class CalculateResponse(BaseModel):
    kind: str
    label: str = "Calculated, not AI-generated"
    headline: str
    headline_pkr: Optional[float] = None
    formula: str
    inputs: dict = {}
    citation: str
    law_as_of: str
    rate_pct: Optional[float] = None
    rate_basis: Optional[str] = None
    tax_pkr: Optional[float] = None
    total_pkr: Optional[float] = None
    input_tax_adjustable: Optional[bool] = None
    row: Optional[dict] = None
    ambiguous: Optional[Any] = None


class ConversationMessage(BaseModel):
    role: str
    content: str
    sources: list[SourceOut] = []
    calculations: list[CalculationOut] = []
    rate_card: Optional[CalculationOut] = None
    mode: Optional[str] = None
    created_at: str


class ConversationOut(BaseModel):
    id: str
    title: str
    created_at: str
    updated_at: str
    message_count: int


class ConversationDetail(BaseModel):
    id: str
    title: str
    created_at: str
    updated_at: str
    messages: list[ConversationMessage] = []


class ConversationCreate(BaseModel):
    title: Optional[str] = None


class ConversationRename(BaseModel):
    title: str = Field(..., min_length=1, max_length=200)


class HealthOut(BaseModel):
    status: str
    chunks: int
    rate_rows: int
    retriever: str
    groq: str
