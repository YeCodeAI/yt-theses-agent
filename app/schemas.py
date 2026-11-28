from typing import List

from pydantic import BaseModel, Field

class SummaryResponse(BaseModel):
    video_id: str
    summary: str
    key_points: List[str]

class LLMRepsonse(BaseModel):
    summary: str = Field(..., description='A brief summary of the entire video')
    key_points: List[str] = Field(..., description='Key points from the video')

class SubtitlesResponse(BaseModel):
    text: str