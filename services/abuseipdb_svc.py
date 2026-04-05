import requests
import os
from requests.exceptions import RequestException
from dotenv import load_dotenv

load_dotenv()

ABUSEIPDB_API_KEY = os.getenv("ABUSEIPDB_API_KEY")
CHECK_BLOCK_URL = "https://api.abuseipdb.com/api/v2/check-block"
CHECK_URL = "https://api.abuseipdb.com/api/v2/check"

# AbuseIPDB 공식 카테고리 ID 매핑표 (관제에서 자주 보는 핵심 위협)
ABUSE_CATEGORIES = {
    # AbuseIPDB 공식 카테고리 ID 전체 매핑표 (1번 ~ 23번)
    1: "DNS 변조(DNS Compromise)",
    2: "DNS 포이즈닝(DNS Poisoning)",
    3: "사기/피싱 주문(Fraud Orders)",
    4: "DDoS 공격(DDoS Attack)",
    5: "FTP 무차별 대입(FTP Brute-Force)",
    6: "핑 오브 데스(Ping of Death)",
    7: "피싱(Phishing)",
    8: "VoIP 사기(Fraud VoIP)",
    9: "오픈 프록시/Tor 노드(Open Proxy)",
    10: "웹 스팸(Web Spam)",
    11: "이메일 스팸(Email Spam)",
    12: "블로그 스팸(Blog Spam)",
    13: "VPN IP(VPN IP)",
    14: "포트 스캔(Port Scan)",
    15: "해킹 시도(Hacking)",
    16: "SQL 인젝션(SQL Injection)",
    17: "스푸핑(Spoofing)",
    18: "무차별 대입(Brute-Force)",
    19: "악성 웹 봇/크롤러(Bad Web Bot)",
    20: "감염된 호스트(Exploited Host)",
    21: "웹 앱 공격(Web App Attack)",
    22: "SSH 브루트 포스(SSH)",
    23: "IoT 타겟 공격(IoT Targeted)"
}

def get_attack_categories(ip_address: str) -> list:
    """단일 IP의 상세 리포트를 조회하여 주요 공격 종류(카테고리)를 추출합니다."""
    headers = {'Accept': 'application/json', 'Key': ABUSEIPDB_API_KEY}
    # verbose=true를 주어야 상세 신고 내역(categories)이 포함되어 내려옵니다.
    querystring = {'ipAddress': ip_address, 'maxAgeInDays': '30', 'verbose': 'true'}

    try:
        response = requests.get(url=CHECK_URL, headers=headers, params=querystring, timeout=5)
        response.raise_for_status()
        reports = response.json().get("data", {}).get("reports", [])

        # 여러 번의 신고 내역에서 카테고리 번호만 중복 없이 모읍니다.
        category_ids = set()
        for report in reports:
            for cat in report.get("categories", []):
                category_ids.add(cat)

        # 번호를 한글 문자열로 변환하여 반환
        return [ABUSE_CATEGORIES.get(cat, f"기타({cat})") for cat in category_ids]
    except Exception:
        return ["상세조회 실패"]

def check_subnet_block(subnet: str) -> dict:
    headers = {'Accept': 'application/json', 'Key': ABUSEIPDB_API_KEY}
    querystring = {'network': subnet, 'maxAgeInDays': '30'}

    try:
        response = requests.get(url=CHECK_BLOCK_URL, headers=headers, params=querystring, timeout=10)
        response.raise_for_status()
        
        data = response.json().get("data", {})
        reported_ips = data.get("reportedAddress", [])
        
        malicious_ips = [
            {
                "ip_address": item.get("ipAddress"),
                "abuse_score": item.get("abuseConfidenceScore"),
                "country": item.get("countryCode"),
                "total_reports": item.get("numReports")
            }
            for item in reported_ips
        ]
        
        return {"status": "success", "malicious_ips": malicious_ips}
    except RequestException as e:
        return {"status": "error", "message": str(e)}

def analyze_subnets(grouped_subnet_list: list) -> list:
    final_results = []
    
    for group in grouped_subnet_list:
        subnet = group.get("subnet")
        
        if subnet == "Invalid/Private IP":
            continue
            
        scan_result = check_subnet_block(subnet)
        
        if scan_result["status"] == "success":
            malicious_ips = scan_result["malicious_ips"]
            
            # --- 💡 하이브리드 스캔 로직 (점수 기반 종류 추출) ---
            # 1. 0점(정상)을 제외한 진짜 위협 IP만 뽑아서, 점수 높은 순으로 정렬합니다.
            real_threats = [ip for ip in malicious_ips if ip.get("abuse_score", 0) > 0]
            real_threats = sorted(real_threats, key=lambda x: x["abuse_score"], reverse=True)
            
            # 2. 무료 API 호출 제한을 아끼기 위해, 해당 대역에서 가장 악질인 상위 2개 IP만 '공격 종류'를 묻습니다.
            for ip_info in real_threats[:2]:
                ip_info["attack_types"] = get_attack_categories(ip_info["ip_address"])
            
            final_results.append({
                "subnet": subnet,
                "우리_로그상_탐지횟수": group.get("총_탐지_횟수", 0),
                "우리_로그상_탐지IP들": group.get("대역대_내_탐지된_모든_IP", []),
                "AbuseIPDB_악성IP_목록": malicious_ips,
                "대역대_내_악성IP_총개수": len(malicious_ips)
            })
            
    return final_results