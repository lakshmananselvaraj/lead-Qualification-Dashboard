from typing import Dict, Any, Optional
from app.services.llm_service import LLMService
from app.utils.text_utils import clean_text, extract_keywords
from app.core.logger import logger


class EmailParser:
    def __init__(self):
        self.llm_service = LLMService()

    async def parse_email(
        self, 
        sender_email: str, 
        sender_name: Optional[str],
        subject: str, 
        body: str
    ) -> Dict[str, Any]:
        try:
            logger.info(f"Parsing email from {sender_email}")
            
            cleaned_body = clean_text(body)
            full_text = f"Subject: {subject}\n\n{cleaned_body}"
            
            extracted = await self.llm_service.extract_entities(full_text)
            
            keywords = extract_keywords(full_text)
            
            result = {
                "name": sender_name or self._extract_name_from_email(sender_email),
                "company": extracted.get("company"),
                "role": extracted.get("role"),
                "company_type": extracted.get("company_type"),
                "project_size": extracted.get("project_size"),
                "active_projects": self._parse_active_projects(extracted.get("active_projects")),
                "timeline": extracted.get("timeline"),
                "keywords": keywords,
            }
            
            logger.info(f"Email parsing completed for {sender_email}")
            return result
            
        except Exception as e:
            logger.error(f"Error parsing email: {str(e)}")
            return {
                "name": sender_name or self._extract_name_from_email(sender_email),
                "company": None,
                "role": None,
                "company_type": None,
                "project_size": None,
                "active_projects": None,
                "timeline": None,
                "keywords": [],
            }

    def _extract_name_from_email(self, email: str) -> str:
        try:
            local_part = email.split("@")[0]
            name_parts = local_part.replace(".", " ").replace("_", " ").split()
            return " ".join(part.capitalize() for part in name_parts)
        except Exception:
            return email

    def _parse_active_projects(self, projects: Any) -> Optional[int]:
        try:
            if projects is None:
                return None
            if isinstance(projects, int):
                return projects
            if isinstance(projects, str):
                import re
                match = re.search(r'\d+', projects)
                if match:
                    return int(match.group())
            return None
        except Exception:
            return None

