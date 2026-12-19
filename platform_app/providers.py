import base64
import json
import mimetypes

import httpx

from .config import LLM_API_KEY, LLM_MODEL, LLM_PROVIDER


class ProviderError(RuntimeError):
    pass


def configured():
    return bool(LLM_API_KEY)


def model_name():
    if LLM_MODEL:
        return LLM_MODEL
    if LLM_PROVIDER == "openai":
        return "gpt-4o-mini"
    if LLM_PROVIDER == "groq":
        return "meta-llama/llama-4-scout-17b-16e-instruct"
    return "gemini-2.5-flash"


def _openai_messages(system_prompt, history, user_text, image_bytes, image_type):
    messages = [{"role": "system", "content": system_prompt}]
    for item in history:
        if item["role"] in {"user", "assistant"}:
            messages.append({"role": item["role"], "content": item["content"]})

    content = [{"type": "text", "text": user_text}]
    if image_bytes:
        mime_type = image_type or mimetypes.guess_type("upload.png")[0]
        encoded = base64.b64encode(image_bytes).decode("ascii")
        content.append(
            {
                "type": "image_url",
                "image_url": {"url": f"data:{mime_type};base64,{encoded}"},
            }
        )
    messages.append({"role": "user", "content": content})
    return messages


def _gemini_contents(history, user_text, image_bytes, image_type):
    contents = []
    for item in history:
        role = "model" if item["role"] == "assistant" else "user"
        contents.append(
            {"role": role, "parts": [{"text": item["content"]}]}
        )

    parts = [{"text": user_text}]
    if image_bytes:
        mime_type = image_type or "image/png"
        parts.append(
            {
                "inlineData": {
                    "mimeType": mime_type,
                    "data": base64.b64encode(image_bytes).decode("ascii"),
                }
            }
        )
    contents.append({"role": "user", "parts": parts})
    return contents


async def stream_response(system_prompt, history, user_text, image_bytes=None, image_type=None):
    if not LLM_API_KEY:
        raise ProviderError(
            "LLM provider is not configured. Set LLM_API_KEY in the deployment environment."
        )

    timeout = httpx.Timeout(connect=15.0, read=90.0, write=30.0, pool=15.0)
    async with httpx.AsyncClient(timeout=timeout) as client:
        if LLM_PROVIDER in {"openai", "groq"}:
            url = (
                "https://api.groq.com/openai/v1/chat/completions"
                if LLM_PROVIDER == "groq"
                else "https://api.openai.com/v1/chat/completions"
            )
            headers = {"Authorization": f"Bearer {LLM_API_KEY}"}
            payload = {
                "model": model_name(),
                "stream": True,
                "temperature": 0.2,
                "messages": _openai_messages(
                    system_prompt,
                    history,
                    user_text,
                    image_bytes,
                    image_type,
                ),
            }
            async with client.stream(
                "POST",
                url,
                headers=headers,
                json=payload,
            ) as response:
                if response.status_code >= 400:
                    detail = (await response.aread()).decode("utf-8", "replace")
                    raise ProviderError(
                        f"{LLM_PROVIDER.title()} request failed "
                        f"({response.status_code}): {detail[:500]}"
                    )
                async for line in response.aiter_lines():
                    if not line.startswith("data: "):
                        continue
                    data = line[6:]
                    if data == "[DONE]":
                        break
                    try:
                        chunk = json.loads(data)
                        text = chunk["choices"][0]["delta"].get("content")
                    except (ValueError, KeyError, IndexError, TypeError):
                        continue
                    if text:
                        yield text
            return

        url = (
            "https://generativelanguage.googleapis.com/v1beta/models/"
            f"{model_name()}:streamGenerateContent?alt=sse"
        )
        headers = {"x-goog-api-key": LLM_API_KEY}
        payload = {
            "systemInstruction": {"parts": [{"text": system_prompt}]},
            "contents": _gemini_contents(
                history,
                user_text,
                image_bytes,
                image_type,
            ),
            "generationConfig": {"temperature": 0.2},
        }
        async with client.stream(
            "POST",
            url,
            headers=headers,
            json=payload,
        ) as response:
            if response.status_code >= 400:
                detail = (await response.aread()).decode("utf-8", "replace")
                raise ProviderError(
                    f"Gemini request failed ({response.status_code}): {detail[:500]}"
                )
            async for line in response.aiter_lines():
                if not line.startswith("data: "):
                    continue
                try:
                    chunk = json.loads(line[6:])
                    texts = chunk["candidates"][0]["content"]["parts"]
                except (ValueError, KeyError, IndexError, TypeError):
                    continue
                for part in texts:
                    if part.get("text"):
                        yield part["text"]
