from pydantic import BaseModel
from typing import List, Dict, Any

# 1. 클라이언트가 보낼 데이터 모델 (문자열 형태의 CSV)
class RawCSVRequest(BaseModel):
    csv_string: str

# 2. 서버가 최종적으로 반환할 응답 모델
class IPAnalyzeResponse(BaseModel):
    status: str
    total_subnets_analyzed: int
    raw_data: List[Dict[str, Any]]