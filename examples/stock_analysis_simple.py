"""
간단한 주식 분석 도구 (Simple Stock Analysis Tool)

Memori 없이 사용할 수 있는 독립형 주식 분석 스크립트입니다.
기술적 분석 지표를 계산하고 시각적으로 표시합니다.

필요한 패키지:
pip install yfinance pandas numpy matplotlib

실행 방법:
python stock_analysis_simple.py AAPL
python stock_analysis_simple.py 005930.KS  # 삼성전자
"""

import sys
import argparse
from datetime import datetime
import yfinance as yf
import pandas as pd
import numpy as np


class TechnicalAnalyzer:
    """기술적 분석 도구"""

    def __init__(self, symbol: str, period: str = "3mo"):
        self.symbol = symbol.upper()
        self.period = period
        self.df = None
        self.stock = None

    def fetch_data(self):
        """주식 데이터 가져오기"""
        try:
            self.stock = yf.Ticker(self.symbol)
            self.df = self.stock.history(period=self.period)

            if self.df.empty:
                print(f"❌ {self.symbol}에 대한 데이터를 찾을 수 없습니다.")
                return False
            return True
        except Exception as e:
            print(f"❌ 데이터 가져오기 실패: {e}")
            return False

    def calculate_indicators(self):
        """기술적 지표 계산"""
        if self.df is None or self.df.empty:
            return None

        # 이동평균
        self.df['SMA_20'] = self.df['Close'].rolling(window=20).mean()
        self.df['SMA_50'] = self.df['Close'].rolling(window=50).mean()
        self.df['EMA_12'] = self.df['Close'].ewm(span=12, adjust=False).mean()
        self.df['EMA_26'] = self.df['Close'].ewm(span=26, adjust=False).mean()

        # RSI
        delta = self.df['Close'].diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=14).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=14).mean()
        rs = gain / loss
        self.df['RSI'] = 100 - (100 / (1 + rs))

        # MACD
        self.df['MACD'] = self.df['EMA_12'] - self.df['EMA_26']
        self.df['MACD_Signal'] = self.df['MACD'].ewm(span=9, adjust=False).mean()
        self.df['MACD_Histogram'] = self.df['MACD'] - self.df['MACD_Signal']

        # 볼린저 밴드
        self.df['BB_Middle'] = self.df['Close'].rolling(window=20).mean()
        bb_std = self.df['Close'].rolling(window=20).std()
        self.df['BB_Upper'] = self.df['BB_Middle'] + (bb_std * 2)
        self.df['BB_Lower'] = self.df['BB_Middle'] - (bb_std * 2)

        # 거래량 이동평균
        self.df['Volume_MA'] = self.df['Volume'].rolling(window=20).mean()

    def get_signal_strength(self, rsi: float) -> str:
        """RSI 기반 신호 강도"""
        if rsi < 30:
            return "🟢 강한 매수 (과매도)"
        elif rsi < 40:
            return "🟢 매수 고려"
        elif rsi > 70:
            return "🔴 강한 매도 (과매수)"
        elif rsi > 60:
            return "🔴 매도 고려"
        else:
            return "🟡 중립"

    def get_trend_signal(self, current_price: float, sma_20: float, sma_50: float) -> str:
        """추세 신호"""
        if current_price > sma_20 > sma_50:
            return "🟢 강한 상승 추세"
        elif current_price > sma_20:
            return "🟢 상승 추세"
        elif current_price < sma_20 < sma_50:
            return "🔴 강한 하락 추세"
        elif current_price < sma_20:
            return "🔴 하락 추세"
        else:
            return "🟡 횡보"

    def get_macd_signal(self, macd: float, signal: float, histogram: float) -> str:
        """MACD 신호"""
        if macd > signal and histogram > 0:
            return "🟢 상승 모멘텀"
        elif macd < signal and histogram < 0:
            return "🔴 하락 모멘텀"
        else:
            return "🟡 중립"

    def get_bollinger_signal(self, current_price: float, upper: float, lower: float, middle: float) -> str:
        """볼린저 밴드 신호"""
        bb_position = (current_price - lower) / (upper - lower) if upper != lower else 0.5

        if bb_position > 0.8:
            return "🔴 상단 밴드 근접 (과매수 가능)"
        elif bb_position < 0.2:
            return "🟢 하단 밴드 근접 (과매도 가능)"
        elif abs(bb_position - 0.5) < 0.1:
            return "🟡 중앙선 근처"
        else:
            return f"⚪ 밴드 내 위치: {bb_position:.0%}"

    def print_analysis(self):
        """분석 결과 출력"""
        if self.df is None or self.df.empty:
            return

        # 최신 데이터
        latest = self.df.iloc[-1]
        prev = self.df.iloc[-2] if len(self.df) > 1 else latest

        # 기본 정보
        try:
            info = self.stock.info
            company_name = info.get('longName', self.symbol)
            sector = info.get('sector', 'N/A')
            industry = info.get('industry', 'N/A')
        except:
            company_name = self.symbol
            sector = 'N/A'
            industry = 'N/A'

        # 가격 변동
        price_change = latest['Close'] - prev['Close']
        price_change_pct = (price_change / prev['Close']) * 100

        # 출력
        print("\n" + "="*70)
        print(f"📊 주식 기술적 분석: {self.symbol}")
        print("="*70)

        print(f"\n🏢 기업 정보:")
        print(f"   회사명: {company_name}")
        print(f"   섹터: {sector}")
        print(f"   산업: {industry}")

        print(f"\n💰 현재 가격:")
        print(f"   ${latest['Close']:.2f} ", end="")
        if price_change >= 0:
            print(f"🟢 +${price_change:.2f} (+{price_change_pct:.2f}%)")
        else:
            print(f"🔴 ${price_change:.2f} ({price_change_pct:.2f}%)")

        print(f"\n📈 가격 범위:")
        print(f"   52주 최고: ${self.df['High'].max():.2f}")
        print(f"   52주 최저: ${self.df['Low'].min():.2f}")
        print(f"   당일 고가: ${latest['High']:.2f}")
        print(f"   당일 저가: ${latest['Low']:.2f}")

        print(f"\n📊 기술적 지표:")
        print(f"   SMA(20): ${latest['SMA_20']:.2f}")
        print(f"   SMA(50): ${latest['SMA_50']:.2f}")
        print(f"   RSI(14): {latest['RSI']:.2f}")
        print(f"   MACD: {latest['MACD']:.2f}")
        print(f"   MACD Signal: {latest['MACD_Signal']:.2f}")
        print(f"   MACD Histogram: {latest['MACD_Histogram']:.2f}")

        print(f"\n📉 볼린저 밴드:")
        print(f"   상단: ${latest['BB_Upper']:.2f}")
        print(f"   중간: ${latest['BB_Middle']:.2f}")
        print(f"   하단: ${latest['BB_Lower']:.2f}")

        print(f"\n📦 거래량:")
        print(f"   현재: {latest['Volume']:,.0f}")
        print(f"   평균(20일): {latest['Volume_MA']:,.0f}")
        volume_ratio = latest['Volume'] / latest['Volume_MA'] if latest['Volume_MA'] > 0 else 0
        print(f"   비율: {volume_ratio:.2f}x")

        print(f"\n🎯 분석 신호:")
        print(f"   RSI 신호: {self.get_signal_strength(latest['RSI'])}")
        print(f"   추세 신호: {self.get_trend_signal(latest['Close'], latest['SMA_20'], latest['SMA_50'])}")
        print(f"   MACD 신호: {self.get_macd_signal(latest['MACD'], latest['MACD_Signal'], latest['MACD_Histogram'])}")
        print(f"   볼린저 밴드: {self.get_bollinger_signal(latest['Close'], latest['BB_Upper'], latest['BB_Lower'], latest['BB_Middle'])}")

        print(f"\n💡 종합 의견:")
        self.print_summary(latest)

        print(f"\n⏰ 분석 시간: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print("="*70)
        print("\n⚠️  이 분석은 정보 제공 목적이며 투자 권유가 아닙니다.")
        print("    투자 결정은 본인의 판단과 책임하에 하시기 바랍니다.\n")

    def print_summary(self, latest):
        """종합 의견 출력"""
        signals = []

        # RSI 신호
        if latest['RSI'] < 30:
            signals.append("매수")
        elif latest['RSI'] > 70:
            signals.append("매도")

        # 추세 신호
        if latest['Close'] > latest['SMA_20'] > latest['SMA_50']:
            signals.append("매수")
        elif latest['Close'] < latest['SMA_20'] < latest['SMA_50']:
            signals.append("매도")

        # MACD 신호
        if latest['MACD'] > latest['MACD_Signal'] and latest['MACD_Histogram'] > 0:
            signals.append("매수")
        elif latest['MACD'] < latest['MACD_Signal'] and latest['MACD_Histogram'] < 0:
            signals.append("매도")

        # 종합 판단
        buy_signals = signals.count("매수")
        sell_signals = signals.count("매도")

        if buy_signals > sell_signals:
            print(f"   🟢 매수 신호 우세 ({buy_signals}/{len(signals)})")
            print(f"   상승 추세가 강하며, 기술적 지표들이 긍정적입니다.")
        elif sell_signals > buy_signals:
            print(f"   🔴 매도 신호 우세 ({sell_signals}/{len(signals)})")
            print(f"   하락 추세가 감지되며, 주의가 필요합니다.")
        else:
            print(f"   🟡 중립 ({buy_signals} 매수 / {sell_signals} 매도)")
            print(f"   명확한 방향성이 없으므로, 추가 관찰이 필요합니다.")

    def export_to_csv(self, filename: str = None):
        """데이터를 CSV로 내보내기"""
        if self.df is None:
            return

        if filename is None:
            filename = f"{self.symbol}_analysis_{datetime.now().strftime('%Y%m%d')}.csv"

        self.df.to_csv(filename)
        print(f"\n💾 데이터가 {filename}에 저장되었습니다.")


def main():
    parser = argparse.ArgumentParser(
        description='주식 기술적 분석 도구',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
사용 예시:
  python stock_analysis_simple.py AAPL
  python stock_analysis_simple.py TSLA --period 6mo
  python stock_analysis_simple.py 005930.KS --export
  python stock_analysis_simple.py NVDA --period 1y --export data.csv

한국 주식 심볼:
  - 삼성전자: 005930.KS
  - SK하이닉스: 000660.KS
  - NAVER: 035420.KS
  - 카카오: 035720.KS
        """
    )

    parser.add_argument('symbol', help='주식 심볼 (예: AAPL, TSLA, 005930.KS)')
    parser.add_argument('--period', default='3mo',
                       help='분석 기간 (1mo, 3mo, 6mo, 1y, 2y, 5y, max) [기본값: 3mo]')
    parser.add_argument('--export', nargs='?', const=True, default=False,
                       help='CSV 파일로 내보내기')

    args = parser.parse_args()

    # 분석 실행
    analyzer = TechnicalAnalyzer(args.symbol, args.period)

    print(f"\n📡 {args.symbol} 데이터를 가져오는 중...")

    if not analyzer.fetch_data():
        sys.exit(1)

    print("📊 기술적 지표를 계산하는 중...")
    analyzer.calculate_indicators()

    # 결과 출력
    analyzer.print_analysis()

    # CSV 내보내기
    if args.export:
        filename = args.export if isinstance(args.export, str) else None
        analyzer.export_to_csv(filename)


if __name__ == "__main__":
    main()
