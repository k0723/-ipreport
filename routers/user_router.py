from fastapi import APIRouter
from schemas.user_schema import UserResponse
from services import user_service

# 라우터 인스턴스 생성
router = APIRouter(
    prefix="/users",
    tags=["Users API"]
)

@router.get("", response_model=UserResponse)
def get_user_data():
    """클라이언트 요청을 받아 서비스 로직을 호출하고 결과 반환"""
    
    # 서비스 계층의 함수 호출
    result = user_service.get_user_dataframe_as_dict()
    
    # 정해진 Schema 형태로 결과 반환
    return {"status": "success", "data": result}