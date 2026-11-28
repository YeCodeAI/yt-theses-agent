from fastapi import APIRouter, Depends

from ..schemas import SubtitlesResponce
from ..services.youtube import YoutubeTranscribeService

router = APIRouter()

def get_youtube_transcript() -> YoutubeTranscribeService:
    return YoutubeTranscribeService()

@router.get('/health', tags=['Health'])
def health():
    return {
        'code': 200,
        'status': 'OK'
    }

@router.get('/v1/get_subtitles', response_model=SubtitlesResponce)
def get_subtitles(url: str, lang: str, service: YoutubeTranscribeService = Depends(get_youtube_transcript)):
    transcript = service.get_subtitles(url, lang)

    return SubtitlesResponce(text=str(transcript))