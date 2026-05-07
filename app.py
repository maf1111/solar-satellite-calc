import streamlit as st
import numpy as np
import plotly.graph_objects as go

st.set_page_config(page_title="Solar Sail Pro", page_icon="☀", layout="wide")

st.title("🛰️ Симулятор межзвездного разгона")

# --- БОКОВАЯ ПАНЕЛЬ ---
st.sidebar.header("🔧 Настройки аппарата")
mass = st.sidebar.number_input("Масса спутника (кг)", min_value=0.001, value=1.0, step=1.0)
area = st.sidebar.number_input("Площадь паруса (м²)", min_value=0.1, value=50.0, step=10.0)
reflectivity = st.sidebar.slider("Зеркальность (коэфф.)", 0.0, 1.0, 0.9)

st.sidebar.header("📍 Стартовая позиция")
planet = st.sidebar.selectbox("Планета старта", ["Венера", "Земля", "Марс"])
altitude_km = st.sidebar.number_input("Высота орбиты над планетой (км)", min_value=100, value=500, step=100)

st.sidebar.header("🚀 Цель")
target_dist_au = st.sidebar.slider("Дистанция полета (а.е.)", 0.1, 50.0, 5.0)

# Данные планет: [Солн. пост I, Масса M, Радиус R, Расстояние до Солнца в а.е.]
planet_db = {
    "Венера": [2613, 4.867e24, 6051000, 0.72],
    "Земля": [1361, 5.972e24, 6371000, 1.0],
    "Марс": [589, 6.39e23, 3389000, 1.52]
}

I_solar, M_p, R_p, dist_sun_au = planet_db[planet]
G = 6.674e-11
C = 3e8
AU = 1.496e11 # 1 астрономическая единица в метрах

# --- РАСЧЕТЫ ---
r_start = R_p + (altitude_km * 1000)

# 1. Солнечное давление и ускорение
# Учитываем, что интенсивность света падает пропорционально квадрату расстояния (упрощенно для старта)
p_light = (I_solar / C) * (1 + reflectivity)
accel = (p_light * area) / mass

# 2. Скорости
v_escape_planet = np.sqrt(2 * G * M_p / r_start) # Скорость убегания от планеты
v_escape_sun = 42100 / np.sqrt(dist_sun_au) # Скорость убегания из СС на данном расстоянии от Солнца

# 3. Моделирование полета (упрощенное)
# Дистанция в метрах
s_range = np.linspace(0, target_dist_au * AU, 500)
# V = sqrt(2 * a * s)
v_curve = np.sqrt(2 * accel * s_range) 
final_v = v_curve[-1]

# --- ИНТЕРФЕЙС ---
col1, col2, col3, col4 = st.columns(4)
col1.metric("Ускорение", f"{accel:.5f} м/с²")
col2.metric("V убегания (планета)", f"{v_escape_planet/1000:.2f} км/с")
col3.metric("V убегания (Солнце)", f"{v_escape_sun/1000:.1f} км/с")
col4.metric("Итоговая V", f"{final_v/1000:.2f} км/с")

# --- ГРАФИК ---
st.subheader("📈 График набора скорости")
fig = go.Figure()
fig.add_trace(go.Scatter(x=s_range/AU, y=v_curve/1000, name="Скорость аппарата", line=dict(color='cyan', width=3)))
fig.add_hline(y=v_escape_sun/1000, line_dash="dash", line_color="red", annotation_text="Покидание Солнечной системы")

fig.update_layout(xaxis_title="Расстояние от точки старта (астрономические единицы)", 
                  yaxis_title="Скорость (км/с)", template="plotly_dark")
st.plotly_chart(fig, use_container_width=True)

# --- ВЕРДИКТ ---
st.subheader("🏁 Анализ миссии")

status_parts = []

if final_v > v_escape_planet:
    status_parts.append(f"✅ Спутник преодолеет гравитацию **{planet}**.")
else:
    status_parts.append(f"❌ Скорости недостаточно, чтобы покинуть орбиту **{planet}**.")

if final_v > v_escape_sun:
    st.success("🌌 **МЕЖЗВЕЗДНЫЙ ПРЫЖОК:** " + " ".join(status_parts) + " Спутник наберет скорость выше 3-й космической и **покинет Солнечную систему**!")
else:
    st.warning("☀️ **СОЛНЕЧНЫЙ ПЛЕН:** " + " ".join(status_parts) + " Но он останется внутри Солнечной системы (вращаясь вокруг Солнца).")

st.info(f"💡 При текущем ускорении полет до отметки {target_dist_au} а.е. займет около **{ (final_v/accel) / (3600*24*365.25):.2f} лет**.")

