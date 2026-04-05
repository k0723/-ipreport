from pydantic import BaseModel
from typing import List

# 개별 데이터 구조
class User(BaseModel):
    이름: str
    나이: int
    직업: str

# 최종 API 응답 구조
class UserResponse(BaseModel):
    status: str
    data: List[User]