from services.llm import ask_llm, LLMUnavailableError
import pytest



class BadJsonResponse:
    def __init__(self, status_code: int):
        self.status_code = status_code
    def json(self):
        raise ValueError("Error")

class FakeResponse:
    def __init__(self, status_code: int, data = None):
        self.status_code = status_code
        self.data = data

    def json(self):
        return self.data


async def test_ask_llm_bad_json_raises(monkeypatch):
    async def replace_post(self, *args, **kwargs):
        return BadJsonResponse(status_code=200)
    async def fake_sleep(second: int):
        pass

    monkeypatch.setattr("httpx.AsyncClient.post", replace_post)
    monkeypatch.setattr("asyncio.sleep", fake_sleep)
    with pytest.raises(LLMUnavailableError):
        await ask_llm([
            {"role":"user","content":"Привет"}
        ])


async def test_ask_llm_server_error_raises(monkeypatch):
    async def replace_post(self, *args, **kwargs):
        return FakeResponse(status_code=502)
    async def fake_sleep(second: int):
        pass

    monkeypatch.setattr("httpx.AsyncClient.post", replace_post)
    monkeypatch.setattr("asyncio.sleep", fake_sleep)
    with pytest.raises(LLMUnavailableError):
        await ask_llm([
            {"role":"user","content":"Привет"}
        ])


async def test_ask_llm_returns_text(monkeypatch):
    async def replace_post(self, *args, **kwargs):
        return FakeResponse(status_code=200,data={"choices": [{"message": {"content": "Привет!"}}]})
    async def fake_sleep(second: int):
        pass
    monkeypatch.setattr("httpx.AsyncClient.post", replace_post)
    monkeypatch.setattr("asyncio.sleep", fake_sleep)
    result = await ask_llm([
        {"role":"user", "content":"Привет!"}
    ])
    assert result == "Привет!"


async def test_ask_llm_empty_choices_raises(monkeypatch):
    async def replace_post(self, *args, **kwargs):
        return FakeResponse(status_code=200, data={"choices": []})
    async def fake_sleep(second: int):
        pass
    monkeypatch.setattr("httpx.AsyncClient.post", replace_post)
    monkeypatch.setattr("asyncio.sleep", fake_sleep)
    with pytest.raises(LLMUnavailableError):
        await ask_llm([
                {"role":"user","content":"Привет"}
            ])
    
async def test_ask_llm_empty_content_raises(monkeypatch):
    async def replace_post(self, *args, **kwargs):
        return FakeResponse(status_code=200, data={"choices": [{"message": {"content": ""}}]})
    async def fake_sleep(second: int):
            pass
    monkeypatch.setattr("httpx.AsyncClient.post", replace_post)
    monkeypatch.setattr("asyncio.sleep", fake_sleep)
    with pytest.raises(LLMUnavailableError):
        await ask_llm([
                {"role":"user","content":"Привет"}
            ])
