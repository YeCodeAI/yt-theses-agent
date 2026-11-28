from urllib.parse import parse_qs, urlparse

from youtube_transcript_api import YouTubeTranscriptApi
from youtube_transcript_api._errors import YouTubeTranscriptApiException

class SubtitleServiceError(Exception):
  """A fundamental error in the subtitle service."""

class InvalidYoutubeUrlError(SubtitleServiceError, ValueError):
  """Invalid link or failed to extract video ID."""

class SubtitlesUnavailableError(SubtitleServiceError):
  """Subtitles are unavailable or empty."""

class YoutubeTranscribeService:
    def __init__(self):
        self.transcript = YouTubeTranscriptApi()

    def get_subtitles(self, url: str, lang: str) -> str:
        video_id = self._fetch_video_id(url)

        try:
            raw_transcript = self.transcript.fetch(video_id, [lang])
        except YoutubeTranscribeService:
           raise SubtitlesUnavailableError(f'Could not fetch subtitles for video "{video_id}" and lang "{lang}"')

        parts: list[str] = []

        for item in raw_transcript:
            chunk = item['text'] if isinstance(item, dict) else getattr(item, 'text', '')

            cleaned = chunk.replace('\n', '').strip()

            if cleaned:
                parts.append(cleaned)
        
        result = ' '.join(parts)

        if not result.strip():
           raise SubtitlesUnavailableError(f'Subtitles are empty for video "{video_id}" and lang "{lang}"')

        return result

    def _fetch_video_id(self, url: str) -> str:
        parsed = urlparse(url)

        values = parse_qs(parsed.query).get('v')

        if not values:
            raise InvalidYoutubeUrlError(f'The link is missing a parameter "v": {url}')
        return values[0]