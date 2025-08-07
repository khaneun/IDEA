from api.private_info import *
from api.public_info import *
import schedule
import json
import logging

logger = logging.getLogger()
logger.setLevel(logging.INFO)
formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')

stream_handler = logging.StreamHandler()
stream_handler.setFormatter(formatter)
logger.addHandler(stream_handler)

api_key = ""
api_secret = ""
api = XCoinAPI(api_key, api_secret)

total_krw_balance = 20000
payment_currency = "KRW"
plan = "09:00"

def main():
    # 보유한 코인 목록 조회 (KRW 제외)
    owned_coins = get_balance(api_key, api_secret)

    max_valued_coin = ''
    max_value = 0

    if owned_coins:
        for coin_name, coin_qty in owned_coins.items():
            # 코인 현재가 조회
            orderbook_list = json.loads(get_orderbook(coin_name, payment_currency))
            current_price = int(orderbook_list["data"]['bids'][0]['price'])

            # 평가금액 계산
            value = coin_qty * current_price

            if value > max_value:
                max_value = value
                max_valued_coin = coin_name

    # 보유한 코인이 없으면 BTC 매수
    if not max_valued_coin:
        max_valued_coin = 'BTC'

    # 가장 평가금액이 높은 코인을 5000원어치 매수
    orderbook_list = json.loads(get_orderbook(max_valued_coin, payment_currency))
    current_price = int(orderbook_list["data"]['bids'][0]['price'])
    unit = total_krw_balance / current_price
    unit = f"{unit:.4f}" # Bithumb 최소 주문 수량 정책 반영

    logger.info(f"Buying {max_valued_coin}: {unit} units at {current_price} KRW")

    # API 메시지 조립
    rgParams = {
        'endpoint': '/trade/market_buy',
        "payment_currency": "KRW",
        "order_currency": max_valued_coin,
        "units": unit
    }

    # 매수
    result = api.xcoinApiCall(rgParams['endpoint'], rgParams)
    logger.info(result)

def status_message():
    # 상태 확인 메시지 log
    logger.info("Running on the schedule at {}".format(plan))

# 실행 주기 설정
schedule.every(15).minutes.do(status_message)
schedule.every().day.at(plan).do(main)

if __name__ == "__main__":
    while True:
        schedule.run_pending()
        time.sleep(60)