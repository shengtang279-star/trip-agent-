from langchain_openai import ChatOpenAI

from app.core.settings import get_settings


settings = get_settings()


class LLM:
    def __init__(self):
        self.api_key = settings.require_llm_api_key()
        self.model_name = settings.llm_model_name
        self.base_url = settings.llm_base_url_or_none
        self.timeout = settings.llm_timeout_seconds
        self.max_retries = settings.llm_max_retries

        # Keep provider creation in one place so later model/provider changes do
        # not require touching every feature that consumes an LLM client.
        self.model = ChatOpenAI(
            model=self.model_name,
            api_key=self.api_key,
            base_url=self.base_url,
            temperature=0.7,
            timeout=self.timeout,
            max_retries=self.max_retries,
        )


def get_llm():
    llm: LLM = LLM()
    return llm.model
