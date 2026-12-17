import math
import streamlit as st

# ============================================================
# НАЛАШТУВАННЯ СТОРІНКИ
# ============================================================

st.set_page_config(
    page_title="Розрахунок сил РХБ захисту",
    page_icon="☢️",
    layout="centered",
    initial_sidebar_state="collapsed",
)

# ============================================================
# ІНІЦІАЛІЗАЦІЯ SESSION STATE (для кнопки "ОЧИСТИТИ")
# ============================================================

DEFAULTS = {
    "recon_route": 10.0,
    "recon_area": 5.0,
    "sanitary_productivity": 100.0,
    "special_degas_productivity": 5.0,
    "special_deactivation_productivity": 3.0,
    "recon_type": "Розвідка маршруту",
    "recon_volume": 10.0,
    "recon_time": 1.0,
    "sanitary_people": 100,
    "sanitary_time": 1.0,
    "special_type": "Дегазація",
    "special_volume": 20,
    "special_time": 1.0,
    "calculated": True,
}

for k, v in DEFAULTS.items():
    if k not in st.session_state:
        st.session_state[k] = v


def reset_all():
    for k, v in DEFAULTS.items():
        if k in (
            "recon_volume",
            "sanitary_people",
            "special_volume",
        ):
            st.session_state[k] = 0.0 if isinstance(v, float) else 0
        else:
            st.session_state[k] = v
    st.session_state["calculated"] = False


def do_calculate():
    st.session_state["calculated"] = True


# ============================================================
# CSS (У СТИЛІ ПЛАТФОРМИ ПІДТРИМКИ ХБРЯ ЗАГРОЗ)
# ============================================================

st.markdown(
    """
    <style>
    /* Приховуємо службові елементи Streamlit */
    #MainMenu, header, footer, [data-testid="stHeader"] {
        visibility: hidden !important;
        display: none !important;
    }

    /* Зовнішній темний фон сторінки */
    .stApp {
        background-color: #0b0f19 !important;
        color: #ffffff !important;
    }

    /* Обмежуємо ширину контейнера та додаємо жовту рамку навколо всього калькулятора */
    .block-container {
        max-width: 720px !important;
        margin: 18px auto 32px auto !important;
        padding: 24px 26px 26px 26px !important;
        background-color: #0f1624 !important;
        border: 2px solid #ffd700 !important;
        border-radius: 6px !important;
        box-shadow: 0 0 24px rgba(0, 0, 0, 0.65) !important;
    }

    /* Головний заголовок */
    h1 {
        color: #ffd700 !important;
        font-size: 22px !important;
        font-weight: 800 !important;
        text-align: center !important;
        text-transform: uppercase !important;
        letter-spacing: 0.4px !important;
        margin: 0 0 10px 0 !important;
        padding-bottom: 12px !important;
        border-bottom: 1px solid #ffd700 !important;
    }

    /* Заголовки розділів */
    h2 {
        color: #ffd700 !important;
        font-size: 16px !important;
        font-weight: 800 !important;
        text-transform: uppercase !important;
        margin: 18px 0 8px 0 !important;
        padding-bottom: 4px !important;
        border-bottom: 1px solid rgba(255, 215, 0, 0.35) !important;
    }

    /* Підзаголовки */
    h3 {
        color: #ffd700 !important;
        font-size: 14px !important;
        font-weight: 700 !important;
        margin: 12px 0 6px 0 !important;
    }

    /* Звичайний текст та підписи полів */
    p, label, [data-testid="stWidgetLabel"], [data-testid="stWidgetLabel"] * {
        color: #f3f4f6 !important;
        font-size: 14px !important;
        font-weight: 600 !important;
        opacity: 1 !important;
    }

    /* Поля вводу: темний фон + жовта рамка */
    [data-testid="stNumberInput"] > div {
        background-color: #161f30 !important;
        border: 1px solid #ffd700 !important;
        border-radius: 6px !important;
    }

    [data-testid="stNumberInput"] input {
        background-color: #161f30 !important;
        color: #ffffff !important;
        -webkit-text-fill-color: #ffffff !important;
        font-size: 15px !important;
        font-weight: 600 !important;
    }

    [data-testid="stNumberInput"] button {
        background-color: #1c273c !important;
        color: #ffd700 !important;
        border-left: 1px solid rgba(255, 215, 0, 0.35) !important;
    }

    /* Selectbox: темний фон + жовта рамка */
    [data-testid="stSelectbox"] [data-baseweb="select"] > div {
        background-color: #161f30 !important;
        border: 1px solid #ffd700 !important;
        border-radius: 6px !important;
        color: #ffffff !important;
    }

    [data-testid="stSelectbox"] [data-baseweb="select"] span,
    [data-testid="stSelectbox"] [data-baseweb="select"] input,
    [data-testid="stSelectbox"] svg {
        color: #ffffff !important;
        fill: #ffd700 !important;
        -webkit-text-fill-color: #ffffff !important;
    }

    /* Випадаюче меню */
    [data-baseweb="popover"],
    [data-baseweb="menu"] {
        background-color: #161f30 !important;
        border: 1px solid #ffd700 !important;
    }

    [data-baseweb="menu"] li {
        color: #ffffff !important;
    }

    [data-baseweb="menu"] li:hover {
        background-color: #24324d !important;
    }

    /* Radio */
    [data-testid="stRadio"] label,
    [data-testid="stRadio"] label * {
        color: #ffffff !important;
    }

    /* Розділювальна лінія */
    hr {
        border-color: rgba(255, 215, 0, 0.35) !important;
        margin: 14px 0 !important;
    }

    /* Кнопки: перша — жовта, друга — червона */
    div[data-testid="stHorizontalBlock"] .stButton > button {
        width: 100% !important;
        border-radius: 5px !important;
        font-weight: 800 !important;
        font-size: 14px !important;
        letter-spacing: 0.4px !important;
        padding: 10px 16px !important;
        border: none !important;
        text-transform: uppercase !important;
    }

    button[kind="primary"],
    button[kind="primary"] p,
    button[kind="primary"] span,
    button[kind="primary"] div {
        background-color: #ffd700 !important;
        color: #0b0f19 !important;
        -webkit-text-fill-color: #0b0f19 !important;
    }

    button[kind="primary"]:hover,
    button[kind="primary"]:hover p,
    button[kind="primary"]:hover span,
    button[kind="primary"]:hover div {
        background-color: #f0c800 !important;
        color: #0b0f19 !important;
        -webkit-text-fill-color: #0b0f19 !important;
    }

    button[kind="primary"]:hover {
        background-color: #f0c800 !important;
        color: #0b0f19 !important;
    }

    button[kind="secondary"] {
        background-color: #cc0000 !important;
        color: #ffffff !important;
    }

    button[kind="secondary"]:hover {
        background-color: #b30000 !important;
        color: #ffffff !important;
    }

    /* Картка результатів */
    .result-box {
        background-color: #121a2a;
        border: 1px solid #ffd700;
        border-radius: 6px;
        padding: 14px 18px;
        margin-top: 12px;
    }

    .result-section-title {
        color: #ffd700;
        font-size: 14px;
        font-weight: 800;
        text-transform: uppercase;
        margin: 6px 0 4px 0;
    }

    .result-row {
        display: flex;
        justify-content: space-between;
        align-items: center;
        padding: 7px 0;
        border-bottom: 1px solid #243047;
        font-size: 14px;
        color: #e5e7eb;
    }

    .result-row:last-child {
        border-bottom: none;
    }

    .result-val {
        color: #38bdf8;
        font-weight: 700;
    }

    .result-total {
        color: #ffd700;
        font-weight: 800;
        font-size: 16px;
    }

    .result-error {
        color: #f87171;
        font-size: 13px;
        font-weight: 600;
        padding: 6px 0;
    }

    /* Мобільна адаптація */
    @media (max-width: 768px) {
        .block-container {
            margin: 8px 6px 20px 6px !important;
            padding: 16px 14px 18px 14px !important;
        }
        h1 {
            font-size: 18px !important;
        }
        h2 {
            font-size: 14px !important;
        }
        .result-row {
            flex-direction: column;
            align-items: flex-start;
            gap: 2px;
        }
    }
    </style>
    """,
    unsafe_allow_html=True,
)


# ============================================================
# ФУНКЦІЯ РОЗРАХУНКУ
# ============================================================

def calculate_units(volume, productivity, time):
    if volume <= 0:
        return 0
    if productivity <= 0 or time <= 0:
        return None
    return math.ceil(volume / (productivity * time))


# ============================================================
# ЗАГОЛОВОК
# ============================================================

st.title("РОЗРАХУНОК СИЛ РХБ ЗАХИСТУ")


# ============================================================
# 1. МОЖЛИВОСТІ ОДНОГО ВІДДІЛЕННЯ
# ============================================================

st.header("1. Можливості одного відділення (заповнюється оператором)")

st.subheader("Відділення РХ розвідки (1 СМРХР)")
col1, col2 = st.columns(2)
with col1:
    recon_route = st.number_input(
        "Розвідка маршруту, км/год:",
        min_value=0.0,
        step=1.0,
        key="recon_route",
    )
with col2:
    recon_area = st.number_input(
        "Розвідка району, км²/год:",
        min_value=0.0,
        step=1.0,
        key="recon_area",
    )

st.subheader("Відділення санітарної обробки (1 комплект сан. обробки)")
sanitary_productivity = st.number_input(
    "Санітарна обробка, осіб/год:",
    min_value=0.0,
    step=10.0,
    key="sanitary_productivity",
)

st.subheader("Відділення спеціальної обробки (1 СМРХЗ)")
col1, col2 = st.columns(2)
with col1:
    special_degas_productivity = st.number_input(
        "Дегазація (дезінфекція), од./год:",
        min_value=0.0,
        step=1.0,
        key="special_degas_productivity",
    )
with col2:
    special_deactivation_productivity = st.number_input(
        "Дезактивація, од./год:",
        min_value=0.0,
        step=1.0,
        key="special_deactivation_productivity",
    )


# ============================================================
# 2. ВХІДНІ ДАНІ ДЛЯ РОЗРАХУНКУ
# ============================================================

st.header("2. Вхідні дані для розрахунку")

# РХ розвідка
st.subheader("РХ розвідка")
recon_type = st.selectbox(
    "Вид РХ розвідки:",
    ["Розвідка маршруту", "Розвідка району"],
    key="recon_type",
)
recon_volume_unit = "км" if recon_type == "Розвідка маршруту" else "км²"
recon_productivity_unit = (
    "км/год" if recon_type == "Розвідка маршруту" else "км²/год"
)
col1, col2 = st.columns(2)
with col1:
    recon_volume = st.number_input(
        f"Обсяг завдання, {recon_volume_unit}:",
        min_value=0.0,
        step=1.0,
        key="recon_volume",
    )
with col2:
    recon_time = st.number_input(
        "Час на виконання, год:",
        min_value=0.1,
        step=0.5,
        key="recon_time",
    )

# Санітарна обробка
st.subheader("Санітарна обробка")
col1, col2 = st.columns(2)
with col1:
    sanitary_people = st.number_input(
        "Кількість людей, осіб:",
        min_value=0,
        step=10,
        key="sanitary_people",
    )
with col2:
    sanitary_time = st.number_input(
        "Час на виконання, год:",
        min_value=0.1,
        step=0.5,
        key="sanitary_time",
    )

# Спеціальна обробка
st.subheader("Спеціальна обробка")
special_type = st.radio(
    "Вид спеціальної обробки:",
    ["Дегазація", "Дезактивація", "Дезінфекція"],
    horizontal=True,
    key="special_type",
)
col1, col2 = st.columns(2)
with col1:
    special_volume = st.number_input(
        "Кількість техніки, од.:",
        min_value=0,
        step=1,
        key="special_volume",
    )
with col2:
    special_time = st.number_input(
        "Час на виконання, год:",
        min_value=0.1,
        step=0.5,
        key="special_time",
    )


# ============================================================
# КНОПКИ КЕРУВАННЯ
# ============================================================

st.write("")
btn_col1, btn_col2 = st.columns(2)
with btn_col1:
    st.button("РОЗРАХУВАТИ", type="primary", on_click=do_calculate, use_container_width=True)
with btn_col2:
    st.button("ОЧИСТИТИ", type="secondary", on_click=reset_all, use_container_width=True)


# ============================================================
# РОЗРАХУНОК
# ============================================================

recon_productivity = (
    recon_route if recon_type == "Розвідка маршруту" else recon_area
)
selected_special_productivity = (
    special_deactivation_productivity
    if special_type == "Дезактивація"
    else special_degas_productivity
)

if st.session_state["calculated"]:
    recon_units = calculate_units(recon_volume, recon_productivity, recon_time)
    sanitary_units = calculate_units(
        sanitary_people, sanitary_productivity, sanitary_time
    )
    special_units = calculate_units(
        special_volume, selected_special_productivity, special_time
    )
else:
    recon_units = "-"
    sanitary_units = "-"
    special_units = "-"


# ============================================================
# 3. РЕЗУЛЬТАТИ РОЗРАХУНКУ (КАРТКА В СТИЛІ ПЛАТФОРМИ)
# ============================================================

def render_row(label, value, is_total=False):
    cls = "result-total" if is_total else "result-val"
    return f'<div class="result-row"><span>{label}</span><span class="{cls}">{value}</span></div>'


html_parts = ['<div class="result-box">']

# РХ розвідка
html_parts.append('<div class="result-section-title">РХ розвідка</div>')
if recon_units is None:
    html_parts.append(
        '<div class="result-error">Неможливо виконати розрахунок: можливість відділення повинна бути більше 0.</div>'
    )
else:
    html_parts.append(
        render_row(
            f"{recon_type} ({recon_volume:.1f} {recon_volume_unit} за {recon_time:.1f} год)",
            f"{recon_productivity:.1f} {recon_productivity_unit}",
        )
    )
    html_parts.append(
        render_row("Потрібно відділень РХ розвідки:", f"{recon_units} відд.", is_total=True)
    )

# Санітарна обробка
html_parts.append('<div class="result-section-title">Санітарна обробка</div>')
if sanitary_units is None:
    html_parts.append(
        '<div class="result-error">Неможливо виконати розрахунок: можливість відділення повинна бути більше 0.</div>'
    )
else:
    html_parts.append(
        render_row(
            f"Особовий склад ({sanitary_people} осіб за {sanitary_time:.1f} год)",
            f"{sanitary_productivity:.1f} осіб/год",
        )
    )
    html_parts.append(
        render_row("Потрібно відділень санітарної обробки:", f"{sanitary_units} відд.", is_total=True)
    )

# Спеціальна обробка
html_parts.append('<div class="result-section-title">Спеціальна обробка</div>')
if special_units is None:
    html_parts.append(
        '<div class="result-error">Неможливо виконати розрахунок: можливість відділення повинна бути більше 0.</div>'
    )
else:
    html_parts.append(
        render_row(
            f"{special_type} ({special_volume} од. за {special_time:.1f} год)",
            f"{selected_special_productivity:.1f} од./год",
        )
    )
    html_parts.append(
        render_row("Потрібно відділень спеціальної обробки:", f"{special_units} відд.", is_total=True)
    )

html_parts.append("</div>")
st.markdown("".join(html_parts), unsafe_allow_html=True)
