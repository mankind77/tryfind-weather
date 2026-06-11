import customtkinter as ctk
import threading
from datetime import datetime
from weather_core import (
    search_cities, fetch_forecast, get_wind_direction_text,
    GeocodingError, ForecastError, WeatherAPIError,
)
from weather_icons import get_weather_info, code_to_emoji

C_PRIMARY = "#6C63FF"
C_BG_CARD = "#16213e"
C_BG_INNER = "#1f3050"
C_WHITE = "#FFFFFF"
C_MUTED = "#8899AA"

class WeatherApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("🌤️ 天气查询系统")
        self.geometry("580x860")
        self.minsize(480, 700)
        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("dark-blue")
        self._city_info = None
        self._city_list = []
        self._build_top()
        self._build_scroll()
        self._bind_events()

    def _build_top(self):
        top = ctk.CTkFrame(self, fg_color="transparent")
        top.pack(fill="x", padx=20, pady=(20, 0))
        ctk.CTkLabel(top, text="🌤️ 天气查询系统",
                     font=("Microsoft YaHei", 22, "bold"),
                     text_color=C_WHITE).pack()
        search_row = ctk.CTkFrame(top, fg_color="transparent")
        search_row.pack(fill="x", pady=(12, 4))
        self.search_entry = ctk.CTkEntry(
            search_row, placeholder_text="输入城市名称（如：北京、上海、Tokyo...）",
            height=40, border_width=2, border_color=C_PRIMARY,
            fg_color=C_BG_INNER,
        )
        self.search_entry.pack(side="left", fill="x", expand=True, padx=(0, 8))
        self.search_btn = ctk.CTkButton(
            search_row, text="🔍 搜索",
            fg_color=C_PRIMARY, hover_color="#5A52D5",
            height=40, width=80, command=self._on_search,
        )
        self.search_btn.pack(side="left")
        self.city_selector = ctk.CTkComboBox(
            top, values=["请先搜索城市"],
            fg_color=C_BG_INNER, border_color="#334466",
            state="readonly", command=self._on_city_selected,
        )
        self.city_selector.pack(fill="x", pady=(6, 4))
        self.city_selector.set("请先搜索城市")

    def _build_scroll(self):
        self.scroll = ctk.CTkScrollableFrame(self, fg_color="transparent")
        self.scroll.pack(fill="both", expand=True, padx=16, pady=8)
        self._placeholder = ctk.CTkLabel(
            self.scroll, text="👆 输入城市名称，点击搜索\n\n查看实时天气与未来 3 天预报",
            font=("Microsoft YaHei", 14), text_color=C_MUTED,
        )
        self._placeholder.pack(expand=True, pady=120)

    def _bind_events(self):
        self.search_entry.bind("<Return>", lambda e: self._on_search())

    def _on_search(self):
        q = self.search_entry.get().strip()
        if not q:
            return
        self._set_loading(True)
        self.city_selector.set("搜索中...")
        threading.Thread(target=self._do_search, args=(q,), daemon=True).start()

    def _do_search(self, q):
        try:
            cities = search_cities(q)
            self.after(0, self._on_search_result, cities)
        except GeocodingError as e:
            self.after(0, self._show_err, f"搜索失败：{e}")
        except Exception as e:
            self.after(0, self._show_err, f"发生错误：{e}")

    def _on_search_result(self, cities):
        self._set_loading(False)
        if not cities:
            self.city_selector.set("未找到城市，请重试")
            return
        self._city_list = cities
        opts = [f"{c['name']}, {c.get('admin1','')}, {c['country']}" for c in cities]
        self.city_selector.configure(values=opts)
        self.city_selector.set(opts[0])
        self._city_info = cities[0]
        self._fetch_and_show()

    def _on_city_selected(self, choice):
        if not self._city_list:
            return
        for i, opt in enumerate(
            [f"{c['name']}, {c.get('admin1','')}, {c['country']}" for c in self._city_list]
        ):
            if opt == choice:
                self._city_info = self._city_list[i]
                self._fetch_and_show()
                break

    def _fetch_and_show(self):
        if not self._city_info:
            return
        self._set_loading(True)
        threading.Thread(target=self._do_fetch, daemon=True).start()

    def _do_fetch(self):
        try:
            data = fetch_forecast(
                self._city_info["latitude"],
                self._city_info["longitude"],
                self._city_info.get("timezone", "auto"),
            )
            self.after(0, self._display_all, data)
        except (WeatherAPIError, ForecastError) as e:
            self.after(0, self._show_err, f"天气获取失败：{e}")
        except Exception as e:
            self.after(0, self._show_err, f"发生错误：{e}")

    def _clear(self):
        for w in self.scroll.winfo_children():
            w.destroy()

    def _sep(self):
        f = ctk.CTkFrame(self.scroll, fg_color="#2a2a4a", height=1)
        f.pack(fill="x", pady=6)

    def _display_all(self, data):
        self._set_loading(False)
        self._clear()
        try:
            self._render_current(data["current"])
            self._sep()
            self._render_today_hourly(data["hourly"])
            self._sep()
            self._render_daily(data["daily"])
        except Exception as e:
            self._show_err(f"渲染失败：{e}")
            return
        ctk.CTkLabel(
            self.scroll, text="数据来源：Open-Meteo",
            font=("Microsoft YaHei", 10), text_color=C_MUTED,
        ).pack(pady=(8, 4))

    def _render_current(self, cur):
        code = cur.get("weather_code", 0)
        _, desc, color = get_weather_info(code)
        emo = code_to_emoji(code)
        temp = cur.get("temperature", "--")
        wind = cur.get("wind_speed", "--")
        wdir = get_wind_direction_text(cur.get("wind_direction"))
        city = self._city_info
        card = ctk.CTkFrame(self.scroll, fg_color=C_BG_CARD, corner_radius=16)
        card.pack(fill="x", pady=4)
        ctk.CTkLabel(card, text=city["name"],
                     font=("Microsoft YaHei", 24, "bold"),
                     text_color=C_WHITE).pack(pady=(20, 2))
        ctk.CTkLabel(card,
                     text=f"{city.get('admin1','')} · {city.get('country','')}",
                     font=("Microsoft YaHei", 10), text_color=C_MUTED).pack()
        ctk.CTkLabel(card, text=emo, font=("Segoe UI Emoji", 48)).pack(pady=(10, 2))
        ctk.CTkLabel(card, text=f"{temp}°C",
                     font=("Microsoft YaHei", 44),
                     text_color=C_WHITE).pack()
        ctk.CTkLabel(card, text=desc,
                     font=("Microsoft YaHei", 14), text_color=color).pack(pady=(0, 4))
        ctk.CTkLabel(card, text=f"🌬️ {wind} km/h {wdir}",
                     font=("Microsoft YaHei", 12), text_color=C_MUTED).pack(pady=(0, 20))

    def _render_today_hourly(self, hourly):
        today = datetime.now().strftime("%Y-%m-%d")
        hours = [h for h in hourly if h["time"].startswith(today)]
        if not hours:
            return
        ctk.CTkLabel(self.scroll, text="📊 今日逐小时",
                     font=("Microsoft YaHei", 16), text_color=C_WHITE).pack(anchor="w", pady=(8, 4))
        temps = [h["temperature"] for h in hours if h["temperature"] is not None]
        if temps:
            ctk.CTkLabel(self.scroll,
                         text=f"↑ {max(temps)}°C  ~  ↓ {min(temps)}°C",
                         font=("Microsoft YaHei", 12), text_color=C_MUTED
                         ).pack(anchor="w", padx=4, pady=(0, 6))
        cur_h = datetime.now().hour
        remain = [h for h in hours if int(h["time"][11:13]) >= cur_h]
        if not remain:
            remain = hours
        self._hourly_scroll(remain)

    def _hourly_scroll(self, hours):
        container = ctk.CTkFrame(self.scroll, fg_color=C_BG_INNER, corner_radius=12)
        container.pack(fill="x", pady=4)
        inner = ctk.CTkScrollableFrame(container, orientation="horizontal",
                                        fg_color="transparent", height=190)
        inner.pack(fill="x", padx=6, pady=6)
        for h in hours:
            code = h.get("weather_code", 0)
            _, desc, color = get_weather_info(code)
            card = ctk.CTkFrame(inner, fg_color=C_BG_CARD, corner_radius=10, width=90)
            card.pack(side="left", padx=4)
            card.pack_propagate(False)
            ctk.CTkLabel(card, text=h["time"][11:16],
                         font=("Microsoft YaHei", 10), text_color=C_MUTED).pack(pady=(8, 0))
            ctk.CTkLabel(card, text=code_to_emoji(code),
                         font=("Segoe UI Emoji", 24)).pack()
            ctk.CTkLabel(card, text=desc,
                         font=("Microsoft YaHei", 10), text_color=color).pack()
            ctk.CTkLabel(card, text=f"{h.get('temperature','--')}°",
                         font=("Microsoft YaHei", 16, "bold"),
                         text_color=C_WHITE).pack()
            p = h.get("precipitation_probability", 0) or 0
            ctk.CTkLabel(card, text=f"💧{p}%",
                         font=("Microsoft YaHei", 10), text_color=C_MUTED).pack(pady=(0, 6))

    def _render_daily(self, daily):
        ctk.CTkLabel(self.scroll, text="📅 未来预报",
                     font=("Microsoft YaHei", 16), text_color=C_WHITE).pack(anchor="w", pady=(8, 4))
        for d in daily:
            self._day_card(d)

    def _day_card(self, d):
        dt = datetime.strptime(d["date"], "%Y-%m-%d")
        wd = ["周一", "周二", "周三", "周四", "周五", "周六", "周日"][dt.weekday()]
        code = d.get("weather_code", 0)
        emo = code_to_emoji(code)
        _, desc, _ = get_weather_info(code)
        t_max = d.get("temp_max", "--")
        t_min = d.get("temp_min", "--")
        pp = d.get("precipitation_probability_max", 0) or 0
        ws = d.get("wind_speed_max", "--")
        sr = (d.get("sunrise") or "")[11:16]
        ss = (d.get("sunset") or "")[11:16]
        card = ctk.CTkFrame(self.scroll, fg_color=C_BG_CARD, corner_radius=14)
        card.pack(fill="x", pady=4)
        left = ctk.CTkFrame(card, fg_color="transparent")
        left.pack(side="left", fill="y", padx=16, pady=14)
        ctk.CTkLabel(left, text=f"{dt.month}/{dt.day}",
                     font=("Microsoft YaHei", 16), text_color=C_WHITE).pack(anchor="w")
        ctk.CTkLabel(left, text=wd,
                     font=("Microsoft YaHei", 10), text_color=C_MUTED).pack(anchor="w")
        mid = ctk.CTkFrame(card, fg_color="transparent")
        mid.pack(side="left", expand=True, pady=14)
        ctk.CTkLabel(mid, text=emo, font=("Segoe UI Emoji", 32)).pack()
        ctk.CTkLabel(mid, text=desc,
                     font=("Microsoft YaHei", 10), text_color=C_MUTED).pack()
        right = ctk.CTkFrame(card, fg_color="transparent")
        right.pack(side="right", padx=16, pady=14)
        ctk.CTkLabel(right, text=f"↑ {t_max}°  ↓ {t_min}°",
                     font=("Microsoft YaHei", 16, "bold"), text_color=C_WHITE).pack(anchor="e")
        ctk.CTkLabel(right, text=f"💧{pp}%  🌬️{ws}km/h",
                     font=("Microsoft YaHei", 10), text_color=C_MUTED).pack(anchor="e")
        ctk.CTkLabel(right, text=f"🌅 {sr}  🌇 {ss}",
                     font=("Microsoft YaHei", 10), text_color=C_MUTED).pack(anchor="e")

    def _set_loading(self, v):
        if v:
            self.search_btn.configure(text="⏳ 加载中...", state="disabled")
        else:
            self.search_btn.configure(text="🔍 搜索", state="normal")

    def _show_err(self, msg):
        self._set_loading(False)
        self._clear()
        ctk.CTkLabel(self.scroll, text=f"❌ {msg}",
                     font=("Microsoft YaHei", 12), text_color="#FF5252"
                     ).pack(expand=True, pady=120)

def run():
    app = WeatherApp()
    app.mainloop()

if __name__ == "__main__":
    run()
