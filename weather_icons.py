from typing import Tuple

# WMO weather code -> (icon_name, chinese_description, color)
# https://open-meteo.com/en/docs
WEATHER_CODE_MAP: dict[int, Tuple[str, str, str]] = {
    0: ("clear", "☀️ 晴", "#FFB347"),
    1: ("mainly_clear", "🌤️ 少云", "#FFD580"),
    2: ("partly_cloudy", "⛅ 多云间晴", "#C9B89B"),
    3: ("overcast", "☁️ 阴", "#9E9E9E"),
    45: ("fog", "🌫️ 雾", "#B0BEC5"),
    48: ("fog", "🌫️ 雾凇", "#B0BEC5"),
    51: ("drizzle", "🌦️ 小毛毛雨", "#64B5F6"),
    53: ("drizzle", "🌦️ 毛毛雨", "#42A5F5"),
    55: ("drizzle", "🌦️ 大毛毛雨", "#1E88E5"),
    56: ("freezing_drizzle", "🌧️❄️ 冻毛毛雨", "#7E57C2"),
    57: ("freezing_drizzle", "🌧️❄️ 冻毛毛雨", "#7E57C2"),
    61: ("rain", "🌦️ 小雨", "#66BB6A"),
    63: ("rain", "🌧️ 中雨", "#43A047"),
    65: ("rain", "🌧️ 大雨", "#2E7D32"),
    66: ("freezing_rain", "🌧️❄️ 冻雨", "#5C6BC0"),
    67: ("freezing_rain", "🌧️❄️ 冻雨", "#5C6BC0"),
    71: ("snow", "🌨️ 小雪", "#90CAF9"),
    73: ("snow", "🌨️ 中雪", "#64B5F6"),
    75: ("snow", "❄️ 大雪", "#42A5F5"),
    77: ("snow_grains", "❄️ 雪粒", "#90CAF9"),
    80: ("rain_showers", "🌦️ 小阵雨", "#81C784"),
    81: ("rain_showers", "🌧️ 中阵雨", "#66BB6A"),
    82: ("rain_showers", "🌧️ 大阵雨", "#43A047"),
    85: ("snow_showers", "🌨️ 小阵雪", "#90CAF9"),
    86: ("snow_showers", "🌨️ 大阵雪", "#64B5F6"),
    95: ("thunderstorm", "⛈️ 雷暴", "#FF8F00"),
    96: ("thunderstorm_hail", "⛈️ 雷暴+冰雹", "#E65100"),
    99: ("thunderstorm_hail", "⛈️ 雷暴+大冰雹", "#BF360C"),
}

def get_weather_info(code: int) -> Tuple[str, str, str]:
    return WEATHER_CODE_MAP.get(code, ("unknown", "❓ 未知", "#9E9E9E"))

def generate_weather_svg(code: int, size: int = 64) -> str:
    icon_name, _, color = get_weather_info(code)
    svg_func = _SVG_GENERATORS.get(icon_name, _svg_unknown)
    return svg_func(size, color)

def _svg_clear(size: int, color: str) -> str:
    r = size * 0.16
    cx = cy = size * 0.5
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {size} {size}" width="{size}" height="{size}">
  <circle cx="{cx}" cy="{cy}" r="{r}" fill="{color}" />
  {_sun_rays(cx, cy, r, size, color)}
</svg>"""

def _svg_mainly_clear(size: int, color: str) -> str:
    cx = cy = size * 0.45
    r = size * 0.14
    sun = f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{color}" />'
    rays = _sun_rays(cx, cy, r, size, color)
    cloud = _cloud_path(size, 0.62, 0.52, 0.22, "rgba(255,255,255,0.6)")
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {size} {size}" width="{size}" height="{size}">
  {sun}{rays}{cloud}
</svg>"""

def _svg_partly_cloudy(size: int, color: str) -> str:
    cx = cy = size * 0.42
    r = size * 0.12
    sun = f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{color}" />'
    rays = _sun_rays(cx, cy, r, size, color)
    cloud = _cloud_path(size, 0.58, 0.48, 0.28, "rgba(255,255,255,0.75)")
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {size} {size}" width="{size}" height="{size}">
  {sun}{rays}{cloud}
</svg>"""

def _svg_overcast(size: int, color: str) -> str:
    c1 = _cloud_path(size, 0.5, 0.45, 0.40, "#B0BEC5")
    c2 = _cloud_path(size, 0.35, 0.55, 0.30, "#90A4AE")
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {size} {size}" width="{size}" height="{size}">
  {c1}{c2}
</svg>"""

def _svg_fog(size: int, color: str) -> str:
    fog_lines = []
    y_base = size * 0.4
    for i in range(4):
        y = y_base + i * size * 0.08
        w = size * (0.7 - i * 0.08)
        x = (size - w) / 2
        fog_lines.append(
            f'<rect x="{x}" y="{y}" width="{w}" height="{size*0.03}" '
            f'rx="{size*0.015}" fill="{color}" opacity="{0.4 + i*0.12}" />'
        )
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {size} {size}" width="{size}" height="{size}">
  {"".join(fog_lines)}
</svg>"""

def _svg_drizzle(size: int, color: str) -> str:
    cloud = _cloud_path(size, 0.5, 0.35, 0.35, "#78909C")
    drops = _rain_drops(size, 0.35, 0.28, color)
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {size} {size}" width="{size}" height="{size}">
  {cloud}{drops}
</svg>"""

def _svg_rain(size: int, color: str) -> str:
    cloud = _cloud_path(size, 0.5, 0.32, 0.38, "#546E7A")
    drops = _rain_drops(size, 0.42, 0.28, color)
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {size} {size}" width="{size}" height="{size}">
  {cloud}{drops}
</svg>"""

def _svg_freezing_rain(size: int, color: str) -> str:
    cloud = _cloud_path(size, 0.5, 0.32, 0.38, "#5C6BC0")
    drops = _rain_drops(size, 0.42, 0.28, "#64B5F6")
    snow = _snowflakes(size, 0.28, 0.1)
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {size} {size}" width="{size}" height="{size}">
  {cloud}{drops}{snow}
</svg>"""

def _svg_snow(size: int, color: str) -> str:
    cloud = _cloud_path(size, 0.5, 0.32, 0.38, "#90CAF9")
    flakes = _snowflakes(size, 0.35, 0.28)
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {size} {size}" width="{size}" height="{size}">
  {cloud}{flakes}
</svg>"""

def _svg_snow_grains(size: int, color: str) -> str:
    cloud = _cloud_path(size, 0.5, 0.32, 0.38, "#B0BEC5")
    dots = []
    for i in range(6):
        x = size * (0.3 + i * 0.08)
        y = size * (0.65 + (i % 3) * 0.06)
        dots.append(f'<circle cx="{x}" cy="{y}" r="{size*0.02}" fill="#90CAF9" />')
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {size} {size}" width="{size}" height="{size}">
  {cloud}{"".join(dots)}
</svg>"""

def _svg_rain_showers(size: int, color: str) -> str:
    return _svg_rain(size, color)

def _svg_snow_showers(size: int, color: str) -> str:
    return _svg_snow(size, color)

def _svg_thunderstorm(size: int, color: str) -> str:
    cloud = _cloud_path(size, 0.5, 0.32, 0.38, "#37474F")
    lightning = _lightning(size, 0.52, 0.58, "#FFD54F")
    drops = _rain_drops(size, 0.36, 0.26, "#64B5F6")
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {size} {size}" width="{size}" height="{size}">
  {cloud}{drops}{lightning}
</svg>"""

def _svg_thunderstorm_hail(size: int, color: str) -> str:
    cloud = _cloud_path(size, 0.5, 0.32, 0.38, "#263238")
    lightning = _lightning(size, 0.52, 0.58, "#FFD54F")
    drops = _rain_drops(size, 0.36, 0.26, "#64B5F6")
    hail = []
    for i in range(4):
        x = size * (0.3 + i * 0.1)
        y = size * (0.68 + (i % 2) * 0.06)
        hail.append(f'<circle cx="{x}" cy="{y}" r="{size*0.025}" fill="#B0BEC5" opacity="0.9" />')
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {size} {size}" width="{size}" height="{size}">
  {cloud}{drops}{lightning}{"".join(hail)}
</svg>"""

def _svg_unknown(size: int, color: str) -> str:
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {size} {size}" width="{size}" height="{size}">
  <circle cx="{size*0.5}" cy="{size*0.5}" r="{size*0.3}" fill="none" stroke="#9E9E9E" stroke-width="{size*0.04}" />
  <text x="{size*0.5}" y="{size*0.56}" text-anchor="middle" font-size="{size*0.3}" fill="#9E9E9E">?</text>
</svg>"""

def _sun_rays(cx: float, cy: float, r: float, size: int, color: str) -> str:
    rays_count = 8
    ray_len = r * 0.6
    ray_width = size * 0.025
    rays = []
    for i in range(rays_count):
        angle = 2 * 3.14159 * i / rays_count
        x1 = cx + r * 0.85 * _cos(angle)
        y1 = cy + r * 0.85 * _sin(angle)
        x2 = cx + (r * 0.85 + ray_len) * _cos(angle)
        y2 = cy + (r * 0.85 + ray_len) * _sin(angle)
        rays.append(
            f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" '
            f'stroke="{color}" stroke-width="{ray_width}" stroke-linecap="round" />'
        )
    return "".join(rays)

def _cloud_path(size: int, cx_ratio: float, cy_ratio: float, r_ratio: float, color: str) -> str:
    cx = size * cx_ratio
    cy = size * cy_ratio
    r = size * r_ratio
    return (
        f'<path d="M{cx} {cy - r * 0.6} '
        f'a{r*0.5} {r*0.5} 0 0 0 -{r*0.8} {r*0.1} '
        f'a{r*0.35} {r*0.35} 0 0 0 -{r*0.2} {r*0.5} '
        f'l{r*1.5} 0 '
        f'a{r*0.4} {r*0.4} 0 0 0 {r*0.1} -{r*0.5} '
        f'a{r*0.45} {r*0.45} 0 0 0 -{r*0.6} -{r*0.1}z" '
        f'fill="{color}" opacity="0.9" />'
    )

def _rain_drops(size: int, start_x: float, spacing: float, color: str) -> str:
    drops = []
    for i in range(5):
        x = size * (start_x + i * spacing)
        y_offsets = [0, 0.06, 0.12]
        for j, dy in enumerate(y_offsets):
            drops.append(
                f'<line x1="{x}" y1="{size*(0.58+dy)}" '
                f'x2="{x - size*0.015}" y2="{size*(0.58+dy+0.04)}" '
                f'stroke="{color}" stroke-width="{size*0.02}" '
                f'stroke-linecap="round" opacity="{0.6 - j*0.15}" />'
            )
    return "".join(drops)

def _snowflakes(size: int, start_x: float, spacing: float) -> str:
    flakes = []
    for i in range(6):
        x = size * (start_x + i * spacing * 0.6)
        y = size * (0.62 + (i % 3) * 0.04)
        r = size * 0.02
        flakes.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="#E3F2FD" opacity="0.9" />')
    return "".join(flakes)

def _lightning(size: int, x_ratio: float, y_ratio: float, color: str) -> str:
    x = size * x_ratio
    y = size * y_ratio
    s = size * 0.04
    return (
        f'<polygon points="{x},{y} {x-s*0.8},{y+s*1.5} {x+s*0.3},{y+s*1.5} '
        f'{x-s*0.5},{y+s*3} {x+s*1.2},{y+s*1.2} {x+s*0.2},{y+s*1.2}" '
        f'fill="{color}" />'
    )

# 简易三角函数，避免依赖 math 模块
def _cos(angle: float) -> float:
    a = angle % (2 * 3.14159)
    if a < 0.0001:
        return 1.0
    if a > 3.14159:
        return -_cos(a - 3.14159)
    return 1 - a*a/2 + a*a*a*a/24 - a*a*a*a*a*a/720

def _sin(angle: float) -> float:
    return _cos(angle - 1.5708)

_SVG_GENERATORS = {
    "clear": _svg_clear, "mainly_clear": _svg_mainly_clear,
    "partly_cloudy": _svg_partly_cloudy, "overcast": _svg_overcast,
    "fog": _svg_fog, "drizzle": _svg_drizzle,
    "freezing_drizzle": _svg_freezing_rain, "rain": _svg_rain,
    "freezing_rain": _svg_freezing_rain, "snow": _svg_snow,
    "snow_grains": _svg_snow_grains, "rain_showers": _svg_rain_showers,
    "snow_showers": _svg_snow_showers, "thunderstorm": _svg_thunderstorm,
    "thunderstorm_hail": _svg_thunderstorm_hail, "unknown": _svg_unknown,
}

def code_to_emoji(code: int) -> str:
    mapping = {
        0: "☀️", 1: "🌤️", 2: "⛅", 3: "☁️",
        45: "🌫️", 48: "🌫️",
        51: "🌦️", 53: "🌦️", 55: "🌦️",
        56: "🌧️❄️", 57: "🌧️❄️",
        61: "🌦️", 63: "🌧️", 65: "🌧️",
        66: "🌧️❄️", 67: "🌧️❄️",
        71: "🌨️", 73: "🌨️", 75: "❄️", 77: "❄️",
        80: "🌦️", 81: "🌧️", 82: "🌧️",
        85: "🌨️", 86: "🌨️",
        95: "⛈️", 96: "⛈️", 99: "⛈️",
    }
    return mapping.get(code, "❓")
