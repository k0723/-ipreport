import pandas as pd
from typing import List, Dict, Any

def get_user_dataframe_as_dict() -> List[Dict[str, Any]]:
    """Pandas를 이용해 데이터를 생성하고 처리하는 핵심 로직"""
    
    # 1. 임시 데이터 생성 (추후 이 부분을 CSV/Excel 읽기로 변경)
    data = {
        "이름": ["김철수", "이영희", "박지민"],
        "나이": [25, 28, 22],
        "직업": ["개발자", "디자이너", "데이터 분석가"]
    }
    
    # 2. Pandas DataFrame으로 변환 및 가공
    df = pd.DataFrame(data)
    
    # 3. 딕셔너리로 변환하여 반환
    return df.to_dict(orient="records")