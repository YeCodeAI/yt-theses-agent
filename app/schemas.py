from typing import List

from pydantic import BaseModel, Field

class SummaryRequest(BaseModel):
    url: str
    lang: str

class SummaryResponce(BaseModel):
    video_id: str
    summary: str
    key_points: List[str]

class LLMRepsonce(BaseModel):
    summary: str = Field(..., description='A brief summary of the entire video')
    key_points: List[str] = Field(..., description='Key points from the video')

class SubtitlesResponce(BaseModel):
    text: str