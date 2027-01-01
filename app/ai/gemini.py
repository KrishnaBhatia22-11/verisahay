"""The only file that talks to Google. It uses google-genai: https://googleapis.github.io/python-genai/

It uses generate_content and not the newer Interactions API, because that one stores every request by default:
https://ai.google.dev/gemini-api/docs/interactions

First used with a real key on 1 January 2027. The scores are in docs/AI_SCORES.md.
"""

import logging
from typing import Any

from google import genai
from google.genai import errors, types

from app.ai import prompt
from app.ai.answer import SCHEMA
from app.ai.reader import ReadError

ADDRESS = "https://generativelanguage.googleapis.com/"
# The packages below the reader have their own logs. They could show an address, a header or a part of an answer.
_NOISY = ("google_genai", "google", "httpx2", "httpx", "httpcore2", "httpcore", "urllib3")


def _silence() -> None:
    """Nothing from these packages is logged, also not from parts of them that are loaded later."""
    for name in [*logging.root.manager.loggerDict, *_NOISY]:
        if name.split(".")[0] in _NOISY:
            log = logging.getLogger(name)
            log.setLevel(logging.CRITICAL + 1 if name in _NOISY else logging.NOTSET)
            log.propagate = name not in _NOISY


def _options(seconds: float, http_client: Any = None) -> types.HttpOptions:
    return types.HttpOptions(
        base_url=ADDRESS,  # fixed, so that no environment variable can send messages to another address
        api_version="v1",
        timeout=int(seconds * 1000),  # milliseconds
        retry_options=types.HttpRetryOptions(attempts=1),  # the default is 5
        # Without this line the package asks the server for our short limit. We stop waiting on our own.
        headers={"X-Server-Timeout": "10"},
        httpx_client=http_client,
    )


class GeminiReader:
    def __init__(self, key: str, model: str, seconds: float, http_client: Any = None) -> None:
        """http_client is only for tests, which put a fake server there."""
        # vertexai=False: no environment variable can switch to the paid cloud service.
        self._client = genai.Client(api_key=key, vertexai=False, http_options=_options(seconds, http_client))
        self._model = model
        self._prompt = prompt.load()
        self.name = f"prompt={prompt.VERSION} model={model}"
        _silence()

    def read(self, message: str) -> str:
        request = prompt.build(message, self._prompt)
        code = ""
        try:
            response = self._client.models.generate_content(
                model=self._model,
                contents=request.data,
                config=types.GenerateContentConfig(
                    system_instruction=request.rules,
                    response_mime_type="application/json",
                    response_json_schema=SCHEMA,
                    candidate_count=1,
                    store=False,  # no log in our Google project, whatever is set there. The terms still count
                    max_output_tokens=1_000,
                    automatic_function_calling=types.AutomaticFunctionCallingConfig(disable=True),
                ),
            )
            code = _problem(response)
            text = "" if code else response.text
        except errors.APIError as error:
            code = "rate_limited" if error.code == 429 else "provider_down" if (error.code or 0) >= 500 else "error"
        except Exception as error:
            code = "timeout" if "timeout" in type(error).__name__.lower() else "error"
        if code or not text:
            # Outside the except block, so that the error of the package, with its text, is not chained to ours.
            raise ReadError(code or "no_answer")
        return text


def _problem(response: types.GenerateContentResponse) -> str:
    """A code if Google blocked the message or did not finish the answer."""
    if response.prompt_feedback and response.prompt_feedback.block_reason:
        return "blocked"
    if not response.candidates:
        return "no_answer"
    reason = response.candidates[0].finish_reason
    if reason in (None, types.FinishReason.STOP):
        return ""
    unfinished = (types.FinishReason.MAX_TOKENS, types.FinishReason.OTHER, types.FinishReason.LANGUAGE)
    return "no_answer" if reason in unfinished else "blocked"
