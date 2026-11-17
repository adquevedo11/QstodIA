from __future__ import annotations

import os
from dotenv import load_dotenv

load_dotenv()


class Settings:
    defectdojo_base_url: str = os.getenv("DEFECTDOJO_BASE_URL", "http://localhost:8080")
    defectdojo_api_token: str = os.getenv("DEFECTDOJO_API_TOKEN", "")
    openai_api_key: str = os.getenv("OPENAI_API_KEY", "")
    groq_api_key: str = os.getenv("GROQ_API_KEY", "")
    llm_enabled: bool = os.getenv("LLM_ENABLED", "false").lower() == "true"
    llm_provider: str = os.getenv("LLM_PROVIDER", "groq")
    llm_model: str = os.getenv("LLM_MODEL", "llama3-70b-8192")

    def __init__(self):
        self._load_from_qustodia()

    def _load_from_qustodia(self):
        """Lee la config LLM activa desde QustodIA. Tiene prioridad sobre env vars."""
        if not self.defectdojo_base_url or not self.defectdojo_api_token:
            return
        try:
            import requests as _req
            resp = _req.get(
                f"{self.defectdojo_base_url}/api/v2/llm-config/active/",
                headers={"Authorization": f"Token {self.defectdojo_api_token}"},
                timeout=5,
            )
            if resp.status_code == 200:
                data = resp.json()
                self.llm_provider = data.get("provider", self.llm_provider)
                self.llm_model = data.get("model_name", self.llm_model)
                if data.get("api_key"):
                    self.openai_api_key = data["api_key"]
                if data.get("base_url"):
                    self.llm_base_url = data["base_url"]
                if data.get("api_version"):
                    self.llm_api_version = data["api_version"]
                self.llm_enabled = True
                print(f"[LLM] Config cargada desde QustodIA: {self.llm_provider} / {self.llm_model}")
        except Exception as e:
            print(f"[LLM] No se pudo cargar config desde QustodIA, usando env vars. ({e})")


settings = Settings()
