import threading
import pandas as pd
import json
from scipy.stats import linregress
import numpy as np
import websocket
import pickle
import time
import concurrent.futures
import datetime
import pygame
from plyer import notification
from kivy.resources import resource_find
import os


class DataBase:
    def __init__(self, data = None, file=None):
        try:
            from android.storage import app_storage_path
            STORAGE_DIR = app_storage_path()
        except ImportError:
            STORAGE_DIR = os.getcwd()
        self.data = data
        self.file = os.path.join(STORAGE_DIR, file) if file else None
        
    def store_symbols(self):
        try:
            with open(self.file, "w") as file:
                json.dump(self.data, file)
        except:
            pass
            
    def load_symbols(self):
        try:
            with open(self.file, "r") as file:
                data = json.load(file) 
            return data
        except:
           return
           # with open(self.file, "w") as file: 
                #file.write("")
                
    def store_settings(self):
        try:
            with open(self.file, "w") as file:
                json.dump(self.data, file)
        except:
            pass
            
    def load_settings(self):
        try:
            with open(self.file, "r") as file:
                data = json.load(file)
            return data
        except:
            return
            #with open(self.file, "w") as file:
                #file.write("")
                
    def load_dataframe(self):
        try:
            with open(self.file, "rb") as file:
                data = pickle.load(file)
            return data
        except:
           return
           # dict = {}
         #   with open(self.file, "wb") as file:
               # pickle.dump(dict, file)
              
                
    def store_dataframe(self):
        with open(self.file, "wb") as file:
            pickle.dump(self.data, file)

class GetCandles:
    def __init__(self):
        self.candle_cache = {}
        self.DERIV_API_URL = "wss://ws.binaryws.com/websockets/v3?app_id=1089"
        
    def fetch_candles(self,symbol, count, granularity):
        
        try:
            ws = websocket.create_connection(self.DERIV_API_URL)
        
            request = {
            "ticks_history": symbol,
            "end": "latest",
            "count": count,
            "style": "candles",
            "granularity": granularity
        }
            ws.send(json.dumps(request))
        
            response = json.loads(ws.recv())
            ws.close()
        
            candles = response["candles"]
            data = pd.DataFrame(candles)
            data['timestamp'] = pd.to_datetime(data['epoch'], unit='s')
            #self.signal_text_label["text"]="fetch 2"
        
            if 'volume' not in data.columns:
                data['volume'] = None
            
            return data[['timestamp', 'open', 'high', 'low', 'close', 'volume']]
        except Exception as e:
            print(f"Error fetching candles: {e}")
            return pd.DataFrame(columns=["timestamp", "open", "high", "low", "close", "volume"])
            
        
    def fetch_incremental_candles(self, symbol, granularity, max_candles_length=500):

        if symbol not in self.candle_cache:
            self.candle_cache[symbol] = {}

        if granularity not in self.candle_cache[symbol]:
            df = self.fetch_candles(symbol, max_candles_length, granularity)
            self.candle_cache[symbol][granularity] = df
            return df
        
        cached_df = self.candle_cache[symbol][granularity]

        if cached_df.empty:
            df = self.fetch_candles(symbol, max_candles_length, granularity)
            self.candle_cache[symbol][granularity] = df
            return df
        
        last_time = cached_df['timestamp'].iloc[-1]
        cached_df = cached_df.iloc[:-1]
        start_from = int(last_time.timestamp()) + 1

        try:
            ws = websocket.create_connection(self.DERIV_API_URL)
            request = {
                "ticks_history": symbol,
                "start": start_from,
                "end": "latest",
                "style": "candles",
                "granularity": granularity
            }
            ws.send(json.dumps(request))
            response = json.loads(ws.recv())
            ws.close()

            new_candles = response.get("candles", [])
            new_df = pd.DataFrame(new_candles)
            if new_df.empty:
                return cached_df
            
            new_df['timestamp'] = pd.to_datetime(new_df['epoch'], unit='s')
            new_df['volume'] = new_df.get('volume', None)

            updated_df = pd.concat([cached_df, new_df])
            updated_df.drop_duplicates(subset='timestamp', keep='last', inplace=True)

            if len(updated_df) > max_candles_length:
                updated_df = updated_df.iloc[-max_candles_length:]

            self.candle_cache[symbol][granularity] = updated_df.reset_index(drop=True)
            return updated_df
        
        except Exception as e:
            print(f"Fetch incremental error: {e}")
            return cached_df 

class Strategy:
    #RSI Indicator calculater
    def calculate_rsi(self,df, window=14):
        delta = df['close'].diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=window).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=window).mean()
        rs = gain / loss
        df['RSI'] = 100 - (100 / (1 + rs))
        return df

    #Bollinger Band Indicator calculater
    def calculate_bollinger_bands(self,df, window=20):
        df['BB_Mid'] = df['close'].rolling(window=window).mean()
        df['BB_Upper'] = df['BB_Mid'] + 2 * df['close'].rolling(window=window).std()
        df['BB_Lower'] = df['BB_Mid'] - 2 * df['close'].rolling(window=window).std()
        return df 
        
   
        
   
             
     # order_blocks detector function 
    def detect_order_blocks(self, df):
        order_blocks = []
        for i in range(2, len(df) - 1):
            if df['close'].iloc[i] > df['open'].iloc[i] and df['low'].iloc[i] <= df['low'].iloc[i - 1]:
                order_blocks.append({'type': 'bullish', 'price': df['low'].iloc[i], 'timestamp': df['timestamp'].iloc[i]})
            elif df['close'].iloc[i] < df['open'].iloc[i] and df['high'].iloc[i] >= df['high'].iloc[i - 1]:
                order_blocks.append({'type': 'bearish', 'price': df['high'].iloc[i], 'timestamp': df['timestamp'].iloc[i]})
        return order_blocks
        
    def detect_major_order_blocks(self, df, timeframe="M30"):
    
        if timeframe in ["M1"]:
            min_body_ratio = 0.3
            min_break_distance = 0.001
        elif timeframe in ["M5"]:
            min_body_ratio = 0.45 
            min_break_distance = 0.0017
            
        elif timeframe in ["M15", "M30"]:
            min_body_ratio = 0.5
            min_break_distance = 0.0023
         
        elif timeframe in ["H1", "H4"]:
            min_body_ratio = 0.55
            min_break_distance = 0.0025
        else:  
            min_body_ratio = 0.65
            min_break_distance = 0.005

        order_blocks = []

        for i in range(2, len(df) - 2):
            open_, close, high, low = df['open'].iloc[i], df['close'].iloc[i], df['high'].iloc[i], df['low'].iloc[i]
            prev_high, prev_low = df['high'].iloc[i - 1], df['low'].iloc[i - 1]

            body = abs(close - open_)
            candle_range = high - low
            body_ratio = body / candle_range if candle_range != 0 else 0

       
            if body_ratio < min_body_ratio:
                continue

        # bullish OB at swing low
            if close > open_ and low <= prev_low:
                if df['high'].iloc[i+1] > high * (1 + min_break_distance):
                    order_blocks.append({
                        'type': 'bullish',
                        'price': low,
                        'timestamp': df['timestamp'].iloc[i]
                    })

        # bearish OB at swing high
            elif close < open_ and high >= prev_high:
                if df['low'].iloc[i+1] < low * (1 - min_break_distance):
                    order_blocks.append({
                        'type': 'bearish',
                        'price': high,
                        'timestamp': df['timestamp'].iloc[i]
                    })

        return order_blocks  
        
     # trendline detector   
    def detect_trendline(self, df, duration=100):
    
        if df.empty or len(df) < duration:
            return None   
        closing_prices = df['close'].iloc[-duration:].values
        time_values = np.arange(len(closing_prices)) 
        slope, _, _, _, _ = linregress(time_values, closing_prices)

        if slope > 0:
            trend = "UPTREND"
        elif slope < 0:
            trend = "DOWNTREND"
        else:
            trend = "SIDEWAYS"

        return trend
    
    def detect_trend_linear_regression(self,df, column='close', threshold=0):
        x = np.arange(len(df))
        y = df[column].values
        slope, intercept = np.polyfit(x, y, 1)

        if slope > threshold:
            return "UPTREND"
        elif slope < -threshold:
            return "DOWNTREND"
        else:
            return "RANGING"
        
    def detect_trend_moving_average(self,df, period=50):
        df['ma'] = df['close'].rolling(window=period).mean()

        if df['ma'].iloc[-1] > df['ma'].iloc[-5]:
            return "UPTREND"
        elif df['ma'].iloc[-1] < df['ma'].iloc[-5]:
            return "DOWNTREND"
        else:
            return "RANGING"
            
    # Trading logic
    def trading_logic(self, df, order_blocks, trend, price_tolerance=0.0001):
        #signal = 'HOLD'
        live_price = df['close'].iloc[-1]
        for ob in order_blocks:
            lower_bound = ob['price'] * (1 - price_tolerance)
            upper_bound = ob['price'] * (1 + price_tolerance)
            if lower_bound <= live_price <= upper_bound:
                # RSI Overbought/Oversold
                if df['RSI'].iloc[-1] < 10:
                    if trend == "UPTREND":
                        return 'BUY'
                elif df['RSI'].iloc[-1] > 90:
                    if trend == "DOWNTREND":
                        return 'SELL'
    
                # Bollinger Bands Breach
                if df['close'].iloc[-1] > df['BB_Upper'].iloc[-1]:
                    if trend == "DOWNTREND":
                        return 'SELL'
                elif df['close'].iloc[-1] < df['BB_Lower'].iloc[-1]:
                    if trend == "UPTREND":
                        return 'BUY'           
        return "HOLD"

class IntiateBot(threading.Thread):
    bot_intiated = False
    def __init__(self):
        super().__init__(daemon=True)
    
        self.granularity = 900
        self.count = 400
        self.primary_trendtimeframe = 3600
        self.secondary_trendtimeframe = 1800
        self.price_torelance = 0.005
        self.gen_signals = []
        self.bot_running = False
        self.stop_event = threading.Event()
        self.getcandle =  GetCandles()
        self.strategy = Strategy()
        self.time = None
        self.delay_time = 120
        self.data_frame = None
 
        self.df_loaded = False
        
        self.sound_path = "/storage/emulated/0/Sound1.mp3"
        
    def main(self, symbol, quote):
        
        cache = {}
        try:           
            settings = DataBase(file="settings.set").load_settings()
            cache = settings.copy()
            self.selected_time_range(cache["TimeFrame"])
            
            percent = cache["PriceTorelance"]
            self.time = cache["TimeFrame"]
            min = 0.0001
            max = 0.01
            step = (max - min) / (100 - 1) 
            result = min + (float(percent) - 1) * step
            print(result)
            
            self.price_torelance = result
            
        except Exception as e:
            print(e)
            
            
            self.selected_time_range("M15")
        granularity = self.granularity
        long_window = 10
        count = self.count + long_window

        try:
           trend = None
           self.bot_running = True
        
           with concurrent.futures.ThreadPoolExecutor() as executor:
                dataframe1 = executor.submit(self.getcandle.fetch_incremental_candles, symbol, granularity, count)
                dataframe2 = executor.submit(self.getcandle.fetch_incremental_candles,  symbol, self.secondary_trendtimeframe, count)

                df = dataframe1.result()
                self.data_frame = df.copy()
                df2 = dataframe2.result()
           
           
           
           #self.data_frame = self.getcandle.fetch_candles(symbol, count, granularity)
           entry_index = len(df)-1
           trend1 = self.strategy.detect_trendline(df)
           trend2 = self.strategy.detect_trendline(df2)
           trend3 = self.strategy.detect_trend_linear_regression(df)
           trend4 = self.strategy.detect_trend_linear_regression(df2)
           trend5 = self.strategy.detect_trend_moving_average(df)
           trend6 = self.strategy.detect_trend_moving_average(df2)

           if trend1 == trend2 == trend3 == trend4 == trend5 == trend6 == "UPTREND":
               trend = "UPTREND"
           elif trend1 == trend2 == trend3 == trend4 == trend5 == trend6 == "DOWNTREND":
               trend = "DOWNTREND"

           print(f"{trend}, {quote}")
           
           
           order_blocks = self.strategy.detect_major_order_blocks(df, timeframe=self.time)
           df = self.strategy.calculate_rsi(df, window=14)
           df = self.strategy.calculate_bollinger_bands(df, window=20)

           action = self.strategy.trading_logic(df, order_blocks, trend, float(self.price_torelance))

           live_price = df['close'].iloc[-1]
           last_candle_time = df['timestamp'].iloc[-1]
           
           #local_time = self.convert_unix_to_local(last_candle_time)
           #print(local_time)
           
           if action == "None" or action == "HOLD":
               
               pass
                   
           else:
               
               signal_list = []
               join_strings = f"{action} {quote} @{live_price} {self.time}"
               signal_list.append(join_strings)
               #self.main_screen.on_new_signal(join_strings)
               DataBase(data=signal_list, file="GenSignals.json").store_symbols()
               sound_path = resource_find("assets/Sound1.mp3")
               Notification().play_notification_sound(sound_path)
               print("pass1")
               now = datetime.datetime.now()
               now_str = now.isoformat()
               print("pass2")
               
               
              
               self.get_sl_tp_depedant(df, live_price, entry_index, action, symbol, quote, granularity)
               print("pass4")
               
               try:
                   cache_signals = []
                   data = DataBase(file="Signals.json").load_symbols()
                   cache_signals = data.copy()
                   cache_signals.append({"symbol":quote, "side":action, "price":live_price, "timestamp":now_str})
                   DataBase(data=cache_signals, file="Signals.json").store_symbols()
                   
                   print(cache_signals)
                   
               except Exception as e:
                   print("signal error", e)
                   cache_signals = []
                   cache_signals.append({"symbol":quote, "side":action, "price":live_price, "timestamp":now_str})
                   DataBase(data=cache_signals, file="Signals.json").store_symbols()
                   
                   
                   
                             
                             
                  
        except Exception as e:
            print("main error", e)
            
            pass
            
    def store_opentrade_data(self, df, entry_price,action, symbol, quote, granularity, entry_index, sl,tp):
        cache = {}
        try:
            data = DataBase(file="dataframe.pkl").load_dataframe()
            cache = data.copy()
            cache[f"{symbol}.{quote}.{granularity}.{entry_price}.{action}.{entry_index}.{sl}.{tp}"]=df
            DataBase(data=cache, file="dataframe.pkl").store_dataframe()
        except:
            cache[f"{symbol}.{quote}.{granularity}.{entry_price}.{action}.{entry_index}.{sl}.{tp}"]=df
            DataBase(data=cache, file="dataframe.pkl").store_dataframe()
            
    def load_update_opentrade_data(self):
        
        try:
           data = DataBase(file="dataframe.pkl").load_dataframe()
           for string, cached_df in (data.items()):
               last_time = cached_df['timestamp'].iloc[-1]
               cached_df = cached_df.iloc[:-1]
               start_from = int(last_time.timestamp()) + 1
               split_string = string.split(".")
               

               try:
                   ws = websocket.create_connection(self.DERIV_API_URL)
                   request = {
                       "ticks_history": split_string[0],
                       "start": start_from,
                       "end": "latest",
                       "style": "candles",
                       "granularity": int(split_string[2])
                   }
                   ws.send(json.dumps(request))
                   response = json.loads(ws.recv())
                   ws.close()

                   new_candles = response.get("candles", [])
                   new_df = pd.DataFrame(new_candles)
                   if new_df.empty:
                       return cached_df
            
                   new_df['timestamp'] = pd.to_datetime(new_df['epoch'], unit='s')
                   new_df['volume'] = new_df.get('volume', None)

                   updated_df = pd.concat([cached_df, new_df])
                   updated_df.drop_duplicates(subset='timestamp', keep='last', inplace=True)
                   data = {}
                   data[string]=updated_df
                   return data
               except:
                   return None
        except:
            return None

    def calculate_win_rate(self):
        win = 0
        loss = 0
        try:
            data = DataBase(file="winloss.json").load_symbols()
            for quote, result in (data.items()):
                if result == "win":
                    win += 1
                elif result == "loss":
                    loss += 1
            total = win + loss
            win_rate = int((win/total)*100)
            cache = {}
            setting = DataBase(file="settings.set").load_settings()
            cache = setting.copy()
            cache["win_rate"]=str(win_rate)
            DataBase(data=cache, file="settings.set").store_settings()
            return win_rate
        except:
            return None
            
                       
              
                           
    def store_signal_result_status(self):
        
        data = self.load_update_opentrade_data()
        if not data:
            return
        for string, df in (data.items()):
            data_string = string.split(".")
            result = self.bot.check_signal_result(df, int(data_string[5]), float(data_string[3]), float(data_string[7]), float(data_string[6]), data_string[4])
            temp = {}
            if result == "win" or result == "loss":
                try:
                    data = DataBase(file="winloss.json").load_symbols()
                    temp = data.copy()
                    temp[data_string[1]]=result
                    DataBase(data=temp, file="winloss.json").store_symbols()
                except:
                    temp = {}
                    temp[data_string[1]]=result
                    DataBase(data=temp, file="winloss.json").store_symbols()
            
    def get_sl_tp_depedant(self, df, entry_price, entry_index, action, symbol, quote, granularity):
        order_blocks = self.bot.detect_order_blocks(df)
        entry_ts = df["timestamp"].iloc[entry_index]
        ob = self.bot.pick_relevant_ob(order_blocks, action, entry_ts)
        self.get_tp_sl(df,entry_price, action, ob, symbol, quote, granularity, entry_index)   
            
    def get_tp_sl(self, df, entry_price, action, ob, symbol, quote, granularity, entry_index):
        tp, sl = self.bot.calculate_tp_sl_from_order_block(
            entry_price=entry_price,
            direction=action,
            ob_high=float(ob["high"]),
            ob_low=float(ob["low"]),
            rr_ratio=2.0,
            buffer_points=2
        )
        self.store_opentrade_data(df, entry_price,action, symbol, quote, granularity, entry_index, sl, tp)
        
        
    
    def start_bot(self, selected):
        cache = {}
        if selected == "Derived":
            derived = DataBase(file="Derived.json").load_symbols()
            cache = derived.copy()
        elif selected == "Forex":
            forex = DataBase(file="Forex.json").load_symbols()
            cache = forex.copy()
        elif selected == "Cryptocurrencies":
            Cryptocurrencies = DataBase(file="Cryptocurrencies.json").load_symbols()
            cache = Cryptocurrencies.copy()
        elif selected == "Commodities":
            commodities = DataBase(file="Commodities.json").load_symbols()
            cache = commodities.copy()
        elif selected == "All Market":
            all_symbols = DataBase(file="FxSymbols.json").load_symbols()
            cache = all_symbols.copy()
        elif selected == "Watchlist":
            try:
                watchlist = DataBase(file="Watchlist.json").load_symbols()
                cache = watchlist.copy()
            except:
                return
            
        while not self.stop_event.is_set():  # <-- stop when set
            for key, value in cache.items():
                if self.stop_event.is_set():
                    break
                self.main(value, key)
            time.sleep(self.delay_time)

    def run_bot(self):
        data = DataBase(file="selectedmarket.json").load_symbols()
        threading.Thread(
            target=self.start_bot,
            args=(data["selected"],),
            daemon=True
        ).start()

    def stop_bot(self):
        self.stop_event.set()
        
    def fetch_random_df(self):
        try:
            settings = DataBase(file="settings.set").load_settings()
            symbols = DataBase(file="FxSymbols.json").load_symbols()
            for key, value in (symbols.items()):
                if key == settings["symbol"]:
                    
                    df = self.getcandle.fetch_candles(value, 300, 900)
                    df.to_pickle('chart_dataframe.pkl')
        except Exception as e:
            print("fetch error", e)
            df = self.getcandle.fetch_candles("R_100", 300, 900)
            df.to_pickle('chart_dataframe.pkl')
            
        
    def run_random_df(self):
        threading.Thread(target=self.fetch_random_df, daemon=True).start()
                        
              
    
            
    def selected_time_range(self, time):
        if time == "M1":
            self.granularity = 60
            self.count = 500
            self.primary_trendtimeframe = 900
            self.secondary_trendtimeframe = 300
            self.progresss = 120
            self.delay_time = 250
        elif time == "M5":
            self.granularity = 300
            self.count = 500
            self.primary_trendtimeframe = 1800
            self.secondary_trendtimeframe = 900
            self.progresss = 300
            self.delay_time = 300
        elif time == "M15":
            self.granularity = 900
            self.count = 400
            self.primary_trendtimeframe = 3600
            self.secondary_trendtimeframe = 1800
            self.progresss = 400
            self.delay_time = 400
        elif time == "M30":
            self.granularity = 1800
            self.count = 400
            self.primary_trendtimeframe = 14400
            self.secondary_trendtimeframe = 3600
            self.progresss = 500
            self.delay_time = 500
        elif time == "H1":
            self.granularity = 3600
            self.count = 380
            self.primary_trendtimeframe = 86400
            self.secondary_trendtimeframe = 14400
            self.progresss = 600
            self.delay_time = 600
        elif time == "H4":
            self.granularity = 14400
            self.count = 350
            self.primary_trendtimeframe = 86400
            self.secondary_trendtimeframe = 14400
            self.progresss = 700
            self.delay_time = 700
        elif time == "D1":
            self.granularity = 86400
            self.count = 300
            self.primary_trendtimeframe = 86400
            self.secondary_trendtimeframe = 86400
            self.progresss = 3000
            self.delay_time = 3000 

class Notification:
    def play_notification_sound(self, sound_file):
        pygame.mixer.init()
        pygame.mixer.music.load(sound_file)
        pygame.mixer.music.play()
        
        
    def show_notification_message(self, info):
       # icon_path = resource_find("icon.png")
        notification.notify(
            title='Signal detected',
            message=info,
            app_name='Forex Bot',
            #app_icon=icon_path,
            timeout=15, 
            ticker='New notification',  
            toast=False 
        )
        
if __name__=="__main__":
    bot = IntiateBot() 
    bot.run_bot()       