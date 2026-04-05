from fastapi import APIRouter, HTTPException
from schemas.ip_schema import RawCSVRequest, IPAnalyzeResponse
from services import ip_service
from services import abuseipdb_svc
from services import ai_report_svc

router = APIRouter(
    prefix="/ips",
    tags=["IP Analysis"]
)

@router.post("/analyze-text", response_model=IPAnalyzeResponse)
def analyze_text_ips(request: RawCSVRequest):
    """
    텍스트 로그를 받아 Pandas로 대역대를 묶고, AbuseIPDB 스캔 후 리포트를 반환합니다.
    """
    # 1. Pandas 정제
    parse_result = ip_service.process_csv_string(request.csv_string)
    if "error" in parse_result:
        raise HTTPException(status_code=400, detail=parse_result["error"])
        
    grouped_ips = parse_result["data"]
    
    # 2. AbuseIPDB 일괄 스캔 (무료 플랜 check-block 활용)
    final_analyzed_data = abuseipdb_svc.analyze_subnets(grouped_ips)
    
    # 3. AI 리포트 생성 (현재는 더미 텍스트)
    # ai_summary = ai_report_svc.generate_mock_ai_report(final_analyzed_data)
    
    # 4. 최종 JSON 응답
    return {
        "status": "success",
        "total_subnets_analyzed": len(final_analyzed_data),
        "raw_data": final_analyzed_data
    }