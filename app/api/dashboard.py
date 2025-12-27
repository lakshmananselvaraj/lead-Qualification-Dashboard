from fastapi import APIRouter, HTTPException, Query
from typing import List, Optional
from datetime import datetime, timedelta

from app.db.schemas import DashboardSummary, LeadResponse
from app.db.supabase import get_supabase
from app.core.logger import logger

router = APIRouter()


@router.get("/summary", response_model=DashboardSummary)
async def get_dashboard_summary():
    try:
        supabase = get_supabase()
        
        all_leads = supabase.table("lead_scores").select("*").execute()
        
        if not all_leads.data:
            return DashboardSummary(
                total_leads=0,
                hot_leads=0,
                warm_leads=0,
                cold_leads=0,
                avg_score=0.0,
                recent_leads_count=0
            )
        
        leads = all_leads.data
        total = len(leads)
        
        hot = sum(1 for lead in leads if lead.get("status") == "hot")
        warm = sum(1 for lead in leads if lead.get("status") == "warm")
        cold = sum(1 for lead in leads if lead.get("status") == "cold")
        
        scores = [lead.get("score", 0) for lead in leads]
        avg_score = sum(scores) / len(scores) if scores else 0.0
        
        last_24h = datetime.utcnow() - timedelta(hours=24)
        recent = sum(
            1 for lead in leads 
            if lead.get("created_at") and datetime.fromisoformat(lead["created_at"].replace("Z", "+00:00")) > last_24h
        )
        
        return DashboardSummary(
            total_leads=total,
            hot_leads=hot,
            warm_leads=warm,
            cold_leads=cold,
            avg_score=round(avg_score, 2),
            recent_leads_count=recent
        )
        
    except Exception as e:
        logger.error(f"Error getting dashboard summary: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Internal server error: {str(e)}"
        )


@router.get("/leads", response_model=List[LeadResponse])
async def get_leads(
    status: Optional[str] = Query(None, description="Filter by status: hot, warm, cold"),
    limit: int = Query(50, ge=1, le=200),
    offset: int = Query(0, ge=0)
):
    try:
        supabase = get_supabase()
        
        query = supabase.table("lead_scores").select("*")
        
        if status:
            query = query.eq("status", status)
        
        result = query.order("created_at", desc=True).range(offset, offset + limit - 1).execute()
        
        if not result.data:
            return []
        
        leads = [LeadResponse(**lead) for lead in result.data]
        return leads
        
    except Exception as e:
        logger.error(f"Error retrieving leads: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Internal server error: {str(e)}"
        )


@router.get("/leads/search")
async def search_leads(
    query: str = Query(..., min_length=2),
    limit: int = Query(20, ge=1, le=100)
):
    try:
        supabase = get_supabase()
        
        result = supabase.table("lead_scores")\
            .select("*")\
            .or_(f"name.ilike.%{query}%,email.ilike.%{query}%,company.ilike.%{query}%")\
            .order("created_at", desc=True)\
            .limit(limit)\
            .execute()
        
        if not result.data:
            return []
        
        leads = [LeadResponse(**lead) for lead in result.data]
        return leads
        
    except Exception as e:
        logger.error(f"Error searching leads: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Internal server error: {str(e)}"
        )

