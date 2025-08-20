from kivy.lang import Builder
from kivymd.app import MDApp
from kivymd.uix.button import MDRectangleFlatIconButton
from kivymd.uix.button import MDFlatButton
from kivymd.uix.button import MDTextButton
from kivy.uix.boxlayout import BoxLayout
from kivymd.uix.label import MDLabel
from kivymd.uix.screen import MDScreen
from kivymd.uix.boxlayout import MDBoxLayout
from kivymd.uix.navigationdrawer import MDNavigationDrawer
from kivymd.uix.list import MDList, OneLineIconListItem, IconLeftWidget
from kivy.metrics import dp
from kivymd.uix.list import OneLineRightIconListItem, IconRightWidget
from kivymd.uix.card import MDCard
from kivymd.uix.button import MDRaisedButton
from kivymd.uix.dialog import MDDialog
from kivymd.uix.slider import MDSlider
from kivymd.uix.selectioncontrol import MDCheckbox
from kivymd.uix.button import MDRoundFlatButton
from kivy.uix.popup import Popup
from kivymd.uix.gridlayout import MDGridLayout
from kivy.properties import StringProperty, BooleanProperty
from kivymd.uix.segmentedcontrol import MDSegmentedControl, MDSegmentedControlItem
from kivymd.uix.list import OneLineListItem
from kivymd.uix.scrollview import MDScrollView
from kivymd.theming import ThemeManager
from kivy.uix.image import Image
from kivy.utils import get_color_from_hex
from kivymd.uix.menu import MDDropdownMenu
from kivymd.uix.button import MDIconButton
from kivy.utils import platform
from kivy.clock import Clock
from kivymd.toast import toast
from kivy.core.window import Window
import threading
import os
import pandas as pd
import matplotlib.pyplot as plt
import feedparser
import socket
import pickle
import time
import json
import websocket
from scipy.stats import linregress
import numpy as np
import concurrent.futures
from datetime import datetime, timezone 
import datetime
import random
import pygame
from plyer import notification
import subprocess





KV = '''
ScreenManager:
    MainScreen:
    MarketScreen:
    WatchlistScreen:
    EditWatchlistScreen:
    StrategyScreen:

<MainScreen@Screen>:
    name: 'main'

    MDBottomNavigation:

        MDBottomNavigationItem:
            name: 'home'
            text: 'Home'
            icon: 'home'

            MDBoxLayout:
                theme_text_color: "Primary"
                orientation: 'vertical'

                MDTopAppBar:
                    title: "Forex Bot"
                    left_action_items: [["menu", lambda x: nav_drawer.set_state("toggle")]]
                    elevation: 4
                    theme_text_color: "Primary"
                    title_color: 1, 1, 1, 1

                MDBoxLayout:
                    id: chart_area
                    theme_text_color: "Primary"
                    size_hint_y: None
                    padding: 10
                    spacing: 10
                    height: "200dp"

                MDBoxLayout:
                    size_hint_y: None
                    spacing: 140
                    padding: [10, 5]
                    height: "120dp"
                    theme_text_color: "Primary"
                    adaptive_height: True
                    
                    MDCard:
                        orientation: 'vertical'
                        padding: 10
                        size_hint_x: None
                        size_hint_y: None
                        width: "170dp"
                        height: "100dp"
                        elevation: 3
                        theme_text_color: "Primary"
                        radius: [50]

                        MDLabel:
                            text: "Win Rate"
                            halign: 'center'
                            theme_text_color: 'Secondary'

                        MDLabel:
                            id: winrate
                            
                            halign: 'center'
                            bold: True

                    MDCard:
                        orientation: 'vertical'
                        padding: 10
                        spacing: 65
                        elevation: 3
                        pos_hint: {"center_x": 1}
                        size_hint_x: None
                        size_hint_y: None
                        width: "170dp"
                        height: "100dp"
                        theme_text_color: "Primary"
                        radius: [50]

                        MDBoxLayout:
                            id: toggle_box
                            orientation: 'horizontal'
                            size_hint_y: None
                            size_hint_x: None
                            height: "30dp"
                            width: "85dp"
                            padding: 13
                            spacing: 8
                            md_bg_color: 0, 1, 0, 1
                            radius: [30]
                            pos_hint: {"center_x": 0.5}
                            on_touch_down: if self.collide_point(*args[1].pos): root.start_bot_run()

                            MDIcon:
                                id: toggle_icon
                                icon: "play"
                                theme_text_color: "Custom"
                                text_color: 1, 1, 1, 1

                            MDLabel:
                                id: toggle_label
                                text: "Run Bot"
                                theme_text_color: "Custom"
                                text_color: 1, 1, 1, 1
                                valign: "middle"
                                halign: "left"

                        MDRectangleFlatIconButton:
                            id: symbol
                            text: "EURUSD"
                            icon: "currency-usd"
                            halign: "center"
                            pos_hint: {"center_x": 0.5}
                            on_release: root.show_symbols_dialog()
                MDLabel:
                    text: "Signals"
                    halign: "center"
                    text_color: 0.7, 0.1, 0.1, 0.1
                    
                    
                ScrollView:
                    size_hint_y: 20

                    MDList:
                        id: signal_list

                        

            MDNavigationDrawer:
                id: nav_drawer
                theme_text_color: "Primary"

                ScrollView:
                    MDList:
                        padding: 10
                        spacing: 5
                        
                        OneLineIconListItem:
                            text: "AI"
                            IconLeftWidget:
                                icon: "brain"


                        OneLineIconListItem:
                            text: "Strategy"
                            on_release: app.go_to_strategy()
                            IconLeftWidget:
                                icon: "chart-line"

                        OneLineIconListItem:
                            text: "Watchlist"
                            on_release: app.go_to_watchlist()
                            IconLeftWidget:
                                icon: "bookmark"

                        OneLineIconListItem:
                            text: "Market"
                            on_release: app.go_to_market()
                            IconLeftWidget:
                                icon: "store"

                        OneLineIconListItem:
                            text: "Portfolio"
                            IconLeftWidget:
                                icon: "briefcase"

                        OneLineIconListItem:
                            text: "Settings"
                           
                            IconLeftWidget:
                                icon: "cog"

                        OneLineIconListItem:
                            text: "About"
                            IconLeftWidget:
                                icon: "information"

                        OneLineIconListItem:
                            text: "Logout"
                            IconLeftWidget:
                                icon: "logout"

        MDBottomNavigationItem:
            name: 'signals'
            text: 'Signals'
            icon: 'star'

            MDBoxLayout:
                orientation: 'vertical'
                padding: 10
                spacing: 10

                MDBoxLayout:
                    id: header_row
                    size_hint_y: None
                    height: dp(56)
                    padding: dp(8), 0
                    spacing: dp(8)
                    md_bg_color: 0.12, 0.13, 0.15, 1
                    adaptive_height: True
                     
                    MDIconButton:
                        id: menu_button
                        icon: "dots-vertical"
                        user_font_size: "24sp"
                        theme_text_color: "Custom"
                        text_color: 1, 1, 1, 1
                        pos_hint: {"center_y": 0.5}
                        on_release: root.open_menu(self)
                       
                        
                    MDLabel:
                        text: "Signals"
                        halign: "left"
                        valign: "middle"
                        font_style: "H6"
                        theme_text_color: "Custom"
                        text_color: 0.93, 0.93, 0.93, 1
                        size_hint_x: 1  
                        
                 # Small summary bar (optional)
                MDBoxLayout:
                    size_hint_y: None
                    height: dp(42)
                    padding: dp(10), 0
                    spacing: dp(8)
                    md_bg_color: 0.10, 0.11, 0.12, 1

                    MDLabel:
                        id: summary_label
                        text: "0 signals"
                        halign: "left"
                        theme_text_color: "Secondary"
                ScrollView:
                    do_scroll_x: False

                    MDBoxLayout:
                        id: signals_container
                        orientation: "vertical"
                        padding: dp(10)
                        spacing: dp(10)
                        size_hint_y: None
                        height: self.minimum_height

        # Small bottom spacer
                Widget:
                    size_hint_y: None
                    height: dp(8)

                

                    

        MDBottomNavigationItem:
            name: 'news'
            text: 'News'
            icon: 'newspaper'
            on_tab_press: root.get_news()

            MDBoxLayout:
                orientation: 'vertical'
                padding: 10
                spacing: 10

                MDTopAppBar:
                    title: "Top News"
                    elevation: 4
                    theme_text_color: "Primary"
                    pos_hint: {"top": 1}

                MDBoxLayout:
                    size_hint_y: None
                    height: self.minimum_height

                    MDLabel:
                        text: ""
                        font_style: "H6"
                        halign: "center"
                        theme_text_color: "Custom"
                        text_color: 0.16, 0.20, 0.20, 1

                MDBoxLayout:
                    size_hint_y: None
                    height: "40dp"

                    MDFlatButton:
                        text: "Refresh"
                        icon: "refresh"
                        pos_hint: {"center_y": 0.8}
                        on_release: root.refresh_news()

                ScrollView:
                    MDList:
                        id: news_list
                
        MDBottomNavigationItem:
            name: 'settings'
            text: 'Settings'
            icon: 'cog'

            MDBoxLayout:
                orientation: 'vertical'

                MDTopAppBar:
                    title: "Settings"
                    elevation: 4
                    theme_text_color: "Primary"
                    pos_hint: {"top": 1}
                    size_hint_y: None
                    height: dp(56)

                ScrollView:
                    MDBoxLayout:
                        id: settings_content
                        orientation: 'vertical'
                        padding: dp(10)
                        spacing: dp(15)
                        adaptive_height: True
                        size_hint_y: None

                        MDCard:
                            orientation: 'horizontal'
                            size_hint_y: None
                            height: dp(65)
                            padding: dp(25)
                            ripple_behavior: True
                            md_bg_color: app.theme_cls.bg_dark

                            MDLabel:
                                text: "Theme"
                                halign: "left"
                                valign: "middle"
                                size_hint_x: 0.8

                            MDSwitch:
                                id: theme_switch
                                pos_hint: {"center_y": 0.4}
                                on_active: app.toggle_theme(self.active)

                        MDCard:
                            orientation: 'horizontal'
                            size_hint_y: None
                            height: dp(60)
                            padding: dp(10)
                            ripple_behavior: True
                            on_release: app.show_tolerance_slider()

                            MDLabel:
                                text: "Price Tolerance"
                                halign: "left"
                                valign: "middle"
                                size_hint_x: 0.9

                            MDIcon:
                                icon: "chevron-right"
                                size_hint_x: 0.1

                        MDCard:
                            orientation: 'horizontal'
                            size_hint_y: None
                            height: dp(60)
                            padding: dp(10)
                            ripple_behavior: True
                            on_release: root.show_timerange_dialog()

                            MDLabel:
                                id: time_range_label
                                text: "Choose Time Range"
                                halign: "left"
                                valign: "middle"
                                size_hint_x: 0.9

                            MDIcon:
                                icon: "chevron-right"
                                size_hint_x: 0.1


<CollapsibleSection>:
    orientation: 'vertical'
    padding: dp(10)
    spacing: dp(5)
    size_hint_y: None
    height: self.minimum_height

    MDCard:
        size_hint_y: None
        height: dp(60)
        ripple_behavior: True
        orientation: 'horizontal'
        padding: dp(10)
        on_release: root.toggle()

        MDLabel:
            id: section_label
            text: root.title
            halign: "left"
            valign: "middle"
            size_hint_x: 0.9

        MDIcon:
            id: icon
            icon: "chevron-down" if root.expanded else "chevron-right"
            size_hint_x: 0.1

    MDBoxLayout:
        id: content_box
        orientation: 'vertical'
        padding: dp(10)
        spacing: dp(5)
        size_hint_y: None
        height: self.minimum_height
        opacity: 1 if root.expanded else 0
        disabled: not root.expanded

<MarketScreen@Screen>:
    name: 'market'

    MDBoxLayout:
        orientation: 'vertical'

        MDTopAppBar:
            title: "Market"
            left_action_items: [["arrow-left", app.go_to_main]]
            elevation: 4
            md_bg_color: 0.15, 0.16, 0.18, 1
            pos_hint: {"top": 1}

        ScrollView:
            MDBoxLayout:
                id: market_layout
                orientation: 'vertical'
                padding: dp(10)
                spacing: dp(10)
                adaptive_height: True
                size_hint_y: None
                        
<WatchlistScreen@Screen>:
    name: 'watchlist'

    MDBoxLayout:
        orientation: 'vertical'

        MDTopAppBar:
            title: "Watchlist"
            left_action_items: [["arrow-left", app.go_to_main]]
            elevation: 4
            md_bg_color: 0.15, 0.16, 0.18, 1
            pos_hint: {"top": 1}
            
        ScrollView:
            MDList:
                id: watchlist_symbols
                
        MDCard:
            orientation: 'horizontal'
            size_hint_y: None
            height: dp(70)
            padding: dp(1)
            ripple_behavior: True
            on_touch_down: if self.collide_point(*args[1].pos): app.go_to_edit_watchlist()
                            

            MDIcon:
                id: add_symbol_icon
                icon: ""
                theme_text_color: "Primary"
                valign: "middle"
                halign: "center"
                

            MDLabel:
                id: add_symbol_label
                text: "+ Add Symbol"
                theme_text_color: "Primary"
                
                valign: "middle"
                halign: "center"
                
<EditWatchlistScreen@Screen>:
    name: "edit_watchlist"

    MDBoxLayout:
        orientation: 'vertical'
        size_hint_y: 0.98

        MDBoxLayout:
            orientation: 'horizontal'
            padding: "10dp"
            spacing: "10dp"
            size_hint_y: None
            height: "48dp"

            MDIconButton:
                icon: "arrow-left"
                on_release: app.go_to_watchlist()  
                theme_text_color: "Custom"
                text_color: 1, 0.3, 0.3, 1
                size_hint_x: None
                width: "48dp"

            MDTextField:
                id: search_field
                hint_text: "Search"
                on_text: root.filter_items(self.text)
                mode: "rectangle"
                size_hint_x: 1

        ScrollView:
            MDList:
                id: item_list
                
<StrategyScreen@Screen>:
    name: 'strategy'

    MDBoxLayout:
        orientation: 'vertical'

        MDTopAppBar:
            title: "Strategy"
            left_action_items: [["arrow-left", app.go_to_main]]
            elevation: 4
            md_bg_color: 0.15, 0.16, 0.18, 1
            pos_hint: {"top": 1} 
        
        ScrollView:
            MDList:
                id: strategy_list          
'''

class ForexBotApp(MDApp):
    def build(self):
        self.theme_cls.theme_style = "Dark"
        self.theme_cls.primary_palette = "BlueGray"
        self.last_back_press = 0
        self.screen_list = []
        self.main_screen = MainScreen()
        IntiateBot(self.main_screen)
        Window.bind(on_keyboard=self.on_back_button)
        return Builder.load_string(KV)
        
    
    def on_back_button(self, window, key, *args):
        if key in (27, 1001): 
            if self.root.current != "main":
                if len(self.screen_list) >=2:
                    self.root.current = self.screen_list[-2]
                    self.screen_list.pop(-1)
                    
                else:
                    
                    self.screen_list.clear()
                    self.root.current = "main"
                return True
            else:
               
                now = time.time()
                if now - self.last_back_press < 2:  
                    return False 
                else:
                    toast("Press back again to exit")
                    self.last_back_press = now
                    return True 
        return False  
        
   

    def go_to_main(self, *args):
        self.root.current = 'main'
        self.screen_list.append("main")

    def delete_all_signals(self, *args):
        print("Delete all signals logic here")

    def sort_signals(self, *args):
        print("Sort signals logic here")
    
    def go_to_market(self, *args):
        if WebSearch().is_connected():
            self.root.current = 'market'
            self.screen_list.append("market")
        else:
            self.internet_dialog = MDDialog(
                title="Error",
                text="No internet connection",
                buttons=[
                    MDFlatButton(
                        text="OK",
                        on_release=lambda x: self.internet_dialog.dismiss()
                    )
                ]
            )
            self.internet_dialog.open()
        
        
    def go_to_watchlist(self, *args):
        self.root.current = "watchlist"
        self.screen_list.append("watchlist")
        
        
    def go_to_edit_watchlist(self, *args):
        if WebSearch().is_connected():
            try:
                self._symbols = DataBase(file="FxSymbols.json").load_symbols()
                if not self._symbols:
                    return
            except:
                LoadSymbols().start_candle_fetch()
                return
            self.root.current = "edit_watchlist"
            self.screen_list.append("edit_watchlist")
        else:
            self.internet_dialog = MDDialog(
                title="Error",
                text="No internet connection",
                buttons=[
                    MDFlatButton(
                        text="OK",
                        on_release=lambda x: self.internet_dialog.dismiss()
                    )
                ]
            )
            self.internet_dialog.open()
                    
        
    def go_to_settings(self, *args):
        self.root.current = 'settings'
        self.screen_list.append("settings")
        
    def go_to_strategy(self, *args):
        self.root.current = "strategy"
        self.screen_list.append("strategy")
        
    
            

    def toggle_theme(self, is_dark):
        self.theme_cls.theme_style = "Light" if is_dark else "Dark"

    def show_tolerance_slider(self):
        percentage = f"{50}"
        try:
            settings = DataBase(file="settings.set").load_settings()
            percentage = f"{settings['PriceTorelance']}"
        except:
            percentage = f"{50}"
            
        self.slider_label = MDLabel(
            text=f"Tolerance: {percentage}%" ,
            halign="center",
            theme_text_color="Primary"
        )

        self.slider = MDSlider(
            min=0,
            max=100,
            value=float(percentage),
            step=0.5,
            size_hint_y=None,
            height="40dp"
        )

    # Bind the value change to a function that updates the label
        self.slider_label.text = f"Tolerance: {self.slider.value}%"
        self.slider.bind(value=self.update_slider_label)

        content = MDBoxLayout(
            orientation="vertical",
            padding="12dp",
            spacing="12dp",
            size_hint_y=None,
            height="100dp"
        )
        content.add_widget(self.slider_label)
        content.add_widget(self.slider)

        self.dialog = MDDialog(
            title="Price Tolerance (%)",
            type="custom",
            content_cls=content,
            buttons=[
                MDRaisedButton(
                    text="OK",
                    on_release=lambda x: self.dialog.dismiss()
                ),
            ],
        )
        self.dialog.open()

    def update_slider_label(self, instance, value):
        cache = {}
        try:
            data = DataBase(file="settings.set").load_settings()
            cache = data.copy()
        except:
            pass
        cache["PriceTorelance"]=round(value, 1)      
        self.slider_label.text = f"Tolerance: {round(value, 1)}%"
        DataBase(data=cache, file="settings.set").store_settings()

    

    
        
    

        
class MainScreen(MDScreen):
    
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.news_loaded = False 
        self.bot_running = False
        self.seconds = 0
        self.event = None
        self.signal_list = []
        self.lock = threading.Lock()
        self.bot = None
        self.enter = False
        self.delay = 0.5
        
      
        
        
    def on_kv_post(self, base_widget):
        
        # Menu items for three-dot menu
        menu_items = [
            {
                "viewclass": "OneLineListItem",
                "text": "Sort by time",
                "on_release": lambda x="sort_time": self.menu_action(x),
            },
            {
                "viewclass": "OneLineListItem",
                "text": "Delete all signals",
                "on_release": lambda x="delete_all": self.menu_action(x),
            },
        ]
        self.menu = MDDropdownMenu(
            items=menu_items,
            width_mult=3,
            max_height=dp(200),
        )

        # Internal state
        self.signals = []  # list of dicts: {'symbol','side','price','timestamp'}
        self.sort_desc = True


        # populate with sample items
        
        
        
    def open_menu(self, caller):
        # anchor the menu to the icon button that was tapped
        self.menu.caller = caller
        self.menu.open()

    def menu_action(self, action):
        # dismiss menu then handle action
        self.menu.dismiss()
        if action == "sort_time":
            self.toggle_sort()
        elif action == "delete_all":
            self.confirm_delete_all()

    # -----------------------
    # Signals management
    # -----------------------
    def populate_sample(self, *args):
        
        # create some sample signals
       
        self.signals = []
       
        try:
            data = DataBase(file="Signals.json").load_symbols()
            print(data)
            
            self.signals = data.copy()
            if self.signals:
                self.refresh_signals()
        except Exception as e:
            print(e)
            
      
        
    def restore_timestamp_format(self, timestamp):
        loaded_time = datetime.datetime.fromisoformat(timestamp)
        return loaded_time

    def refresh_signals(self):
        container = self.ids.signals_container
        container.clear_widgets()

    # Sort signals
        self.signals_sorted_temp = sorted(
            self.signals,
            key=lambda s: self.restore_timestamp_format(s["timestamp"]),
            reverse=self.sort_desc
    )

        self.signal_index = 0
        Clock.schedule_interval(self._add_next_signal, self.delay)  # every 50ms
        self.ids.summary_label.text = f"{len(self.signals)} signals • {'Newest first' if self.sort_desc else 'Oldest first'}"

    def _add_next_signal(self, dt):
        if self.signal_index >= len(self.signals_sorted_temp):
            return False  # Stop scheduling when done

        s = self.signals_sorted_temp[self.signal_index]
        card = self._build_signal_card(s)
        self.ids.signals_container.add_widget(card)
        self.signal_index += 1
        
  
    def _build_signal_card(self, s: dict):
        """Return an MDCard widget for a single signal entry."""
        
        card = MDCard(
            size_hint_y=None,
            height=dp(64),
            padding=dp(8),
            radius=[10],
            elevation=2,
            ripple_behavior=True
        )

        row = MDBoxLayout(orientation="horizontal", spacing=dp(10))

        # direction icon
        icon = MDIconButton(
            icon="arrow-up-bold-circle" if s["side"] == "BUY" else "arrow-down-bold-circle",
            user_font_size="22sp",
            pos_hint={"center_y": 0.5}
        )
        # colorize icon (green for buy, red for sell)
        if s["side"] == "BUY":
            icon.theme_text_color = "Custom"
            icon.text_color = get_color_from_hex("#26a69a")
        else:
            icon.theme_text_color = "Custom"
            icon.text_color = get_color_from_hex("#ef5350")

        row.add_widget(icon)

        # main info block
        info = MDBoxLayout(orientation="vertical")
        info.add_widget(MDLabel(text=f"{s['symbol']}  •  {s['side']}", halign="left", theme_text_color="Custom", text_color=(1,1,1,1)))
        ts_str = self.restore_timestamp_format(s["timestamp"]).strftime("%Y-%m-%d %H:%M")
        info.add_widget(MDLabel(text=f"{ts_str}  •  {s['price']}", halign="left", font_style="Caption", theme_text_color="Secondary"))
        row.add_widget(info)

        # spacer to push delete button to right
        row.add_widget(MDBoxLayout(size_hint_x=None, width=dp(8)))

        # per-item actions (delete)
        delete_btn = MDIconButton(
            icon="trash-can-outline",
            on_release=lambda btn, sig=s: self.delete_single_signal(sig),
            pos_hint={"center_y": 0.5}
        )
        row.add_widget(delete_btn)

        card.add_widget(row)
        return card

    def toggle_sort(self):
        self.sort_desc = not self.sort_desc
        self.delay = 0.05
        self.refresh_signals()

    def confirm_delete_all(self):
        # open confirmation dialog
        if hasattr(self, "delete_dialog") and self.delete_dialog:
            self.delete_dialog.dismiss()

        self.delete_dialog = MDDialog(
            title="Delete all signals?",
            text="This will remove all signals from the list.",
            buttons=[
                MDFlatButton(text="CANCEL", on_release=lambda x: self.delete_dialog.dismiss()),
                MDFlatButton(text="DELETE", on_release=lambda x: (self.delete_all_signals(), self.delete_dialog.dismiss()))
            ],
        )
        self.delete_dialog.open()

    def delete_all_signals(self):
        self.signals = []
        self.refresh_signals()
        DataBase(data=self.signals, file="Signals.json").store_symbols()

    def delete_single_signal(self, sig):
        # remove this signal and refresh UI
        try:
            self.signals.remove(sig)
            DataBase(data=self.signals, file="Signals.json").store_symbols()
        except ValueError:
            pass
        self.refresh_signals()
        self.delay = 0.01
        
        
        
                
    def on_enter(self):
        if WebSearch().is_connected():
            LoadSymbols().start_candle_fetch()
        Clock.schedule_once(self.show_chart, 5)
        Clock.schedule_once(self.show_winrate, 5)
        #Clock.schedule_once(self.signals, 0.1)
        Clock.schedule_once(self.time_label, 0.1)
        Clock.schedule_once(self.symbol_label, 0.1)
        Clock.schedule_once(self.check_internet_on_enter, 5)
        if not self.enter:
            Clock.schedule_once(self.populate_sample, 5)
            self.enter = True
        
        
    def symbol_label(self, *args):
        web = WebSearch()
        threading.Thread(target=web.check_online_offline, daemon=True).start()
        
        try:
            settings = DataBase(file="settings.set").load_settings()
            self.ids.symbol.text = settings["symbol"]
        except Exception as e:
            print("setting eeror", e)
            
    def check_internet_on_enter(self, *args):
        if WebSearch().is_connected():
            pass
        else:
            self.internet_dialog = MDDialog(
                title="Error",
                text="No internet connection",
                buttons=[
                    MDFlatButton(
                        text="OK",
                        on_release=lambda x: self.internet_dialog.dismiss()
                    )
                ]
            )
            self.internet_dialog.open()
        
        
    def show_chart(self, *args):
        
        chart_path = "/storage/emulated/0/kivy app/chart.png"
        if not os.path.exists(chart_path):
            try:
                df = pd.read_pickle('chart_dataframe.pkl')
                if df.empty:
                    
                    self.start_chart_loop()
                    return
            except Exception as e:
                print("dataframr error ", e)
                self.start_chart_loop()
                
                return
                
            fig, ax = plt.subplots(figsize=(35, 16))
            fig.patch.set_facecolor('#1e1e1e')  
            ax.set_facecolor('#1e1e1e')
            ax.plot(df['timestamp'], df['close'],linewidth=7, color='cyan')
            ax.set_title("Forex Price Chart", color='white')
            ax.set_xlabel("Timestamp", color='white')
            ax.set_ylabel("Close Price", color='white')
            ax.tick_params(axis='x', colors='white')
            ax.tick_params(axis='y', colors='white')
            ax.grid(False)
            plt.tight_layout()
            plt.savefig("chart.png", dpi=100, facecolor=fig.get_facecolor())
            plt.close()
        
        chart_area = self.ids.chart_area
        chart_area.clear_widgets()
        chart_area.add_widget(Image(source="chart.png"))
        self.start_chart_loop()
        
    
    def refresh_chart(self):
        try:
            df = pd.read_pickle('chart_dataframe.pkl')
            if df.empty:
                return
        except Exception:
            return

        fig, ax = plt.subplots(figsize=(35, 16))  # smaller figure for performance
        fig.patch.set_facecolor('#1e1e1e')
        ax.set_facecolor('#1e1e1e')

        ax.plot(df['timestamp'], df['close'], linewidth=2, color='cyan')

        ax.set_title("Forex Price Chart", color='white')
        ax.set_xlabel("Timestamp", color='white')
        ax.set_ylabel("Close Price", color='white')
        ax.tick_params(axis='x', colors='white')
        ax.tick_params(axis='y', colors='white')
        ax.grid(False)

        plt.tight_layout()
        plt.savefig("chart.png", dpi=100, facecolor=fig.get_facecolor())  # lower dpi = faster
        plt.close(fig)


    def create_image(self, *args):
        chart_area = self.ids.chart_area
        chart_area.clear_widgets()
        chart_area.add_widget(Image(source="chart.png"))


    def loop_chart(self, *args):
        threading.Thread(target=self.refresh_chart, daemon=True).start()
        Clock.schedule_once(lambda dt: self.create_image(), 0)


    def start_chart_loop(self):
        Clock.schedule_interval(self.loop_chart, 30)
        
    def refresh_news(self):
        self.news_loaded = False
        self.get_news()
        

    def get_news(self):
        if not self.news_loaded:
            self.schedule_load_news()
        

    def load_news_background(self):
        WebSearch().start_news(callback=self.display_news)

    def display_news(self, news_items):
        self.news_loaded = True
        news_list = self.ids.news_list
        news_list.clear_widgets()

        if not news_items:
            print("No news to display.")
            return

        for entry in news_items:
            title = entry.title
            summary = entry.summary
            item = OneLineRightIconListItem(
                text=title,
                on_release=lambda x, body=summary: self.show_full_news(body),
                divider="Full"
            )
            item.add_widget(IconRightWidget(icon="chevron-right"))
            news_list.add_widget(item)

    def schedule_load_news(self):
        Clock.schedule_once(lambda dt: self.load_news_background(), 0.1)
            
           

    def show_full_news(self, news_body):
        if hasattr(self, 'news_dialog') and self.news_dialog:
            self.news_dialog.dismiss()

        self.news_dialog = MDDialog(
            title="Full News",
            text=news_body,
            size_hint=(0.9, None),
            height="300dp",
        )
        self.news_dialog.open()
    
        
    def on_new_signal(self, *args):
        try:
            signal = DataBase(file="GetSignal").load_symbols()
            for i in signal:
                self.signal_list.append(i)
            self.signal_list.reverse()
        except:
            pass
       
        Clock.schedule_once(lambda dt: self.show_signals(), 0)
        

    def show_signals(self, *args):
        Clock.schedule_once(self.populate_sample, 5)
        new_list = self.ids.signal_list
        new_list.clear_widgets()

        for signal in self.signal_list:
            if "BUY" in signal: 
                color = "#00FF00"
                icon = "arrow-up-bold-circle"
            elif "SELL" in signal:
                color = "#FF4C4C"
                icon = "arrow-down-bold-circle"
            else:
                color = "#FFFFFF"
                icon = "help-circle"

            item = OneLineRightIconListItem(
                text=signal,
                theme_text_color="Custom",
                text_color=get_color_from_hex(color),
                divider="Full"
            )
            
            item.add_widget(
                IconRightWidget(
                    icon=icon,
                    theme_text_color="Custom",
                    text_color=get_color_from_hex(color)
                )
            )
          
            new_list.add_widget(item)
            
        Clock.schedule_once(lambda dt: new_list.do_layout(), 0)
        self.signal_list.reverse()
        

            
    def toggle_bot(self, selected=None):
        Clock.shedule_interval(self.on_new_signal, 5)
        if not self.bot_running:
            if WebSearch().is_connected():
                cache = {}
                cache["selected"]=selected
                DataBase(data=cache, file="selectedmarket.json").store_symbols()
                if platform == "android":
                    from android import AndroidService
                    service = AndroidService("Forex Bot running", "service.py")
                    service.start()
                else:
                    subprocess.Popen(["python", "service.py"])
                self.ids.toggle_label.text = "Stop Bot"
                self.ids.toggle_icon.icon = "stop"
                self.ids.toggle_box.md_bg_color = (1, 0, 0, 1)
                self.bot_running = True
                self.start_timer()
            else:
                self.bot_running = False
                self.internet_dialog = MDDialog(
                    title="Error",
                    text="No internet connection",
                    buttons=[
                        MDFlatButton(
                            text="OK",
                                   on_release=lambda x: self.internet_dialog.dismiss()
                        ),
                    ],
                )
                self.internet_dialog.open()
        else:
           
            self.cancel_run_dialog = MDDialog(
                title="Stop",
                text="Do you want to stop bot?",
                buttons=[
                    MDFlatButton(
                        text="cancel",
                               on_release=lambda x: self.cancel_run_dialog.dismiss()),
                    MDFlatButton(
                        text="Yes",
                               on_release=self.stop_run_bot
                    ),
                ],
            )
            self.cancel_run_dialog.open()
                     
            
    def stop_run_bot(self, *args):
        if platform == "android":
            from android import AndroidService
            service = AndroidService("Forex Bot running", "service.py")
            service.stop()
        else:
            import psutil
            for proc in psutil.process_iter(['pid', 'name']):
                if "service.py" in proc.info['name']:
                    proc.kill()
        # if self.bot:
        #     self.bot.stop_bot()  # stop the running thread
        #     self.bot = None

        self.ids.toggle_label.text = "Run Bot"
        self.ids.toggle_icon.icon = "play"
        self.ids.toggle_box.md_bg_color = (0, 1, 0, 1)
        self.bot_running = False
        self.cancel_run_dialog.dismiss()  

    def show_currencies_dialog(self):
        items = ["Watchlist", "Forex", "Derived", "Cryptocurrencies", "Commodities", "All Market"]
        list_view = MDList()
        for i in items:
            item = OneLineListItem(text=i)
            item.bind(on_release=lambda x, text=i: self.set_market(text))
            list_view.add_widget(item)

        scroll = MDScrollView(size_hint_y=None, height=dp(200))  # Add this
        scroll.add_widget(list_view)

        self.dialog = MDDialog(
            title="Select Market to run",
            type="custom",
            content_cls=scroll,
            size_hint_y=None,
            height=dp(200),
        )
        self.dialog.open()
        
    def set_market(self, selected):
        self.toggle_bot(selected)
        self.dialog.dismiss()
        
    def start_bot_run(self):
       # self.signals()
        if not self.bot_running:
            self.show_currencies_dialog()
        else:
            self.toggle_bot()
            self.stop_timer()
            self.reset_timer()
            
    def update_time(self, dt):
        self.seconds += 1
        hours = self.seconds // 3600
        minutes = (self.seconds % 3600) // 60
        seconds = self.seconds % 60
        self.ids.toggle_label.text = f"Stop Bot\n{hours:02d}:{minutes:02d}:{seconds:02d}"

    def start_timer(self):
        if not self.event:
            self.event = Clock.schedule_interval(self.update_time, 1)

    def stop_timer(self):
        if self.event:
            self.event.cancel()
            self.event = None

    def reset_timer(self):
        self.stop_timer()
        self.seconds = 0
        
    def time_label(self, *args):
        try:
            
            data = DataBase(file="settings.set").load_settings()
            self.ids.time_range_label.text = f"Time Range: {data['TimeFrame']}"
            
        except Exception as e:
            print(e)
       

    def show_timerange_dialog(self):
       
            
        items = ["M1", "M5", "M15", "M30", "H1", "H4", "D1"]        
        list_view = MDList()
        for i in items:
            item = OneLineListItem(text=i)
            item.bind(on_release=lambda x, text=i: self.set_timerange(text))
            list_view.add_widget(item)

        scroll = MDScrollView(size_hint_y=None, height=dp(300))  # Add this
        scroll.add_widget(list_view)

        self.dialog = MDDialog(
            title="Select Time Range",
            type="custom",
            content_cls=scroll,
            size_hint_y=None,
            height=dp(300),
        )
        self.dialog.open()
        
    
        
    def set_timerange(self, selected):
        cache = {}
        try:
            data = DataBase(file="settings.set").load_settings()
            cache = data.copy()
        except:
            pass
        cache["TimeFrame"]=selected
        DataBase(data=cache, file="settings.set").store_settings()
        self.ids.time_range_label.text = f"Time Range: {selected}"
        self.dialog.dismiss()
        
    def show_symbols_dialog(self):
        
       
        self.list_view = MDList()
        self.symbols_generator = self.generate_symbols()

        scroll = MDScrollView(size_hint_y=None, height=dp(400))
        scroll.add_widget(self.list_view)

        self.dialog = MDDialog(
            title="Select symbol to show chart",
            type="custom",
            buttons=[
                    MDFlatButton(
                        text="cancel",
                        on_release=lambda x: self.dialog.dismiss())
                    ],
            content_cls=scroll,
            size_hint_y=None,
            height=dp(500),
        )
        self.dialog.open()

        # Start populating gradually
        Clock.schedule_interval(self.add_next_symbol, 0.01)


    def generate_symbols(self):
        try:
            self.symbols = DataBase(file="FxSymbols.json").load_symbols()
        except:
            if WebSearch().is_connected():
                loadSymbols = LoadSymbols()
                loadSymbols.start_candle_fetch()
                self.symbols = DataBase(file="FxSymbols.json").load_symbols()
            else:
                self.symbols = {}
       
            
        for key, value in (self.symbols.items()):
            yield key


    def add_next_symbol(self, dt):
        try:
            key = next(self.symbols_generator)
            item = OneLineListItem(text=key)
            item.bind(on_release=lambda x, text=key: self.set_symbol(text))
            self.list_view.add_widget(item)
        except StopIteration:
            return False  # Stop the Clock scheduling


    def set_symbol(self, selected):
        if not WebSearch().is_connected():
            self.internet_dialog = MDDialog(
                title="Error",
                text="No internet connection",
                buttons=[
                    MDFlatButton(
                        text="OK",
                        on_release=lambda x: self.internet_dialog.dismiss()
                    )
                ]
            )
            self.internet_dialog.open()
               
        else:
            cache = {}
            self.ids.symbol.text = selected
            try:
                settings = DataBase(file="settings.set").load_settings()
                cache = settings.copy()
                cache["symbol"]=selected
                DataBase(data=cache, file="settings.set").store_settings()
            except:
                cache["symbol"]=selected
                DataBase(data=cache, file="settings.set").store_settings()   
            if hasattr(self, "dialog"):
                self.dialog.dismiss()
            try:
                symbols = DataBase(file="FxSymbols.json").load_symbols()
                if not symbols:
                    return
                for key, value in (symbols.items()):
                    if key == selected:
                        
                        threading.Thread(target=self.store_chart_data, args=(value, ), daemon=True).start()
            except:
                pass
                        
                
    def store_chart_data(self, value):
        candles = GetCandles()                      
        df = GetCandles().fetch_candles(value, 300, 900)
        df.to_pickle('chart_dataframe.pkl')
        Clock.schedule_once(lambda dt: self.show_chart(), 4)
        
                   
    def show_winrate(self, *args):
        bot = IntiateBot()
        win_rate = bot.calculate_win_rate()
        threading.Thread(target=bot.store_signal_result_status, daemon=True).start()
        if win_rate:
            self.ids.winrate.text = f"{win_rate}%"
        else:
            self.ids.winrate.text = "0%"
    
      
    def close_drawer(self):
        self.root.ids.nav_drawer.set_state("close")
        
        
class EditWatchlistScreen(MDScreen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self._symbols = {}
        self.cached_symbols = {}
        self.all_symbols = {}
        self.screen_open = False
        self.items_data = []
        self.index = 0

    def on_pre_enter(self, *args):
        
        try:
            self._symbols = DataBase(file="FxSymbols.json").load_symbols()
            
        except Exception as e:
            print(e)
            if WebSearch().is_connected():
                loadSymbols = LoadSymbols()
                loadSymbols.start_candle_fetch()
                self._symbols = DataBase(file="FxSymbols.json").load_symbols()
            else:
                self._symbols = {}
            
            
            

        try:
            watchlist = DataBase(file="Watchlist.json").load_symbols()
            if not isinstance(watchlist, dict):
                watchlist = {}

            if not watchlist:
                self.items_data = list(self._symbols.keys())
                #print("Watchlist is empty, using all symbols.")
            else:
                for symbol, element in self._symbols.items():
                    if symbol not in watchlist:
                        self.cached_symbols[symbol] = element

                        self.items_data = list(self.cached_symbols.keys())
                        #print("Cached symbols loaded:", self.items_data)

        except Exception as e:
            print("Error loading watchlist:", e)
            self.items_data = list(self._symbols.keys())
            
            
            
            
            
            
       
        if not self.screen_open:
            self.populate_items(incremental=True)

    def populate_items(self, incremental=False):
        
        self.ids.item_list.clear_widgets()

        if incremental:
            self.index = 0
            Clock.schedule_interval(self.add_next_item, 0.02)  # Lower interval for smoother population
        else:
            for name in self.items_data:
                self.ids.item_list.add_widget(self.create_item(name))

    def add_next_item(self, dt):
        if self.index < len(self.items_data):
            label = self.items_data[self.index]
            self.ids.item_list.add_widget(self.create_item(label))  # <-- FIXED!
            self.index += 1
        else:
            self.screen_open = True
            return False  # Stop the clock

    def create_item(self, text):
        list_item = OneLineRightIconListItem(text=text)
        icon = IconRightWidget(icon="plus")
        icon.on_release = lambda item=list_item, name=text: self.remove_item(item, name)
        list_item.add_widget(icon)
        return list_item

    def remove_item(self, item, name):
        cache = {}

        if self.ids.item_list.children.__contains__(item):
            self.ids.item_list.remove_widget(item)

        self._symbols.pop(name, None)

        try:
        # Load current watchlist
            watchlist = DataBase(file="Watchlist.json").load_symbols()
            if watchlist:
                cache = watchlist.copy()  # Safely copy it

        # Load all symbols
            all_symbols = DataBase(file="FxSymbols.json").load_symbols()
            if all_symbols and name in all_symbols:
                cache[name] = all_symbols[name]  # Add back to cache

        # Store updated watchlist
            DataBase(data=cache, file="Watchlist.json").store_symbols()

        except Exception as e:
           # print(f"Error updating watchlist: {e}")
            DataBase(data=cache, file="Watchlist.json").store_symbols()
            
            
           
            

    def filter_items(self, search_text):
        self.ids.item_list.clear_widgets()
        for name in self.items_data:
            if search_text.lower() in name.lower():
                self.ids.item_list.add_widget(self.create_item(name))
    
    
        
class WatchlistScreen(MDScreen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.initialized = False
        self.dialog = None
        self.dont_ask_again = False
        self.cached_watchlist = {}

        try:
            watchlist = DataBase(file="Watchlist.json").load_symbols()
            self.cached_watchlist = watchlist.copy()
        except:
            DataBase(data=self.cached_watchlist, file="Watchlist").store_symbols()
            self.cached_watchlist = {} 
        

    def on_enter(self):
        if not self.initialized:
            self.initialized = True
            self.populate_watchlist(incremental=True)

    def populate_watchlist(self, incremental=False):
        self.ids.watchlist_symbols.clear_widgets()
        if incremental:
            self.symbol_items = list(self.cached_watchlist.items())
            self.index = 0
            Clock.schedule_interval(self.add_next_item, 0.01)
        else:
            for label, code in self.cached_watchlist.items():
                self.add_watchlist_item(label)

    def add_next_item(self, dt):
        if self.index < len(self.symbol_items):
            label, code = self.symbol_items[self.index]
            self.add_watchlist_item(label)
            self.index += 1
        else:
            return False  # Stop the Clock

    def add_watchlist_item(self, label):
        item = OneLineRightIconListItem(text=label)
        icon = IconRightWidget(icon="delete")
        icon.on_release = lambda item=item: self.confirm_remove_item(item, label)
        
        item.add_widget(icon)
        self.ids.watchlist_symbols.add_widget(item)
        
    def confirm_remove_item(self, item, name):
        if self.dont_ask_again:
            self.remove_item(item, name)
            return

        checkbox = MDCheckbox()
        checkbox.bind(active=self.set_dont_ask)

        self.dialog = MDDialog(
            title="Confirm Delete",
            text=f"Are you sure you want to remove {name}?",
            buttons=[
                MDFlatButton(text="CANCEL", on_release=lambda x: self.dialog.dismiss()),
                MDFlatButton(text="OK", on_release=lambda x: self.remove_item(item, name)),
            ],
        )

        self.dialog.type = "custom"
        self.dialog.content_cls = Builder.load_string('''
BoxLayout:
    orientation: "horizontal"
    spacing: "10dp"
    size_hint_y: None
    height: "48dp"

    MDCheckbox:
        id: confirm_check
        on_active: app.root.get_screen("edit_watchlist").set_dont_ask(self.active)

    MDLabel:
        text: "Don't ask again"
        valign: "center"
''')

        self.dialog.open()

    def set_dont_ask(self, value):
        self.dont_ask_again = value
        
    def remove_item(self, item, name):
        self.ids.watchlist_symbols.remove_widget(item)
        self.cached_watchlist.pop(name)
        DataBase(data=self.cached_watchlist, file="Watchlist.json").store_symbols()
        if self.dialog:
            self.dialog.dismiss()

    def on_refresh(self, *args):
        # Simulate a refresh (you can later connect to actual data change)
        Clock.schedule_once(self.finish_refresh, 1.2)

    def finish_refresh(self, dt):
        # Add a new dummy symbol to simulate update
        new_key = f"New Volatility {len(self.derived_symbols) + 1}"
        self.derived_symbols[new_key] = f"R_{len(self.derived_symbols) + 1}"
        self.populate_watchlist()
        self.ids.refresh_layout.refresh_done()  # Stop refresh animation
        

        
    
class CollapsibleSection(MDBoxLayout):
    title = StringProperty()
    expanded = BooleanProperty(False)

    def toggle(self):
        self.expanded = not self.expanded
        self.ids.icon.icon = "chevron-down" if self.expanded else "chevron-right"
        self.ids.content_box.opacity = 1 if self.expanded else 0
        self.ids.content_box.disabled = not self.expanded        

    
class MarketScreen(MDScreen):
    def on_pre_enter(self):
        derived_symbols = []
        forex = []
        Commodities = []
        cryptocurrencies = []
        all_symbols = []
        sections = {}
        
        try:
            if WebSearch().is_connected():
                loadSymbols = LoadSymbols()
                loadSymbols.start_candle_fetch()
            
        
            db1 = DataBase(file="Derived.json").load_symbols()
            db2 = DataBase(file="Cryptocurrencies.json").load_symbols()
            db3 = DataBase(file="Commodities.json").load_symbols()
            db4 = DataBase(file="Forex.json").load_symbols()
            db5 = DataBase(file="FxSymbols.json").load_symbols()
            for key, value in (db1.items()):
                derived_symbols.append(key)
            sections["Derived"]=derived_symbols
            
            for key, value in (db4.items()):
                forex.append(key)
            sections["Forex"]=forex
            
            for key, value in (db3.items()):
                Commodities.append(key)
            sections["Commodities"]=Commodities
            
            for key, value in (db2.items()):
                cryptocurrencies.append(key)
            sections["Cryptocurrencies"]=cryptocurrencies
            
                       
            
            for key, value in (db5.items()):
                all_symbols.append(key)
            sections["All Symbols"]=all_symbols
            
        except FileNotFoundError:
            self.internet_dialog = MDDialog(
                title="Error",
                text="No Symbols, check internet",
                buttons=[
                    MDFlatButton(
                        text="OK",
                        on_release=lambda x: self.internet_dialog.dismiss()
                    )
                ]
            )
            self.internet_dialog.open()
               
            
        except Exception as e:
            self.internet_dialog = MDDialog(
                title="Error",
                text="No internet connection",
                buttons=[
                    MDFlatButton(
                        text="OK",
                        on_release=lambda x: self.internet_dialog.dismiss()
                    )
                ]
            )
            self.internet_dialog.open()
            
        # Prevent re-adding if already populated
        layout = self.ids.market_layout
        if layout.children:
            return

        

        for title, items in (sections.items()):
            section = CollapsibleSection(title=title)
            section.expanded = True  # Start expanded
            section.ids.icon.icon = "chevron-down"
            section.ids.content_box.opacity = 1
            section.ids.content_box.disabled = False

            for item in items:
                label = MDLabel(
                    text=item,
                    halign="left",
                    theme_text_color="Hint",
                    size_hint_y=None,
                    height=dp(40)
                )
                section.ids.content_box.add_widget(label)
            layout.add_widget(section) 

       

# --- Selectable Item Widget ---
class StrategyListItem(BoxLayout):
    strategy_name = StringProperty()
    strategy_description = StringProperty()

    def __init__(self, parent_screen=None, **kwargs):
        super().__init__(**kwargs)
        self.parent_screen = parent_screen
        self.orientation = "horizontal"
        self.size_hint_y = None
        self.height = "48dp"
        self.padding = [10, 0, 10, 0]

        # Strategy name
        self.label = MDTextButton(
            text=self.strategy_name,
            font_style="Body1",
            on_release=self.show_description
        )
        self.add_widget(self.label)

        self.add_widget(BoxLayout())  # Spacer

        # Select/Activated button
        self.button = MDTextButton(
            text="Select",
            theme_text_color="Secondary",
            font_style="Caption",
            on_release=self.toggle_button
        )
        self.add_widget(self.button)

    def toggle_button(self, *args):
        # Only change if this is not already active
        if self.button.text != "Activated":
            if self.parent_screen:
                self.parent_screen.activate_button(self)
                print(self.parent_screen.get_active_strategy())
                

    def activate(self):
        """Mark this item as active"""
        self.button.text = "Activated"
        self.button.theme_text_color = "Custom"
        self.button.text_color = (0, 1, 0, 1)

    def deactivate(self):
        """Mark this item as inactive"""
        self.button.text = "Select"
        self.button.theme_text_color = "Secondary"
        self.button.text_color = (1, 1, 1, 1)

    def show_description(self, *args):
        popup = Popup(
            title=self.strategy_name,
            content=MDLabel(
                text=self.strategy_description,
                padding=[20, 20],
                halign="left"
            ),
            size_hint=(0.9, 0.4),
        )
        popup.open()
        
        
class StrategyScreen(MDScreen):
    def on_kv_post(self, base_widget):
        strategy_list = self.ids.strategy_list
        
        self.active_item = None  # Track currently active item
        self.strategies = {
    "Breakout Strategy": "Traders identify key levels of support or resistance and enter trades when price breaks out.",
    "Trend Following": "This strategy follows the direction of the market trend, buying in uptrends and selling in downtrends.",
    "Mean Reversion": "Prices are expected to return to an average value over time; trades are made accordingly.",
    "Scalping": "Traders take advantage of small price movements, usually entering and exiting trades quickly.",
    "News Trading": "This strategy is based on economic news releases and high-impact events.",
}
         

        for name, description in self.strategies.items():
            item = StrategyListItem(
                strategy_name=name,
                strategy_description=description,
                parent_screen=self
            )
            strategy_list.add_widget(item)
         
       
        
        
        try:
            data = DataBase(file="settings.set").load_settings()
            last_active = data["Strategy"]
            print(last_active)
            

            if last_active and last_active in self.strategies:
            # Find the item that matches the saved name
                for child in strategy_list.children:
                    if child.strategy_name == last_active:
                        self.activate_button(child)
                        break
            else:
                
            # Default to first item if no saved data
                first_item = strategy_list.children[-1]
                self.activate_button(first_item)
        except Exception as e:
            print(e)
            
            first_item = strategy_list.children[-1]
            self.activate_button(first_item)
        
        
        

    def activate_button(self, item):
        """Deactivate previous and activate new item"""
        cache = {}
        if self.active_item:
            self.active_item.deactivate()
        self.active_item = item
        self.active_item.activate()
        try:
            data = DataBase(file="settings.set").load_settings()
            cache = data
            cache["Strategy"]=item.strategy_name
            DataBase(data=cache, file="settings.set").store_settings()
        except Exception as e:
            print(e)
            
            
            
            
            
        
        

    def get_active_strategy(self):
        """Return name & description of active strategy"""
        if self.active_item:
            return {
                "name": self.active_item.strategy_name,
                "description": self.active_item.strategy_description
            }
        
        return None                            
                     
                                   
      
       
class WebSearch:
    def __init__(self):
        self.rss_url = "https://www.fxstreet.com/rss/news"
        self.feed = None

    def is_connected(self):  
        try:  
            socket.create_connection(("8.8.8.8", 53), timeout=3)  # Google's DNS  
            return True  
        except OSError:  
            return False
            
    def check_online_offline(self):
        while True:
            if self.is_connected:
                IntiateBot().run_random_df()
                time.sleep(30)
                   

    def fetch_news(self):  
        print("Fetching news...")  
        try:  
            if self.is_connected():  
                feed = feedparser.parse(self.rss_url)  
                if feed.entries:  
                    self.feed = feed.entries  
                    with open('newsfeed.pkl', 'wb') as f:  
                        pickle.dump(self.feed, f)  
                    print("Online news fetched and saved.")  
                else:  
                    print("RSS feed returned no entries.")  
            else:  
                with open('newsfeed.pkl', 'rb') as f:  
                    self.feed = pickle.load(f)  
                print("Offline news loaded from pickle.")  
        except Exception as e:  
            print("Failed to load news:", e)  

    def start_news(self, callback):  
        def run():  
            self.fetch_news()  
            Clock.schedule_once(lambda dt: callback(self.feed))  # return feed to GUI thread  
        threading.Thread(target=run, daemon=True).start()

 
               
class LoadSymbols:
    def __init__(self):
        self.DERIV_API_URL = "wss://ws.binaryws.com/websockets/v3?app_id=1089"
        
        
        self.derived_symbols = {}
        self.forex = {}
        self.Commodities = {}
        self.cryptocurrencies = {}
        self.all_symbols = {}
        self.watchlist = {}
        
    def on_message(self, ws, message):
        data = json.loads(message)
    
        if "active_symbols" in data:
            forex = [symbol for symbol in data["active_symbols"] if symbol["market"] == "forex"]
            crypto = [symbol for symbol in data["active_symbols"] if symbol["market"] == "cryptocurrency"]
            commodities = [symbol for symbol in data["active_symbols"] if symbol["market"] == "commodities"]
            derived = [symbol for symbol in data["active_symbols"] if symbol["market"] == "synthetic_index"]

        
            for pair in forex:
                self.forex[f"{pair['display_name']}"]=f"{pair['symbol']}"
                self.all_symbols[f"{pair['display_name']}"]=f"{pair['symbol']}"
            
            for coin in crypto:
                self.cryptocurrencies[f"{coin['display_name']}"]=f"{coin['symbol']}"
                self.all_symbols[f"{coin['display_name']}"]=f"{coin['symbol']}"

            for commodity in commodities:
                self.Commodities[f"{commodity['display_name']}"]=f"{commodity['symbol']}"
                self.all_symbols[f"{commodity['display_name']}"]=f"{commodity['symbol']}"      
            
            for index in derived:
                self.derived_symbols[f"{index['display_name']}"]=f"{index['symbol']}"
                self.all_symbols[f"{index['display_name']}"]=f"{index['symbol']}"
                
            db1 = DataBase(self.all_symbols, "FxSymbols.json")
            db2 = DataBase(self.forex, "Forex.json")
            db3 = DataBase(self.cryptocurrencies, "Cryptocurrencies.json")
            db4 = DataBase(self.derived_symbols, "Derived.json")
            db5 = DataBase(self.Commodities, "Commodities.json")
            db1.store_symbols()
            db2.store_symbols()
            db3.store_symbols()
            db4.store_symbols()
            db5.store_symbols()
            
      
    def on_open(self, ws):
        request = json.dumps({
        "active_symbols": "full",
        "product_type": "basic"
    })
        ws.send(request) 
    
    def get_all_symbols(self):
        ws = websocket.WebSocketApp(self.DERIV_API_URL, on_message=self.on_message, on_open=self.on_open)
        ws.run_forever()
        
    def start_candle_fetch(self):
        threading.Thread(target=self.get_all_symbols, daemon=True).start()                       
        
        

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
    def __init__(self, main_screen=None):
        super().__init__(daemon=True)
        self.main_screen = main_screen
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
        self.bot = CheckWinRate()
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
               DataBase(data=join_strings, file="GenSignals.json").store_symbols()
               notify = Notification()
               notify.show_notification_message(join_strings)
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
        
        
    
            
    def convert_unix_to_local(self,timestamp_obj):
        try:
            if isinstance(timestamp_obj, pd.Timestamp):
                timestamp_obj = timestamp_obj.timestamp()  # Convert to Unix timestamp
            elif isinstance(timestamp_obj, str):
                timestamp_obj = datetime.fromisoformat(timestamp_obj).timestamp()

        # Convert Unix timestamp to local time
            local_time = datetime.fromtimestamp(float(timestamp_obj)).astimezone()  # Auto-detects system timezone

            return local_time

        except Exception as e:
            print("Error:", str(e))
            return None
            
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

    def run_bot(self, selected):
        threading.Thread(
            target=self.start_bot,
            args=(selected,),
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
            
            
            
class CheckWinRate:
    
    def detect_order_blocks(self, df):
        """
        Very simple OB heuristic:
        - Bullish OB: green candle making a low <= previous low
        - Bearish OB: red candle making a high >= previous high
        Returns list of dicts: {'type','high','low','timestamp'}
        """
        obs = []
        if len(df) < 3:
            return obs

        for i in range(2, len(df) - 1):
            o, h, l, c = df["open"].iloc[i], df["high"].iloc[i], df["low"].iloc[i], df["close"].iloc[i]
            prev_l = df["low"].iloc[i - 1]
            prev_h = df["high"].iloc[i - 1]

            if c > o and l <= prev_l:
                obs.append({
                    "type": "bullish",
                    "high": float(h),
                    "low": float(l),
                    "timestamp": df["timestamp"].iloc[i]
                })
            elif c < o and h >= prev_h:
                obs.append({
                    "type": "bearish",
                    "high": float(h),
                    "low": float(l),
                    "timestamp": df["timestamp"].iloc[i]
                })
        return obs

    # ------------------- Pick Relevant OB -------------------
    def pick_relevant_ob(self, order_blocks, direction, entry_ts):
        """
        Choose the most recent OB of the right type at or before entry time.
        BUY -> bullish OB, SELL -> bearish OB
        """
        want = "bullish" if direction.upper() == "BUY" else "bearish"
        cands = [ob for ob in order_blocks if ob["type"] == want and ob["timestamp"] <= entry_ts]
        if not cands:
            return None
        return cands[-1]  # most recent before entry

    # ------------------- Price Precision Helpers -------------------
    def point_size_from_price(self, price):
        """Return (point_size, decimals) from a numeric price."""
        s = f"{price:.10f}".rstrip("0").rstrip(".")
        if "." in s:
            decimals = len(s.split(".")[1])
        else:
            decimals = 0
        point = 10 ** (-decimals)
        return point, decimals

    # ------------------- Calculate TP/SL (defensive) -------------------
    def calculate_tp_sl_from_order_block(self, entry_price, direction, ob_high, ob_low,rr_ratio=2.0, buffer_points=2):
        """
        Enforces invariants:
          BUY  -> SL < entry < TP
          SELL -> TP < entry < SL
        Works even if ob_high/ob_low are inverted or on the other side of price.
        """
        point, decimals = self.point_size_from_price(entry_price)
        hi = max(ob_high, ob_low)
        lo = min(ob_high, ob_low)

        if direction.upper() == "BUY":
            # Put SL below: below OB low or (if OB is above entry) below entry
            sl = min(lo, entry_price) - buffer_points * point
            tp = entry_price + (entry_price - sl) * rr_ratio

            # Enforce invariants if inputs were odd
            if not (sl < entry_price < tp):
                dist = max(point * buffer_points, abs(entry_price - lo))
                sl = entry_price - dist
                tp = entry_price + rr_ratio * dist

        else:  # SELL
            # Put SL above: above OB high or (if OB is below entry) above entry
            sl = max(hi, entry_price) + buffer_points * point
            tp = entry_price - (sl - entry_price) * rr_ratio

            if not (tp < entry_price < sl):
                dist = max(point * buffer_points, abs(hi - entry_price))
                sl = entry_price + dist
                tp = entry_price - rr_ratio * dist

        return round(tp, decimals), round(sl, decimals)

    # ------------------- Result Checker (multi-candle, TP-first logic) -------------------
    def check_signal_result(self, df, entry_index, entry_price, tp, sl, direction):
        """
        Scans *forward* from entry_index through closed candles.
        Returns: "win", "loss", "conflict", or "open".
        """
        direction = direction.upper()
        # scan only fully closed candles after entry; exclude very last candle if you suspect it’s forming
        for i in range(entry_index + 1, len(df)):
            high = float(df["high"].iloc[i])
            low = float(df["low"].iloc[i])

            if direction == "BUY":
                tp_hit = (high >= tp)
                sl_hit = (low <= sl)
            else:  # SELL
                tp_hit = (low <= tp)
                sl_hit = (high >= sl)

            if tp_hit and not sl_hit:
                return "win"
            if sl_hit and not tp_hit:
                return "loss"
            if tp_hit and sl_hit:
                # both touched in same candle; tick sequence unknown
                return "conflict"

        return "open"



class Notification:
    def play_notification_sound(self, sound_file):
        pygame.mixer.init()
        pygame.mixer.music.load(sound_file)
        pygame.mixer.music.play()
        
        
    def show_notification_message(self, info):
        notification.notify(
            title='Signal detected',
            message='This is a more detailed notification',
            app_name='Forex Bot',
            app_icon='icon',
            timeout=15, 
            ticker='New notification',  
            toast=False 
        )
        
        # if platform == 'android':
        #     Intent = autoclass('android.content.Intent')
        #     PendingIntent = autoclass('android.app.PendingIntent')
        #     Context = autoclass('android.content.Context')
        #     NotificationManager = autoclass('android.app.NotificationManager')
        #     NotificationCompat = autoclass('androidx.core.app.NotificationCompat')
        
        #     context = mActivity.getApplicationContext()
        #     intent = Intent(context, mActivity.getClass())
        #     pending_intent = PendingIntent.getActivity(context, 0, intent, PendingIntent.FLAG_UPDATE_CURRENT)
        
        #     builder = NotificationCompat.Builder(context, "default")
        #     builder.setContentTitle("Forex Bot Notification")
        #     builder.setContentText(info)
        #     builder.setSmallIcon(context.getApplicationInfo().icon)
        #     builder.setContentIntent(pending_intent)
        #     builder.setAutoCancel(True)
        
        #     notification_manager = context.getSystemService(Context.NOTIFICATION_SERVICE)
        #     notification_manager.notify(0, builder.build())


# class AppRunningMananger:
#     def request_permission(self):
#         request_permissions([
#             Permission.POST_NOTIFICATIONS,
#             Permission.FOREGROUND_SERVICE,
#             Permission.WAKE_LOCK
#         ])
        
#     def start_foreground_service():
 
#         Context = autoclass('android.content.Context')
#         Intent = autoclass('android.content.Intent')
#         PythonService = autoclass('org.kivy.android.PythonService')
    
#         service_intent = Intent(mActivity.getApplicationContext(), PythonService)
#         service_intent.putExtra("className", "org.kivy.android.PythonService")
#         service_intent.setAction("org.kivy.android.PythonService.START")
    
    
#         if autoclass('android.os.Build$VERSION').SDK_INT >= 26:
#             mActivity.startForegroundService(service_intent)
#         else:
#             mActivity.startService(service_intent)

 
                                               
#     def show_persistent_notification(self):
 
#         if platform != 'android':
#             return
            
#         Context = autoclass('android.content.Context')
#         NotificationManager = autoclass('android.app.NotificationManager')
#         NotificationCompat = autoclass('androidx.core.app.NotificationCompat')
#         PythonActivity = autoclass('org.kivy.android.PythonActivity')
        
        
#         channel_id = "persistent_channel"
#         channel_name = "Background Service"
#         if autoclass('android.os.Build$VERSION').SDK_INT >= 26:
#             NotificationChannel = autoclass('android.app.NotificationChannel')
#             channel = NotificationChannel(
#                 channel_id,
#                 channel_name,
#                 NotificationManager.IMPORTANCE_LOW
#             )
#             notification_manager = PythonActivity.mActivity.getSystemService(
#                 Context.NOTIFICATION_SERVICE)
#             notification_manager.createNotificationChannel(channel)
        
#         # Build persistent notification
#         notification = NotificationCompat.Builder(
#             PythonActivity.mActivity,
#             channel_id
#         )
#         notification.setContentTitle("App Running")
#         notification.setContentText("Working in background")
#         notification.setSmallIcon(PythonActivity.mActivity.getApplicationInfo().icon)
#         notification.setOngoing(True) 
#         PythonService = autoclass('org.kivy.android.PythonService')
#         PythonService.startForeground(1, notification.build())


if __name__ == '__main__':
    ForexBotApp().run()