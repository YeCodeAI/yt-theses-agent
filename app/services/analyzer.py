from langchain_groq import ChatGroq
from langchain_core.output_parsers import PydanticOutputParser
from langchain_core.exceptions import OutputParserException
from langchain_core.prompts import ChatPromptTemplate
from langchain_classic.output_parsers import OutputFixingParser

from pydantic import ValidationError

from ..config_reader import settings
from ..schemas import LLMRepsonse  

class AnalyzerServiceError(Exception):
  """Fundamental error in the analysis service."""

class EmptyTranscriptError(AnalyzerServiceError, ValueError):
  """Empty subtitle text provided."""

class TranscriptParseError(AnalyzerServiceError):
  """Failed to parse the LLM response into the target schema."""

class LLMProviderError(AnalyzerServiceError):
  """Error while accessing the LLM provider (Groq)."""

class AnalyzerLLMService:
    def __init__(self):
        self.chat = ChatGroq(
            model=settings.GROQ_MODEL,
            api_key=settings.GROQ_API_KEY.get_secret_value(),
            temperature=0.2
        )

        base_parser = PydanticOutputParser(pydantic_object=LLMRepsonse)
        self._parser = OutputFixingParser.from_llm(
            llm=self.chat,
            parser=base_parser
        )


    def analyze(self, transcript: str, lang_response: str) -> LLMRepsonse:
        if not transcript or not transcript.strip():
            raise EmptyTranscriptError('Transcript text is empty')

        chain = self._get_prompts() | self.chat | self._parser

        try:
            return chain.invoke({'transcript': transcript, 'lang': lang_response})
        except (OutputParserException, ValidationError) as exc:
            raise TranscriptParseError('Failed to parse LLM response into expected schema')
        except Exception as exc:
            raise LLMProviderError(f'LLM request failed while analyzing transcript: {exc}') 


    def _get_prompts(self) -> ChatPromptTemplate:
        system_prompt = (
            'You are a content analyst. Your task is to analyze the subtitles of a'
            ' YouTube video\n'
            'and return the result strictly in the specified format.\n'
            'Write only what is relevant, avoiding filler and speculation; base your'
            ' response solely on the text of the subtitles.\n'
            'Do not guess facts that are not present in the subtitles (such as the'
            ' game/discipline or tournament details if they are unclear from the'
            ' text).\n'
            'Target response language: {lang}.\n'
            'Write the entire response (summary and key_points) strictly in the'
            ' target response language ({lang}), regardless of the language of the'
            ' subtitles.\n\n'
        )
        human_prompt = (
            'Target language: {lang}\n'
            'Here are the subtitles for the video:\n\n{transcript}'
        )

        return ChatPromptTemplate.from_messages([
            ('system', system_prompt),
            ('human', human_prompt),
        ])