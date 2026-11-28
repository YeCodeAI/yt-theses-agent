from urllib.parse import parse_qs, urlparse

from youtube_transcript_api import YouTubeTranscriptApi

class YoutubeTranscribeService:
    def __init__(self):
        self.transcript = YouTubeTranscriptApi()

    def get_subtitles(self, url: str, lang: str) -> str:
        video_id = self._fetch_video_id(url)

        raw_transcript = self.transcript.fetch(video_id, [lang])

        parts: list[str] = []

        for item in raw_transcript:
            chunk = item['text'] if isinstance(item, dict) else getattr(item, 'text', '')

            cleaned = chunk.replace('\n', '').strip()

            if cleaned:
                parts.append(cleaned)
        
        return ' '.join(parts)

    def _fetch_video_id(self, url: str) -> str:
        parsed = urlparse(url)

        values = parse_qs(parsed.query).get('v')

        if not values:
            raise ValueError(f'The link is missing a parameter "v": {url}')
        return values[0]