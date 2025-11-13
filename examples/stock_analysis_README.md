# 주식 분석 도구 (Stock Analysis Tools)

Memori를 활용한 AI 기반 주식 분석 도구입니다. 기술적 분석 지표를 계산하고, 과거 분석 이력과 사용자 선호도를 기억합니다.

## 📋 목차

1. [기능 소개](#기능-소개)
2. [설치 방법](#설치-방법)
3. [사용 방법](#사용-방법)
4. [예제](#예제)
5. [지원 지표](#지원-지표)

---

## 🎯 기능 소개

### 1. 주식 분석 에이전트 (`stock_analysis_agent.py`)

Memori를 사용하여 사용자의 투자 성향과 관심 종목을 기억하는 대화형 AI 에이전트입니다.

**주요 기능:**
- 🧠 **메모리 기능**: 사용자의 관심 종목, 투자 성향, 과거 분석 기록을 기억
- 💬 **자연어 대화**: "테슬라 분석해줘", "AAPL과 MSFT 비교해줘" 같은 자연스러운 대화
- 🔧 **Function Calling**: OpenAI의 Function Calling을 활용한 실시간 데이터 분석
- 📊 **기술적 분석**: 이동평균, RSI, MACD, 볼린저 밴드 등 주요 지표 계산
- 🌏 **다국가 지원**: 미국, 한국 등 주요 시장의 주식 분석 가능

### 2. 간단 분석 도구 (`stock_analysis_simple.py`)

Memori 없이 독립적으로 사용할 수 있는 커맨드라인 기술적 분석 도구입니다.

**주요 기능:**
- ⚡ **빠른 분석**: 단일 명령어로 즉시 분석 결과 확인
- 📈 **종합 리포트**: 가격, 지표, 신호를 한눈에 확인
- 💾 **CSV 내보내기**: 분석 데이터를 CSV 파일로 저장
- 🎨 **컬러 신호**: 매수/매도/중립 신호를 색상으로 표시

---

## 📦 설치 방법

### 1. 필수 패키지 설치

```bash
pip install memorisdk openai yfinance pandas numpy matplotlib
```

또는 requirements 파일 사용:

```bash
pip install -r stock_analysis_requirements.txt
```

### 2. API 키 설정

**OpenAI API 키** (에이전트 사용 시 필요):

```bash
export OPENAI_API_KEY='your-api-key-here'
```

---

## 🚀 사용 방법

### 방법 1: AI 에이전트 (대화형)

```bash
python stock_analysis_agent.py
```

**대화 예시:**
```
👤 You: AAPL 주식 분석해줘

🤖 AI: 애플(AAPL)의 기술적 분석을 진행하겠습니다.

[분석 결과 출력...]

현재 RSI가 45로 중립 구간에 있으며, MACD는 상승 모멘텀을 보이고 있습니다.
20일 이동평균선 위에서 거래되고 있어 단기 추세는 긍정적입니다.
```

```
👤 You: 내 관심 종목은 NVDA, AMD, TSLA야. 기억해줘.

🤖 AI: 네, 관심 종목으로 NVDA(엔비디아), AMD, TSLA(테슬라)를 기억하겠습니다.
다음에 이 종목들에 대해 물어보시면 제가 기억하고 있을게요.
```

```
👤 You: 내 관심 종목 중에서 오늘 어떤게 좋아?

🤖 AI: 기억하고 계신 관심 종목 NVDA, AMD, TSLA를 분석하겠습니다...
```

### 방법 2: 간단 분석 도구 (CLI)

```bash
# 기본 분석
python stock_analysis_simple.py AAPL

# 기간 지정
python stock_analysis_simple.py TSLA --period 6mo

# CSV로 저장
python stock_analysis_simple.py NVDA --export

# CSV 파일명 지정
python stock_analysis_simple.py MSFT --period 1y --export microsoft_analysis.csv
```

---

## 💡 예제

### 예제 1: 미국 주식 분석

```bash
# 애플
python stock_analysis_simple.py AAPL

# 테슬라
python stock_analysis_simple.py TSLA --period 6mo

# 엔비디아
python stock_analysis_simple.py NVDA --export
```

### 예제 2: 한국 주식 분석

한국 주식은 심볼 뒤에 `.KS` (코스피) 또는 `.KQ` (코스닥)를 붙입니다.

```bash
# 삼성전자
python stock_analysis_simple.py 005930.KS

# SK하이닉스
python stock_analysis_simple.py 000660.KS

# NAVER
python stock_analysis_simple.py 035420.KS

# 카카오
python stock_analysis_simple.py 035720.KS
```

### 예제 3: 여러 주식 비교 (AI 에이전트)

```bash
python stock_analysis_agent.py
```

```
👤 You: TSLA와 RIVN 비교 분석해줘

🤖 AI: 테슬라(TSLA)와 리비안(RIVN)을 비교 분석하겠습니다...

[비교 분석 결과 출력...]
```

### 예제 4: 포트폴리오 관리

```
👤 You: 내 포트폴리오에 AAPL 50주, TSLA 30주 있어

🤖 AI: 포트폴리오를 기억하겠습니다:
- AAPL: 50주
- TSLA: 30주

포트폴리오 전체 가치를 확인하거나 개별 종목 분석이 필요하시면 말씀해주세요.
```

---

## 📊 지원 지표

### 가격 지표
- **현재가**: 실시간 종가
- **가격 변동**: 전일 대비 변동액과 변동률
- **52주 최고/최저**: 연간 가격 범위

### 이동평균
- **SMA (Simple Moving Average)**: 20일, 50일
- **EMA (Exponential Moving Average)**: 12일, 26일

### 모멘텀 지표
- **RSI (Relative Strength Index)**: 14일 기준
  - < 30: 과매도 (매수 고려)
  - > 70: 과매수 (매도 고려)
- **MACD (Moving Average Convergence Divergence)**
  - MACD 선
  - Signal 선
  - Histogram

### 변동성 지표
- **볼린저 밴드 (Bollinger Bands)**
  - 상단 밴드
  - 중간 밴드 (20일 SMA)
  - 하단 밴드

### 거래량 분석
- **현재 거래량**
- **평균 거래량** (20일)
- **거래량 비율**

---

## 🎯 신호 해석

### RSI 신호
- **< 30**: 🟢 강한 매수 (과매도)
- **30-40**: 🟢 매수 고려
- **40-60**: 🟡 중립
- **60-70**: 🔴 매도 고려
- **> 70**: 🔴 강한 매도 (과매수)

### 추세 신호
- **가격 > SMA20 > SMA50**: 🟢 강한 상승 추세
- **가격 > SMA20**: 🟢 상승 추세
- **가격 < SMA20 < SMA50**: 🔴 강한 하락 추세
- **가격 < SMA20**: 🔴 하락 추세

### MACD 신호
- **MACD > Signal & Histogram > 0**: 🟢 상승 모멘텀
- **MACD < Signal & Histogram < 0**: 🔴 하락 모멘텀

### 볼린저 밴드 신호
- **가격이 상단 밴드 근접**: 🔴 과매수 가능
- **가격이 하단 밴드 근접**: 🟢 과매도 가능
- **가격이 중간선 근처**: 🟡 중립

---

## 🌍 주요 국가별 주식 심볼 형식

| 국가 | 심볼 형식 | 예시 |
|------|----------|------|
| 🇺🇸 미국 | TICKER | AAPL, TSLA, NVDA |
| 🇰🇷 한국 (코스피) | CODE.KS | 005930.KS (삼성전자) |
| 🇰🇷 한국 (코스닥) | CODE.KQ | 035720.KQ (카카오) |
| 🇯🇵 일본 | CODE.T | 7203.T (도요타) |
| 🇬🇧 영국 | CODE.L | HSBA.L (HSBC) |
| 🇨🇳 중국 (홍콩) | CODE.HK | 0700.HK (텐센트) |

---

## ⚠️ 주의사항

1. **투자 권유 아님**: 이 도구는 정보 제공 목적이며, 투자 권유가 아닙니다.
2. **책임**: 모든 투자 결정은 본인의 판단과 책임하에 이루어져야 합니다.
3. **데이터 지연**: 무료 API는 실시간이 아닐 수 있습니다.
4. **백테스팅 한계**: 과거 패턴이 미래를 보장하지 않습니다.

---

## 🔧 고급 사용법

### 1. 커스텀 지표 추가

`stock_analysis_simple.py`의 `TechnicalAnalyzer` 클래스를 확장하여 새로운 지표를 추가할 수 있습니다:

```python
def calculate_custom_indicator(self):
    """커스텀 지표 계산"""
    # 여기에 커스텀 로직 추가
    pass
```

### 2. 알림 기능 추가

특정 조건(예: RSI < 30)에 도달하면 알림을 보내는 기능:

```python
if latest['RSI'] < 30:
    send_notification(f"{self.symbol} RSI가 30 이하입니다!")
```

### 3. 데이터베이스 연동

Memori의 데이터베이스 기능을 활용하여 분석 이력 저장:

```python
memori = Memori(
    database_connect="postgresql://user:pass@localhost/stock_db"
)
```

---

## 🤝 기여

버그 리포트나 기능 제안은 GitHub Issues를 통해 제출해주세요.

---

## 📄 라이선스

이 프로젝트는 Apache 2.0 라이선스를 따릅니다.

---

## 📚 참고 자료

- [yfinance 문서](https://github.com/ranaroussi/yfinance)
- [Memori 문서](https://www.gibsonai.com/docs/memori)
- [기술적 분석 가이드](https://www.investopedia.com/technical-analysis-4689657)

---

**Happy Trading! 📈**
