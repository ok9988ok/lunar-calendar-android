# main.py - Kivy 安卓版老黄历
from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.scrollview import ScrollView
from kivy.uix.gridlayout import GridLayout
from kivy.uix.tabbedpanel import TabbedPanel, TabbedPanelItem
from kivy.uix.textinput import TextInput
from kivy.uix.popup import Popup
from kivy.clock import Clock
from kivy.core.text import LabelBase
from kivy.core.window import Window
from datetime import datetime, timedelta
import json, os

from almanac_core import AlmanacCore, YI_ITEMS, WEEKDAYS_CN

# 尝试注册中文字体
for font_path in ["/system/fonts/NotoSansCJK-Regular.ttc", "/system/fonts/DroidSansFallback.ttf", "msyh.ttc", "simhei.ttf"]:
    if os.path.exists(font_path):
        LabelBase.register(name="CJK", fn_regular=font_path)
        break

FONT = "CJK" if "CJK" in [f[0] for f in LabelBase.get_fonts_list_static() if hasattr(LabelBase, 'get_fonts_list_static')] else "Roboto"

DATA_FILE = "notes.json"

def load_notes():
    if os.path.exists(DATA_FILE):
        try: return json.load(open(DATA_FILE, "r", encoding="utf-8"))
        except: return {}
    return {}

def save_notes(notes):
    json.dump(notes, open(DATA_FILE, "w", encoding="utf-8"), ensure_ascii=False, indent=2)

class LunarApp(App):
    def build(self):
        self.current_date = datetime.now()
        self.notes = load_notes()
        self.dark = False
        Window.clearcolor = (0.96, 0.95, 0.91, 1) if not self.dark else (0.1, 0.1, 0.1, 1)
        self.tab = TabbedPanel(do_default_tab=False, tab_pos="bottom_mid")
        self.tab.default_tab_text = "今日黄历"
        self.tab.add_widget(self._build_today_tab())
        self.tab.add_widget(self._build_month_tab())
        self.tab.add_widget(self._build_tools_tab())
        return self.tab

    def _build_today_tab(self):
        item = TabbedPanelItem(text="今日黄历")
        scroll = ScrollView()
        layout = BoxLayout(orientation="vertical", size_hint_y=None, spacing=8, padding=10)
        layout.bind(minimum_height=layout.setter("height"))
        self.today_labels = {}
        layout.add_widget(Label(text="老黄历", font_size=24, size_hint_y=None, height=50, bold=True))
        for key in ["date","lunar","bazi","yi","ji","chong","pos","ji_sx"]:
            lbl = Label(text="", font_size=14, size_hint_y=None, height=40, halign="left", text_size=(Window.width-40, None))
            layout.add_widget(lbl)
            self.today_labels[key] = lbl
        scroll.add_widget(layout)
        item.add_widget(scroll)
        Clock.schedule_once(lambda dt: self._refresh_today(), 0.1)
        return item

    def _build_month_tab(self):
        item = TabbedPanelItem(text="本月日历")
        layout = GridLayout(cols=7, spacing=2, padding=5)
        self.month_cells = []
        for i in range(42):
            btn = Button(text="", font_size=12, size_hint_y=None, height=50)
            btn.bind(on_press=lambda btn, idx=i: self._on_month_cell(idx))
            layout.add_widget(btn)
            self.month_cells.append(btn)
        item.add_widget(layout)
        Clock.schedule_once(lambda dt: self._refresh_month(), 0.1)
        return item

    def _build_tools_tab(self):
        item = TabbedPanelItem(text="工具")
        layout = BoxLayout(orientation="vertical", spacing=10, padding=20)
        for text, cmd in [("择日筛选","choose"),("添加日程","add_note"),("公农历转换","convert"),("复制今日","copy")]:
            btn = Button(text=text, size_hint_y=None, height=50)
            btn.bind(on_press=lambda btn, c=cmd: self._tool(c))
            layout.add_widget(btn)
        item.add_widget(layout)
        return item

    def _refresh_today(self):
        data = AlmanacCore.get_day_data(self.current_date.year, self.current_date.month, self.current_date.day)
        self.today_labels["date"].text = f"{data['year']}年{data['month']}月{data['day']}日 {data['weekday']}"
        self.today_labels["lunar"].text = data["lunar_full"]
        self.today_labels["bazi"].text = data["bazi"]
        self.today_labels["yi"].text = f"宜：{'  '.join(data['yi'])}"
        self.today_labels["ji"].text = f"忌：{'  '.join(data['ji'])}"
        self.today_labels["chong"].text = data["chong_full"]
        self.today_labels["pos"].text = data["pos_full"]
        self.today_labels["ji_sx"].text = f"吉生肖：{data['ji_shengxiao']}"

    def _refresh_month(self):
        import calendar
        y, m = self.current_date.year, self.current_date.month
        first_weekday, num_days = calendar.monthrange(y, m)
        for i, cell in enumerate(self.month_cells):
            day = i - first_weekday + 1
            if 1 <= day <= num_days:
                data = AlmanacCore.get_day_data(y, m, day)
                cell.text = f"{day}\n{data['lunar_day_cn']}"
                cell.background_color = (0.8, 0.1, 0.1, 1) if day == self.current_date.day else (0.9, 0.9, 0.9, 1)
            else:
                cell.text = ""

    def _on_month_cell(self, idx):
        import calendar
        y, m = self.current_date.year, self.current_date.month
        first_weekday, num_days = calendar.monthrange(y, m)
        day = idx - first_weekday + 1
        if 1 <= day <= num_days:
            self.current_date = datetime(y, m, day)
            self._refresh_today()

    def _tool(self, cmd):
        if cmd == "choose":
            content = BoxLayout(orientation="vertical")
            popup = Popup(title="择日筛选", content=content, size_hint=(0.9, 0.7))
            item_var = TextInput(text=YI_ITEMS[0], size_hint_y=None, height=40)
            content.add_widget(item_var)
            result = ScrollView()
            result_layout = BoxLayout(orientation="vertical", size_hint_y=None)
            result_layout.bind(minimum_height=result_layout.setter("height"))
            result.add_widget(result_layout)
            content.add_widget(result)
            def do_search(btn):
                result_layout.clear_widgets()
                start = datetime.now()
                end = start + timedelta(days=90)
                for d in AlmanacCore.search_days(item_var.text, start, end):
                    result_layout.add_widget(Label(text=f"{d['date']} {d['lunar']}", size_hint_y=None, height=30))
            content.add_widget(Button(text="搜索", on_press=do_search, size_hint_y=None, height=40))
            popup.open()
        elif cmd == "copy":
            data = AlmanacCore.get_day_data(self.current_date.year, self.current_date.month, self.current_date.day)
            from kivy.utils import platform
            print("复制:", data["lunar_full"])

if __name__ == "__main__":
    LunarApp().run()
