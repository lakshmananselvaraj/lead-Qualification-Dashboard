import json
from typing import Dict, Any
from app.core.config import settings
from app.core.logger import logger


class LLMService:
    def __init__(self):
        self.provider = settings.LLM_PROVIDER.lower()
        self.temperature = settings.LLM_TEMPERATURE
        self.max_tokens = settings.LLM_MAX_TOKENS
        
        if self.provider == "gemini":
            import google.generativeai as genai
            genai.configure(api_key=settings.GEMINI_API_KEY)
            self.model = genai.GenerativeModel(
                model_name=settings.GEMINI_MODEL,
                generation_config={
                    "temperature": self.temperature,
                    "max_output_tokens": self.max_tokens,
                }
            )
            self.client = None
        else:  # openai
            from openai import AsyncOpenAI
            self.client = AsyncOpenAI(api_key=settings.OPENAI_API_KEY)
            self.model_name = settings.OPENAI_MODEL

    async def analyze(self, prompt: str) -> Dict[str, Any]:
        try:
            logger.info(f"Sending request to {self.provider.upper()} for lead analysis")
            
            system_prompt = "You are an expert lead qualification analyst for a construction management SaaS platform. Analyze leads and extract structured information. Always respond with valid JSON."
            
            if self.provider == "gemini":
                full_prompt = f"{system_prompt}\n\n{prompt}\n\nRespond with ONLY a valid JSON object."
                response = await self.model.generate_content_async(full_prompt)
                content = response.text
                
                # Clean Gemini response if needed
                if content.startswith("```json"):
                    content = content.replace("```json", "").replace("```", "").strip()
                elif content.startswith("```"):
                    content = content.replace("```", "").strip()
                
                result = json.loads(content)
            else:  # openai
                response = await self.client.chat.completions.create(
                    model=self.model_name,
                    messages=[
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": prompt}
                    ],
                    temperature=self.temperature,
                    max_tokens=self.max_tokens,
                    response_format={"type": "json_object"}
                )
                content = response.choices[0].message.content
                result = json.loads(content)
            
            logger.info("LLM analysis completed successfully")
            return result
            
        except json.JSONDecodeError as e:
            logger.error(f"JSON decode error in LLM response: {str(e)}")
            return {
                "intent": "unknown",
                "urgency": "low",
                "buying_signals": [],
                "extracted_info": {}
            }
        except Exception as e:
            logger.error(f"Error in LLM analysis: {str(e)}")
            return {
                "intent": "unknown",
                "urgency": "low",
                "buying_signals": [],
                "extracted_info": {}
            }

    async def extract_entities(self, text: str) -> Dict[str, Any]:
        try:
            prompt = f"""
Extract the following information from this text:
- Company name
- Role/title
- Company type (builder, infrastructure, residential, commercial, etc.)
- Project size (small, medium, large, enterprise)
- Timeline/urgency
- Number of active projects (if mentioned)

Text: {text}

Return a JSON object with extracted fields. Use null for missing information.
"""
            
            system_prompt = "You are an entity extraction system. Extract structured information and return valid JSON."
            
            if self.provider == "gemini":
                full_prompt = f"{system_prompt}\n\n{prompt}\n\nRespond with ONLY a valid JSON object."
                response = await self.model.generate_content_async(full_prompt)
                content = response.text
                
                # Clean Gemini response
                if content.startswith("```json"):
                    content = content.replace("```json", "").replace("```", "").strip()
                elif content.startswith("```"):
                    content = content.replace("```", "").strip()
                
                result = json.loads(content)
            else:  # openai
                response = await self.client.chat.completions.create(
                    model=self.model_name,
                    messages=[
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": prompt}
                    ],
                    temperature=0.1,
                    max_tokens=500,
                    response_format={"type": "json_object"}
                )
                content = response.choices[0].message.content
                result = json.loads(content)
            
            return result
            
        except Exception as e:
            logger.error(f"Error extracting entities: {str(e)}")
            return {}

    async def analyze_email_intent(self, email_subject: str, email_body: str, sender_info: Dict[str, Any] = None) -> Dict[str, Any]:
        """
        Analyze email for detailed intent metrics with confidence scoring
        """
        try:
            if not settings.LLM_ENABLED:
                logger.warning("LLM is disabled, returning default intent analysis")
                return self._get_default_intent_analysis()
            
            sender_context = ""
            if sender_info:
                sender_context = f"\nSender Name: {sender_info.get('name')}\nSender Email: {sender_info.get('email')}\n"
            
            prompt = f"""
Analyze this email for lead qualification in a construction management SaaS context.

{sender_context}
Subject: {email_subject}

Body:
{email_body}

Provide a detailed analysis with the following metrics:

1. buying_intent: Score 0-100 indicating likelihood of purchase
2. urgency: "critical" (needs solution now), "high" (within 1 month), "medium" (1-3 months), "low" (3+ months), or "none"
3. project_scale: "enterprise" (large multi-site), "large" (multiple projects), "medium" (single significant project), "small" (pilot/single team), or "unknown"
4. decision_maker: true/false if sender appears to be in decision-making role
5. confidence_score: 0-100 score for confidence in this analysis
6. key_signals: Array of specific phrases/indicators found
7. recommended_action: "immediate_contact", "schedule_demo", "send_info", "nurture", or "monitor"

Return ONLY valid JSON with these exact keys.
"""
            
            system_prompt = "You are an expert email intent analyzer for B2B SaaS sales. Provide precise, data-driven analysis. Always return valid JSON."
            
            if self.provider == "gemini":
                full_prompt = f"{system_prompt}\n\n{prompt}\n\nRespond with ONLY a valid JSON object."
                response = await self.model.generate_content_async(full_prompt)
                content = response.text
                
                # Clean Gemini response
                if content.startswith("```json"):
                    content = content.replace("```json", "").replace("```", "").strip()
                elif content.startswith("```"):
                    content = content.replace("```", "").strip()
                
                result = json.loads(content)
            else:  # openai
                response = await self.client.chat.completions.create(
                    model=self.model_name,
                    messages=[
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": prompt}
                    ],
                    temperature=0.2,
                    max_tokens=800,
                    response_format={"type": "json_object"}
                )
                content = response.choices[0].message.content
                result = json.loads(content)
            
            # Validate and normalize response
            analysis = {
                "buying_intent": max(0, min(100, result.get("buying_intent", 50))),
                "urgency": result.get("urgency", "medium").lower(),
                "project_scale": result.get("project_scale", "unknown").lower(),
                "decision_maker": bool(result.get("decision_maker", False)),
                "confidence_score": max(0, min(100, result.get("confidence_score", 70))),
                "key_signals": result.get("key_signals", []),
                "recommended_action": result.get("recommended_action", "nurture").lower()
            }
            
            logger.info(f"Email intent analysis completed - confidence: {analysis['confidence_score']}%")
            return analysis
            
        except json.JSONDecodeError as e:
            logger.error(f"JSON decode error in email intent analysis: {str(e)}")
            return self._get_default_intent_analysis()
        except Exception as e:
            logger.error(f"Error analyzing email intent: {str(e)}")
            return self._get_default_intent_analysis()

    def _get_default_intent_analysis(self) -> Dict[str, Any]:
        """
        Fallback intent analysis when LLM fails or is disabled
        """
        return {
            "buying_intent": 50,
            "urgency": "medium",
            "project_scale": "unknown",
            "decision_maker": False,
            "confidence_score": 30,
            "key_signals": [],
            "recommended_action": "nurture"
        }

