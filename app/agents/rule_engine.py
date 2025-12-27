from typing import List, Dict, Any
from app.db.models import Lead
from app.core.logger import logger


class Rule:
    def __init__(self, name: str, condition: callable, action: Dict[str, Any]):
        self.name = name
        self.condition = condition
        self.action = action

    def applies(self, lead: Lead) -> bool:
        try:
            return self.condition(lead)
        except Exception as e:
            logger.error(f"Error evaluating rule {self.name}: {str(e)}")
            return False


class RuleEngine:
    def __init__(self):
        self.rules = self._initialize_rules()

    def _initialize_rules(self) -> List[Rule]:
        rules = [
            Rule(
                name="hot_lead_immediate_notification",
                condition=lambda lead: lead.status == "hot",
                action={
                    "event_type": "hot_lead_notification",
                    "priority": "high",
                    "notification_channels": ["email", "slack"],
                }
            ),
            Rule(
                name="enterprise_lead_escalation",
                condition=lambda lead: lead.project_size and "enterprise" in lead.project_size.lower(),
                action={
                    "event_type": "enterprise_lead_escalation",
                    "priority": "high",
                    "assign_to": "sales_director",
                }
            ),
            Rule(
                name="owner_ceo_priority",
                condition=lambda lead: lead.role and any(
                    role in lead.role.lower() for role in ["owner", "ceo", "founder"]
                ),
                action={
                    "event_type": "executive_lead",
                    "priority": "high",
                    "assign_to": "senior_sales",
                }
            ),
            Rule(
                name="immediate_timeline_alert",
                condition=lambda lead: lead.timeline and "immediate" in lead.timeline.lower(),
                action={
                    "event_type": "urgent_timeline_alert",
                    "priority": "critical",
                    "response_time": "1_hour",
                }
            ),
            Rule(
                name="warm_lead_followup",
                condition=lambda lead: lead.status == "warm",
                action={
                    "event_type": "warm_lead_followup",
                    "priority": "medium",
                    "followup_schedule": "24_hours",
                }
            ),
            Rule(
                name="cold_lead_nurture",
                condition=lambda lead: lead.status == "cold",
                action={
                    "event_type": "cold_lead_nurture",
                    "priority": "low",
                    "add_to_campaign": "nurture_sequence",
                }
            ),
            Rule(
                name="multiple_projects_attention",
                condition=lambda lead: lead.active_projects and lead.active_projects >= 5,
                action={
                    "event_type": "high_volume_lead",
                    "priority": "high",
                    "assign_to": "enterprise_team",
                }
            ),
        ]
        return rules

    def get_applicable_rules(self, lead: Lead) -> List[Dict[str, Any]]:
        try:
            applicable = []
            for rule in self.rules:
                if rule.applies(lead):
                    applicable.append({
                        "rule_name": rule.name,
                        "action": rule.action,
                    })
                    logger.info(f"Rule '{rule.name}' applies to lead {lead.email}")
            
            return applicable
            
        except Exception as e:
            logger.error(f"Error getting applicable rules: {str(e)}")
            return []

    def execute_rules(self, lead: Lead) -> List[Dict[str, Any]]:
        applicable_rules = self.get_applicable_rules(lead)
        executed_actions = []
        
        for rule_info in applicable_rules:
            try:
                action = rule_info["action"]
                executed_actions.append({
                    "rule": rule_info["rule_name"],
                    "action": action,
                    "lead_id": lead.id,
                })
                logger.info(f"Executed rule '{rule_info['rule_name']}' for lead {lead.email}")
            except Exception as e:
                logger.error(f"Error executing rule {rule_info['rule_name']}: {str(e)}")
        
        return executed_actions

