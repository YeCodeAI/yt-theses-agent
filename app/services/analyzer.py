from langchain_groq import ChatGroq
from langchain_core.output_parsers import PydanticOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_classic.output_parsers import OutputFixingParser

from ..config_reader import settings
from ..schemas import LLMRepsonce   

class AnalyzerLLMService:
    def __init__(self):
        self.chat = ChatGroq(
            model=settings.GROQ_MODEL,
            api_key=settings.GROQ_API_KEY.get_secret_value(),
            temperature=0.2
        )

        base_parser = PydanticOutputParser(pydantic_object=LLMRepsonce)
        self._parser = OutputFixingParser.from_llm(
            llm=self.chat,
            parser=base_parser
        )


    def analyze(self, transcript) -> LLMRepsonce:
        chain = self._get_prompts() | self.chat | self._parser

        return chain.invoke({'transcript': transcript})


    def _get_prompts(self) -> ChatPromptTemplate:
        system_prompt = (
            'You are a content analyst. Your task is to analyze the subtitles of a YouTube video'
            'and return the result strictly in the specified format.\n'
            'Write only what is relevant, avoiding filler and speculation; base your response solely on the text of the subtitles.\n'
            'Respond in the same language as the subtitles.\n\n'
        )
        human_prompt = 'Here are the subtitles for the video:\n\n{transcript}'

        return ChatPromptTemplate.from_messages(
            [
                ('system', system_prompt),
                ('human', human_prompt)
            ]
        )