import streamlit as st
import numpy as np
import plotly.graph_objects as go

st.set_page_config(page_title="Solar Sail Pro v1.2", page_icon="⚛", layout="wide")

st.title("🛰️ Программный комплекс моделирования межзвездного разгона космических аппаратов")
st.markdown("""
---
Данный симулятор предназначен для математического моделирования динамики разгона космического аппарата (КА), 
оснащенного идеальным солнечным парусом. Расчеты производятся на основе уравнений давления электромагнитного 
излучения и классической небесной механики Ньютона.
""")

# параметры
st.sidebar.header("🔧 Технические характеристики КА")
mass = st.sidebar.number_input("Масса космического аппарата, m (кг)", min_value=0.001, value=1.0, step=1.0)
area = st.sidebar.number_input("Эффективная площадь паруса, A (м²)", min_value=0.1, value=50.0, step=10.0)
reflectivity = st.sidebar.slider("Коэффициент отражения поверхности, η", 0.0, 1.0, 0.9)

st.sidebar.header("📍 Параметры стартовой позиции")
planet = st.sidebar.selectbox("Астрономический объект старта", ["Венера", "Земля", "Марс"])
altitude_km = st.sidebar.number_input("Высота исходной орбиты, h (км)", min_value=100, value=500, step=100)

st.sidebar.header("🚀 Целевые показатели")
target_dist_au = st.sidebar.slider("Расстояние участка разгона, R (а.е.)", 0.1, 50.0, 5.0)

# данные
planet_db = {
    "Венера": [2613, 4.867e24, 6051000, 0.72],
    "Земля": [1361, 5.972e24, 6371000, 1.0],
    "Марс": [589, 6.39e23, 3389000, 1.52]
}

I_solar, M_p, R_p, dist_sun_au = planet_db[planet]
G = 6.674e-11        
C = 299792458        
AU = 1.495978707e11  

# вычисл
r_start = R_p + (altitude_km * 1000)

p_light_pa = (I_solar / C) * (1 + reflectivity)  
accel = (p_light_pa * area) / mass               

v_escape_planet = np.sqrt(2 * G * M_p / r_start)     
v_escape_sun = 42100 / np.sqrt(dist_sun_au)          


frames_count = 100
s_range = np.linspace(0, target_dist_au * AU, frames_count)
v_curve = np.sqrt(2 * accel * s_range) 
final_v = v_curve[-1]

# РЕЗУЛЬТАТЫ 
st.subheader("📊 Ключевые расчетные параметры миссии")
col1, col2, col3, col4 = st.columns(4)

col1.metric("Ускорение аппарата", f"{accel:.5f} м/с²")
col2.metric("Давление излучения", f"{p_light_pa * 1e6:.2f} мкПа")
col3.metric("2-я космическая скорость", f"{v_escape_planet/1000:.2f} км/с")
col4.metric("3-я космическая скорость", f"{v_escape_sun/1000:.1f} км/с")

st.metric("Финальная теоретическая скорость (в конце расчетного участка)", f"{final_v/1000:.2f} км/с")

st.subheader("📈 Интерактивный кинематический график ")

x_au = s_range / AU
y_kms = v_curve / 1000

# график 
fig = go.Figure(
    data=[
        
        go.Scatter(x=x_au, y=y_kms, name="Расчетная траектория разгона", line=dict(color='rgba(0, 229, 255, 0.3)', width=2)),
        
        go.Scatter(x=[x_au[0]], y=[y_kms[0]], mode="markers+text", name="Текущее положение КА", 
                   marker=dict(color='#00E5FF', size=12, symbol="triangle-up-open-dot"))
    ],
    layout=go.Layout(
        xaxis=dict(range=[0, target_dist_au * 1.05], title="Пройденное расстояние от точки старта (а.е.)"),
        yaxis=dict(range=[0, max(y_kms[-1], v_escape_sun/1000) * 1.1], title="Скорость аппарата (км/с)"),
        template="plotly_dark",
        
        updatemenus=[dict(
            type="buttons",
            showactive=False,
            buttons=[
                dict(label="▶ Запуск анимации",
                     method="animate",
                     args=[None, dict(frame=dict(duration=40, redraw=False), fromcurrent=True, transition=dict(duration=0))]),
                dict(label="⏸ Пауза",
                     method="animate",
                     args=[[None], dict(frame=dict(duration=0, redraw=False), mode="immediate", transition=dict(duration=0))])
            ]
        )]
    ),
   
    frames=[go.Frame(data=[
        go.Scatter(x=x_au, y=y_kms), 
        go.Scatter(x=[x_au[i]], y=[y_kms[i]]) 
    ], name=str(i)) for i in range(frames_count)]
)

fig.add_hline(
    y=v_escape_sun/1000, 
    line_dash="dash", 
    line_color="#FF3D00", 
    annotation_text="Порог преодоления гравитации Солнца (3-я космическая)",
    annotation_position="bottom right"
)

st.plotly_chart(fig, use_container_width=True)

# закл
st.subheader("🏁 Анализ баллистических условий миссии")

status_parts = []
is_planet_escaped = final_v > v_escape_planet
is_sun_escaped = final_v > v_escape_sun

if is_planet_escaped:
    status_parts.append(f"Кинетическая энергия аппарата превосходит потенциальную энергию гравитационного поля планеты **{planet}**.")
else:
    status_parts.append(f"Энергия аппарата недостаточна для преодоления гравитационного колодца планеты **{planet}**.")

if is_sun_escaped:
    st.success(f"🌌 **ГИПЕРБОЛИЧЕСКИЙ СЦЕНАРИЙ (МЕЖЗВЕЗДНЫЙ ПОЛЕТ):** {' '.join(status_parts)} Развиваемая скорость превышает критический порог Третьей космической скорости. Аппарат гарантированно переходит на незамкнутую гиперболическую траекторию и **покидает пределы Солнечной системы**.")
else:
    st.warning(f"☀️ **СУБГИПЕРБОЛИЧЕСКИЙ СЦЕНАРИЙ (ВНУТРИСИСТЕМНЫЙ ПОЛЕТ):** {' '.join(status_parts)} Развиваемая скорость ниже порога Третьей космической скорости. КА останется гравитационно связанным с Солнцем и займет устойчивую эллиптическую (гелиоцентрическую) орбиту.")

t_seconds = final_v / accel
t_years = t_seconds / (3600 * 24 * 365.25)
st.info(f"⚛ **Хронометраж участка:** При неизменном векторе тяги прохождение расчетной дистанции ({target_dist_au} а.е.) займет приблизительно **{t_years:.2f}  земных лет**.")

# доп
with st.expander("📚 Физическое обоснование модели и допущения"):
    st.markdown(f"""
    1. **Формула давления света:** Вычисляется как $P = \\frac{{I}}{{c}}(1 + \\eta)$, где $I$ — интенсивность излучения (${I_solar}$ Вт/м² для объекта {planet}), $c$ — скорость света, $\\eta$ — зеркальность.
    2. **Допущения модели:** В текущей итерации алгоритма интенсивность излучения $I$ принята константной на протяжении всего отрезка пути, что применимо для первичной оценки динамики на коротких дистанциях, но требует интегрального исчисления при удалении от звезды из-за закона обратных квадратов ($I \\propto 1/r^2$).
    3. **Вторая космическая скорость ($v_2$):** Рассчитана для орбиты радиусом $R = {r_start/1000:.1f}$ км по формуле: $v_2 = \\sqrt{{\\frac{{2GM}}{{R}}}}$.
    """)



