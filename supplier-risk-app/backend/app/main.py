from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import logging

from app.models import (
    SearchRequest, SearchResponse, SupplierAssessment, 
    HealthResponse, SupplierInfo, RiskMetric
)
from app.services.search_service import search_service
from app.services.ai_service import ai_service
from app.services.risk_calculator import RiskCalculator

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Initialize services on startup"""
    logger.info("Initializing search service...")
    search_service.initialize()
    logger.info("Application ready!")
    yield
    logger.info("Shutting down...")

# Create FastAPI app
app = FastAPI(
    title="Supplier Risk Assessment API",
    description="API for assessing supplier risks in government procurement",
    version="1.0.0",
    lifespan=lifespan
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify exact origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/", response_model=HealthResponse)
async def root():
    """Health check endpoint"""
    return HealthResponse(
        status="ok",
        message="Supplier Risk Assessment API is running"
    )

@app.post("/api/search", response_model=SearchResponse)
async def search_suppliers(request: SearchRequest):
    """
    Search for suppliers using semantic search
    
    Args:
        request: SearchRequest with query and top_k
        
    Returns:
        List of supplier BINs matching the query
    """
    try:
        bins = search_service.search_supplier_bins(request.query, request.top_k)
        return SearchResponse(bins=bins, count=len(bins))
    except Exception as e:
        logger.error(f"Search error: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Search failed: {str(e)}")

@app.get("/api/supplier/{bin_value}", response_model=SupplierAssessment)
async def assess_supplier(bin_value: str):
    """
    Get detailed risk assessment for a supplier
    
    Args:
        bin_value: Supplier's BIN (Business Identification Number)
        
    Returns:
        Complete supplier assessment including AI analysis
    """
    try:
        # Get supplier data
        supplier_data = search_service.get_supplier_data(bin_value)
        
        # Calculate risks
        risks_raw = RiskCalculator.calculate_all_risks(supplier_data)
        
        # Format risks for response
        risks = {}
        max_risk_score = 0
        for key, (score, description) in risks_raw.items():
            risks[key] = RiskMetric(
                score=score,
                description=description,
                level=RiskCalculator.risk_level(score)
            ).model_dump()
            max_risk_score = max(max_risk_score, score)
        
        # Generate AI assessment
        ai_assessment_text = ai_service.assess_supplier(supplier_data)
        
        # Build supplier info
        supplier_info = SupplierInfo(
            bin=str(supplier_data['bin']),
            name_rus=str(supplier_data.get('name_ru', 'Н/Д')),
            dumping_ratio=float(supplier_data.get('dumping_ratio', 0)),
            act_overdue=float(supplier_data.get('act_overdue', 0)),
            reject_rate=float(supplier_data.get('reject_rate', 0)),
            overprice_frequency=float(supplier_data.get('overprice_frequency', 0)),
            underprice_frequency=float(supplier_data.get('underprice_frequency', 0)),
            winRate=float(supplier_data.get('winRate', 0)),
            years_on_market=int(supplier_data.get('years_on_market', 0)),
            bad_flag=int(supplier_data.get('bad_flag', 0))
        )
        
        return SupplierAssessment(
            supplier_info=supplier_info,
            risks=risks,
            ai_assessment=ai_assessment_text,
            overall_risk_level=RiskCalculator.risk_level(max_risk_score)
        )
        
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        logger.error(f"Assessment error: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Assessment failed: {str(e)}")

@app.get("/api/health", response_model=HealthResponse)
async def health_check():
    """Health check endpoint"""
    return HealthResponse(
        status="healthy",
        message="All services operational"
    )
