import logging
from typing import Optional, Dict, Any, List
from app.core.config import settings
import httpx

logger = logging.getLogger(__name__)

class AIService:
    def __init__(self):
        self.provider = settings.LLM_PROVIDER
        self.api_key = settings.OPENAI_API_KEY
        self.model = settings.OPENAI_MODEL

    async def analyze_business(self, business_name: str, website_content: str) -> Dict[str, Any]:
        """
        Analyzes business content to extract services, pain points, and target market.
        """
        prompt = f"""
        Analyze the following website content for a business named '{business_name}'.
        Extract the following information in JSON format:
        - services: List of main services offered.
        - target_market: Who is their ideal customer?
        - pain_points: What problems do they solve?
        - business_description: A concise 2-sentence summary of what they do.
        - tech_stack: Any visible technologies they use (CMS, e-commerce, etc.)
        
        Content:
        {website_content[:3000]}
        """
        
        if self.provider == "openai" and self.api_key:
            return await self._call_openai(prompt)
        else:
            # Mock response for local/testing
            return {
                "services": ["Consulting", "General Services"],
                "target_market": "Local businesses",
                "pain_points": ["Lack of online presence", "Manual processes"],
                "business_description": f"{business_name} is a local business providing professional services in their area.",
                "tech_stack": ["Unknown"],
                "provider": "mock"
            }

    async def generate_outreach_email(self, business_name: str, analysis: Dict[str, Any]) -> str:
        """
        Generates a personalized outreach email based on business analysis.
        """
        services = ", ".join(analysis.get("services", []))
        prompt = f"""
        Write a professional and friendly outreach email to '{business_name}'.
        They offer {services}.
        Their business description is: {analysis.get('business_description')}
        
        The goal is to offer them a free digital audit and CRM integration to help them scale.
        Keep it short, personalized, and focused on their value.
        """
        
        if self.provider == "openai" and self.api_key:
            res = await self._call_openai(prompt, is_text=True)
            return res
        else:
            return f"Subject: Helping {business_name} scale with better digital tools\n\nHi Team at {business_name},\n\nI noticed you're doing great work with {services}. We help businesses like yours optimize their operations. Would you be open to a quick chat?\n\nBest regards,\nCRM Team"

    async def _call_openai(self, prompt: str, is_text: bool = False) -> Any:
        # Simple implementation using httpx to avoid dependency issues if openai pkg is weird
        try:
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    "https://api.openai.com/v1/chat/completions",
                    headers={"Authorization": f"Bearer {self.api_key}"},
                    json={
                        "model": self.model,
                        "messages": [{"role": "user", "content": prompt}],
                        "response_format": {"type": "json_object"} if not is_text else {"type": "text"}
                    },
                    timeout=60.0
                )
                response.raise_for_status()
                data = response.json()
                content = data["choices"][0]["message"]["content"]
                
                if is_text:
                    return content
                
                import json
                return json.loads(content)
        except Exception as e:
            logger.error(f"OpenAI API error: {str(e)}")
            return {"error": str(e)}

ai_service = AIService()
