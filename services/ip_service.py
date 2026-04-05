import pandas as pd
import io
import ipaddress

def get_c_class_subnet(ip_str: str) -> str:
    try:
        # 공백 제거 후 처리
        ip_str = str(ip_str).strip()
        network = ipaddress.IPv4Network(f"{ip_str}/24", strict=False)
        return str(network)
    except Exception:
        return "Invalid/Private IP"

def process_csv_string(csv_string: str) -> dict:
    """
    헤더 없이 IP만 나열된 문자열도 Pandas로 읽어 처리합니다.
    """
    try:
        # 공백 및 불필요한 라인 정리
        clean_input = csv_string.strip()
        csv_file_like = io.StringIO(clean_input)
        
        # header=None: 첫 줄을 헤더로 쓰지 않음
        # names=['ip_address']: 첫 번째 열의 이름을 강제로 'ip_address'로 지정
        df = pd.read_csv(csv_file_like, header=None, names=['ip_address'])
        
        # 만약 실수로 여러 컬럼을 복사해와도 첫 번째 컬럼만 사용
        df = df[['ip_address']]

        # 결측치 제거 및 개별 IP 중복 제거
        df = df.dropna(subset=['ip_address']) 
        df['ip_address'] = df['ip_address'].astype(str).str.strip()
        df = df.drop_duplicates(subset=['ip_address']) 

        # 대역대 계산
        df['subnet'] = df['ip_address'].apply(get_c_class_subnet)

        # 대역대별 그룹화 (가장 빈도수 높은 IP를 대표로 선정)
        grouped_data = []
        for subnet, group in df.groupby('subnet'):
            if subnet == "Invalid/Private IP": continue
            
            top_ip = group['ip_address'].value_counts().idxmax()
            unique_ips = group['ip_address'].unique().tolist()

            grouped_data.append({
                "subnet": subnet,
                "대표_조회용_IP": top_ip,
                "대역대_내_탐지된_모든_IP": unique_ips,
                "총_탐지_횟수": len(group)
            })

        return {
            "total_subnets_count": len(grouped_data),
            "data": grouped_data
        }
    except Exception as e:
        return {"error": f"데이터 처리 중 오류 발생: {str(e)}"}