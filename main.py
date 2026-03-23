from fastapi import FastAPI
import pandas as pd

# FastAPI 애플리케이션 인스턴스 생성
app = FastAPI(title="Pandas & FastAPI 기본 프로젝트")

@app.get("/")
def read_root():
    """기본 홈 엔드포인트"""
    return {"message": "FastAPI 서버가 정상적으로 실행 중입니다!"}

@app.get("/users")
def get_user_data():
    """Pandas DataFrame을 사용하여 데이터를 반환하는 엔드포인트"""
    
    # 1. 간단한 임시 데이터 생성
    data = {
        "이름": ["김철수", "이영희", "박지민"],
        "나이": [25, 28, 22],
        "직업": ["개발자", "디자이너", "데이터 분석가"]
    }
    
    # 2. Pandas DataFrame으로 변환
    df = pd.DataFrame(data)
    
    # 3. DataFrame을 API 응답에 적합한 딕셔너리(JSON) 형태로 변환
    # orient="records"는 리스트 안에 딕셔너리가 들어있는 형태로 만들어줍니다.
    result = df.to_dict(orient="records")
    
    return {"status": "success", "data": result}