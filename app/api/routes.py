from fastapi import APIRouter, Depends, Query, HTTPException, status

from ..schemas import SubtitlesResponse, SummaryResponse
from ..services.youtube import *
from ..services.analyzer import *

router = APIRouter()

def get_youtube_transcript() -> YoutubeTranscribeService:
    return YoutubeTranscribeService()

def get_analyzer_service() -> AnalyzerLLMService:
    return AnalyzerLLMService()

@router.get('/health', tags=['Health'])
def health():
    return {"code": 200, "status": "OK"}

@router.get('/v1/get_subtitles', response_model=SubtitlesResponse, tags=['Youtube'])
def get_subtitles(
    url: str = Query(..., min_length=5, description='Link to YouTube video'),
    lang_subtitles: str = Query(..., description='Subtitle language code'),
    service: YoutubeTranscribeService = Depends(get_youtube_transcript)
):  
    try:
        transcript = service.get_subtitles(url, lang_subtitles)
        return SubtitlesResponse(text=transcript)
    except InvalidYoutubeUrlError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    except SubtitlesUnavailableError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))

@router.get('/v1/analyz', response_model=SummaryResponse, tags=['Youtube'])
def analyz(
    url: str = Query(..., min_length=5, description='Link to YouTube video'),
    lang_subtitles: str = Query(..., description='Subtitle language code'),
    lang_response: str = Query(..., description='Language of response'),
    youtube_service: YoutubeTranscribeService = Depends(get_youtube_transcript),
    llm_service: AnalyzerLLMService = Depends(get_analyzer_service)
):
    try:
        transcript = youtube_service.get_subtitles(url, lang_subtitles)
        video_id = youtube_service._fetch_video_id(url)

    except InvalidYoutubeUrlError as e:
      raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    
    except SubtitlesUnavailableError as e:
      raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))

    try:
      result = llm_service.analyze(transcript, lang_response)

    except EmptyTranscriptError as e:
      raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    
    except TranscriptParseError:
      raise HTTPException(
          status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
          detail='Model returned data in an invalid format'
        )
    
    except LLMProviderError:
      raise HTTPException(
          status_code=status.HTTP_502_BAD_GATEWAY,
          detail='Failed to analyze subtitles with LLM',
        )

    return SummaryResponse(
        video_id=video_id,
        summary=result.summary,
        key_points=result.key_points
    )