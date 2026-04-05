from fastapi import FastAPI
from routers import ip_router

# FastAPI 애플리케이션 인스턴스 생성
app = FastAPI(title="관제 IP 분석 자동화 API")

# 라우터 등록
app.include_router(ip_router.router)

@app.get("/")
def read_root():
    return {"message": "IP 분석 자동화 서버가 정상 작동 중입니다!"}