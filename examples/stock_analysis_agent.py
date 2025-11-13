"""
주식 분석 에이전트 (Stock Analysis Agent with Memori)

이 예제는 Memori를 사용하여 주식 분석을 수행하는 AI 에이전트를 보여줍니다.
에이전트는 사용자의 관심 종목, 투자 성향, 과거 분석 내역을 기억합니다.

필요한 패키지 설치:
pip install memorisdk openai yfinance pandas numpy

실행 방법:
python stock_analysis_agent.py
"""

import os
import json
from datetime import datetime, timedelta
from typing import Dict, List, Optional

import yfinance as yf
import pandas as pd
import numpy as np
from openai import OpenAI

from memori import Memori


class StockAnalyzer:
    """주식 데이터 분석 도구"""

    def __init__(self):
        self.cache = {}

    def get_stock_data(self, symbol: str, period: str = "1mo") -> Optional[pd.DataFrame]:
        """주식 데이터 가져오기"""
        try:
            stock = yf.Ticker(symbol)
            df = stock.history(period=period)
            return df
        except Exception as e:
            print(f"Error fetching data for {symbol}: {e}")
            return None

    def calculate_sma(self, df: pd.DataFrame, window: int = 20) -> pd.Series:
        """단순 이동평균 (Simple Moving Average)"""
        return df['Close'].rolling(window=window).mean()

    def calculate_ema(self, df: pd.DataFrame, span: int = 20) -> pd.Series:
        """지수 이동평균 (Exponential Moving Average)"""
        return df['Close'].ewm(span=span, adjust=False).mean()

    def calculate_rsi(self, df: pd.DataFrame, period: int = 14) -> pd.Series:
        """상대강도지수 (Relative Strength Index)"""
        delta = df['Close'].diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=period).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=period).mean()
        rs = gain / loss
        rsi = 100 - (100 / (1 + rs))
        return rsi

    def calculate_macd(self, df: pd.DataFrame) -> tuple:
        """MACD (Moving Average Convergence Divergence)"""
        ema_12 = df['Close'].ewm(span=12, adjust=False).mean()
        ema_26 = df['Close'].ewm(span=26, adjust=False).mean()
        macd = ema_12 - ema_26
        signal = macd.ewm(span=9, adjust=False).mean()
        histogram = macd - signal
        return macd, signal, histogram

    def calculate_bollinger_bands(self, df: pd.DataFrame, window: int = 20) -> tuple:
        """볼린저 밴드 (Bollinger Bands)"""
        sma = df['Close'].rolling(window=window).mean()
        std = df['Close'].rolling(window=window).std()
        upper_band = sma + (std * 2)
        lower_band = sma - (std * 2)
        return upper_band, sma, lower_band

    def get_technical_analysis(self, symbol: str, period: str = "3mo") -> Dict:
        """종합 기술적 분석"""
        df = self.get_stock_data(symbol, period)

        if df is None or df.empty:
            return {"error": f"Could not fetch data for {symbol}"}

        # 최신 가격 정보
        current_price = df['Close'].iloc[-1]
        prev_price = df['Close'].iloc[-2] if len(df) > 1 else current_price
        price_change = current_price - prev_price
        price_change_pct = (price_change / prev_price) * 100

        # 기술적 지표 계산
        sma_20 = self.calculate_sma(df, 20).iloc[-1]
        sma_50 = self.calculate_sma(df, 50).iloc[-1]
        ema_12 = self.calculate_ema(df, 12).iloc[-1]
        rsi = self.calculate_rsi(df).iloc[-1]
        macd, signal, histogram = self.calculate_macd(df)
        upper_bb, middle_bb, lower_bb = self.calculate_bollinger_bands(df)

        # 거래량 정보
        avg_volume = df['Volume'].mean()
        current_volume = df['Volume'].iloc[-1]
        volume_ratio = current_volume / avg_volume if avg_volume > 0 else 0

        analysis = {
            "symbol": symbol,
            "timestamp": datetime.now().isoformat(),
            "price": {
                "current": round(current_price, 2),
                "change": round(price_change, 2),
                "change_percent": round(price_change_pct, 2),
                "high_52w": round(df['High'].max(), 2),
                "low_52w": round(df['Low'].min(), 2)
            },
            "indicators": {
                "sma_20": round(sma_20, 2),
                "sma_50": round(sma_50, 2),
                "ema_12": round(ema_12, 2),
                "rsi": round(rsi, 2),
                "macd": round(macd.iloc[-1], 2),
                "macd_signal": round(signal.iloc[-1], 2),
                "macd_histogram": round(histogram.iloc[-1], 2),
                "bollinger_upper": round(upper_bb.iloc[-1], 2),
                "bollinger_middle": round(middle_bb.iloc[-1], 2),
                "bollinger_lower": round(lower_bb.iloc[-1], 2)
            },
            "volume": {
                "current": int(current_volume),
                "average": int(avg_volume),
                "ratio": round(volume_ratio, 2)
            }
        }

        return analysis

    def get_stock_info(self, symbol: str) -> Dict:
        """주식 기본 정보 가져오기"""
        try:
            stock = yf.Ticker(symbol)
            info = stock.info

            return {
                "symbol": symbol,
                "name": info.get("longName", "N/A"),
                "sector": info.get("sector", "N/A"),
                "industry": info.get("industry", "N/A"),
                "market_cap": info.get("marketCap", "N/A"),
                "pe_ratio": info.get("trailingPE", "N/A"),
                "dividend_yield": info.get("dividendYield", "N/A"),
                "52w_high": info.get("fiftyTwoWeekHigh", "N/A"),
                "52w_low": info.get("fiftyTwoWeekLow", "N/A")
            }
        except Exception as e:
            print(f"Error fetching info for {symbol}: {e}")
            return {"error": f"Could not fetch info for {symbol}"}


def create_stock_analysis_tools() -> List[Dict]:
    """OpenAI Function Calling용 도구 정의"""
    return [
        {
            "type": "function",
            "function": {
                "name": "analyze_stock",
                "description": "주식의 기술적 분석을 수행합니다. 가격, 이동평균, RSI, MACD, 볼린저밴드 등의 지표를 제공합니다.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "symbol": {
                            "type": "string",
                            "description": "주식 심볼 (예: AAPL, TSLA, 005930.KS)"
                        },
                        "period": {
                            "type": "string",
                            "description": "분석 기간 (예: 1mo, 3mo, 6mo, 1y)",
                            "default": "3mo"
                        }
                    },
                    "required": ["symbol"]
                }
            }
        },
        {
            "type": "function",
            "function": {
                "name": "get_stock_info",
                "description": "주식의 기본 정보를 가져옵니다 (회사명, 섹터, 시가총액, PER 등)",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "symbol": {
                            "type": "string",
                            "description": "주식 심볼 (예: AAPL, TSLA, 005930.KS)"
                        }
                    },
                    "required": ["symbol"]
                }
            }
        },
        {
            "type": "function",
            "function": {
                "name": "compare_stocks",
                "description": "여러 주식을 비교 분석합니다",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "symbols": {
                            "type": "array",
                            "items": {"type": "string"},
                            "description": "비교할 주식 심볼 리스트"
                        }
                    },
                    "required": ["symbols"]
                }
            }
        }
    ]


def main():
    """메인 실행 함수"""

    # Memori 초기화 - 사용자의 투자 성향과 분석 이력을 기억
    print("🧠 Memori 주식 분석 에이전트를 시작합니다...")
    memori = Memori(
        conscious_ingest=True,  # 단기 기억 활성화
        auto_ingest=True,       # 자동 검색 활성화
        openai_api_key=os.getenv("OPENAI_API_KEY")
    )
    memori.enable()

    # OpenAI 클라이언트 초기화
    client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

    # 주식 분석기 초기화
    analyzer = StockAnalyzer()

    # 시스템 프롬프트
    system_prompt = """당신은 전문 주식 분석 AI 어시스턴트입니다.

역할:
- 사용자의 관심 종목, 투자 성향, 포트폴리오를 기억하고 개인화된 분석 제공
- 기술적 분석 도구를 사용하여 객관적인 데이터 기반 인사이트 제공
- 과거 대화 내용을 참고하여 맥락 있는 조언 제공

분석 시 다음을 포함하세요:
- 현재 가격 추세와 변동성
- 주요 기술적 지표 해석 (이동평균, RSI, MACD 등)
- 매수/매도 신호 가능성
- 리스크 요인

한국어로 친절하게 답변하되, 투자 권유가 아닌 정보 제공임을 명시하세요."""

    print("\n" + "="*60)
    print("💼 주식 분석 AI 어시스턴트")
    print("="*60)
    print("\n사용 예시:")
    print("  - AAPL 주식 분석해줘")
    print("  - 테슬라와 리비안 비교해줘")
    print("  - 삼성전자 (005930.KS) 기술적 분석")
    print("  - 내 관심 종목 추가: NVDA, AMD")
    print("\n종료하려면 'quit' 또는 'exit'를 입력하세요.\n")

    # 대화 루프
    messages = [{"role": "system", "content": system_prompt}]

    while True:
        try:
            user_input = input("👤 You: ").strip()

            if not user_input:
                continue

            if user_input.lower() in ['quit', 'exit', '종료', '그만']:
                print("\n주식 분석 에이전트를 종료합니다. 안녕히 가세요! 👋")
                break

            # 사용자 메시지 추가
            messages.append({"role": "user", "content": user_input})

            # OpenAI API 호출 (Memori가 자동으로 컨텍스트 주입)
            response = client.chat.completions.create(
                model="gpt-4o-mini",
                messages=messages,
                tools=create_stock_analysis_tools(),
                tool_choice="auto"
            )

            assistant_message = response.choices[0].message

            # Tool 호출 처리
            if assistant_message.tool_calls:
                messages.append(assistant_message)

                for tool_call in assistant_message.tool_calls:
                    function_name = tool_call.function.name
                    function_args = json.loads(tool_call.function.arguments)

                    print(f"\n🔧 도구 실행: {function_name}")

                    # 함수 실행
                    if function_name == "analyze_stock":
                        result = analyzer.get_technical_analysis(
                            function_args["symbol"],
                            function_args.get("period", "3mo")
                        )
                    elif function_name == "get_stock_info":
                        result = analyzer.get_stock_info(function_args["symbol"])
                    elif function_name == "compare_stocks":
                        results = []
                        for symbol in function_args["symbols"]:
                            analysis = analyzer.get_technical_analysis(symbol, "1mo")
                            results.append(analysis)
                        result = {"comparison": results}

                    # 함수 결과를 메시지에 추가
                    messages.append({
                        "role": "tool",
                        "tool_call_id": tool_call.id,
                        "content": json.dumps(result, ensure_ascii=False)
                    })

                # 함수 결과를 바탕으로 최종 응답 생성
                final_response = client.chat.completions.create(
                    model="gpt-4o-mini",
                    messages=messages
                )

                assistant_content = final_response.choices[0].message.content
            else:
                assistant_content = assistant_message.content

            # 어시스턴트 응답 출력
            print(f"\n🤖 AI: {assistant_content}\n")

            # 메시지 히스토리에 추가
            messages.append({"role": "assistant", "content": assistant_content})

        except KeyboardInterrupt:
            print("\n\n주식 분석 에이전트를 종료합니다. 안녕히 가세요! 👋")
            break
        except Exception as e:
            print(f"\n❌ 오류 발생: {e}")
            print("계속 진행합니다...\n")


if __name__ == "__main__":
    # API 키 확인
    if not os.getenv("OPENAI_API_KEY"):
        print("❌ OPENAI_API_KEY 환경 변수를 설정해주세요.")
        print("   export OPENAI_API_KEY='your-api-key-here'")
        exit(1)

    main()
