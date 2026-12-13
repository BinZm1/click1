
import streamlit as st
import random
import math
import time

st.set_page_config(
    page_title="Gold Clicker",
    page_icon="🪙",
    layout="centered"
)

# =========================
# 게임 데이터 초기화
# =========================

defaults = {
    "gold": 0,
    "power": 1,
    "price": 50,
    "clicks": 0,

    # 크리티컬
    "critical_chance": 0,
    "critical_price": 500,
    "critical_hits": 0,

    # 오토 클릭커
    "auto_owned": False,
    "auto_power": 1,
    "auto_interval": 1.0,
    "auto_upgrade_price": 25000,
    "last_auto_time": time.time(),

    # 알림
    "notice": "",
    "notice_type": "info"
}

for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value


# =========================
# 알림 기능
# =========================

def notify(message, kind="info"):
    st.session_state.notice = message
    st.session_state.notice_type = kind


# =========================
# 수동 클릭
# =========================

def click_gold():

    is_critical = (
        random.random()
        < st.session_state.critical_chance / 100
    )

    if is_critical:

        # 크리티컬: 골드 2배, 클릭 수 2배
        st.session_state.gold += st.session_state.power * 2
        st.session_state.clicks += 2
        st.session_state.critical_hits += 1

        notify(
            f"⚡ CRITICAL!! +{st.session_state.power * 2} GOLD! 클릭 +2!",
            "success"
        )

    else:

        st.session_state.gold += st.session_state.power
        st.session_state.clicks += 1

        notify(
            f"+{st.session_state.power} GOLD 획득!",
            "info"
        )


# =========================
# 클릭 강화 구매
# =========================

def buy_click_upgrade():

    if st.session_state.gold < st.session_state.price:
        notify("골드가 부족합니다!", "error")
        return

    st.session_state.gold -= st.session_state.price
    st.session_state.power += 1

    chance = random.random()

    if chance < 0.50:
        multiplier = 1.5
        result = "1.5배 상승!"

    elif chance < 0.95:
        multiplier = 2.0
        result = "2배 상승!"

    else:
        multiplier = 1.1
        result = "1.1배 상승!"

    st.session_state.price = math.floor(
        st.session_state.price * multiplier + 0.5
    )

    notify(f"클릭 강화 성공! {result}", "success")


# =========================
# 크리티컬 구매
# =========================

def buy_critical():

    if st.session_state.critical_chance >= 50:
        notify("크리티컬 확률이 최대치입니다!", "info")
        return

    if st.session_state.gold < st.session_state.critical_price:
        notify("골드가 부족합니다!", "error")
        return

    # 구매 비용
    st.session_state.gold -= st.session_state.critical_price

    # 확률 1% 증가
    st.session_state.critical_chance += 1

    # 다음 가격 50% 상승
    st.session_state.critical_price = math.floor(
        st.session_state.critical_price * 1.5 + 0.5
    )

    notify(
        f"크리티컬 확률 +1%! 현재 {st.session_state.critical_chance}%",
        "success"
    )


# =========================
# 오토 클릭커 구매
# =========================

def buy_auto():

    if st.session_state.gold < 10000:
        notify("골드가 부족합니다!", "error")
        return

    st.session_state.gold -= 10000
    st.session_state.auto_owned = True
    st.session_state.last_auto_time = time.time()

    notify("오토 클릭커 구매 성공!", "success")


# =========================
# 오토 클릭커 업그레이드
# =========================

def buy_auto_upgrade():

    if st.session_state.auto_interval <= 0.10:
        notify("오토 클릭커 속도가 최대치입니다!", "info")
        return

    if st.session_state.gold < st.session_state.auto_upgrade_price:
        notify("골드가 부족합니다!", "error")
        return

    st.session_state.gold -= st.session_state.auto_upgrade_price

    # 자동 획득량 +1
    st.session_state.auto_power += 1

    # 획득 간격 0.05초 감소
    st.session_state.auto_interval = round(
        max(0.10, st.session_state.auto_interval - 0.05),
        2
    )

    # 가격 2배
    st.session_state.auto_upgrade_price *= 2

    st.session_state.last_auto_time = time.time()

    notify("오토 클릭커 업그레이드 성공!", "success")


# =========================
# 디자인
# =========================

st.markdown("""
<style>
.stApp {
    background-color: #171923;
    color: white;
}

h1 {
    color: #ffd43b !important;
    text-align: center;
}

h2, h3 {
    color: #f5d16b !important;
}

div.stButton > button {
    border-radius: 12px;
    min-height: 48px;
    font-weight: bold;
}

.gold-display {
    color: #ffd43b;
    text-align: center;
    font-size: 42px;
    font-weight: bold;
}

.critical-box {
    background: #3a2533;
    padding: 15px;
    border-radius: 12px;
    border: 1px solid #f05b85;
    margin: 10px 0;
}
</style>
""", unsafe_allow_html=True)


# =========================
# 게임 제목
# =========================

st.title("🪙 GOLD CLICKER")


# =========================
# 알림 표시
# =========================

if st.session_state.notice:

    kind = st.session_state.notice_type

    if kind == "success":
        st.success(st.session_state.notice)

    elif kind == "error":
        st.error(st.session_state.notice)

    else:
        st.info(st.session_state.notice)

    st.session_state.notice = ""


# =========================
# 자동 골드 획득 시스템
# =========================

@st.fragment(
    run_every=(
        st.session_state.auto_interval
        if st.session_state.auto_owned
        else None
    )
)
def auto_gold_display():

    if st.session_state.auto_owned:

        now = time.time()

        elapsed = now - st.session_state.last_auto_time

        interval = st.session_state.auto_interval

        earned_ticks = int(elapsed / interval)

        if earned_ticks > 0:

            st.session_state.gold += (
                earned_ticks * st.session_state.auto_power
            )

            st.session_state.last_auto_time += (
                earned_ticks * interval
            )

    st.markdown(
        f"""
        <div class="gold-display">
            🪙 {st.session_state.gold:,} GOLD
        </div>
        """,
        unsafe_allow_html=True
    )

    if st.session_state.auto_owned:
        st.success(
            f"🤖 자동 획득: {st.session_state.auto_power} GOLD "
            f"/ {st.session_state.auto_interval:.2f}초"
        )


auto_gold_display()


# =========================
# 능력치
# =========================

col1, col2 = st.columns(2)

with col1:
    st.metric(
        "총 클릭 횟수",
        f"{st.session_state.clicks:,}"
    )

with col2:
    st.metric(
        "클릭당 골드",
        f"+{st.session_state.power}"
    )

st.metric(
    "크리티컬 확률",
    f"{st.session_state.critical_chance}%"
)

st.divider()


# =========================
# 클릭 버튼
# =========================

st.button(
    "🪙 GOLD 획득!",
    use_container_width=True,
    on_click=click_gold
)

st.divider()


# =========================
# 상점
# =========================

st.header("🛒 업그레이드 상점")


# -------------------------
# 클릭 강화
# -------------------------

st.subheader("⚡ 클릭 강화")

st.write("클릭당 골드 획득량 +1")
st.write(f"현재 가격: **{st.session_state.price:,} GOLD**")

st.caption("구매 후 다음 가격 상승 확률")

st.write("🟢 50% 확률 → 가격 1.5배")
st.write("🟡 45% 확률 → 가격 2배")
st.write("🔵 5% 확률 → 가격 1.1배")

st.button(
    "클릭 강화 구매",
    use_container_width=True,
    on_click=buy_click_upgrade
)


# -------------------------
# 크리티컬 상점
# -------------------------

st.divider()

st.subheader("💥 크리티컬 강화")

st.markdown(
    f"""
    <div class="critical-box">
        <h2>⚡ {st.session_state.critical_chance}%</h2>
        <p>현재 크리티컬 확률</p>
        <p>성공하면 골드 2배 + 클릭 수 2배!</p>
    </div>
    """,
    unsafe_allow_html=True
)

st.write("업그레이드 효과: 크리티컬 확률 +1%")
st.write("최대 확률: 50%")

if st.session_state.critical_chance < 50:

    st.write(
        f"다음 업그레이드 가격: "
        f"**{st.session_state.critical_price:,} GOLD**"
    )

    st.caption(
        f"다음 구매 후 확률: "
        f"{st.session_state.critical_chance + 50}%"
    )

    st.button(
        "💥 크리티컬 업그레이드 구매",
        use_container_width=True,
        on_click=buy_critical
    )

else:

    st.success("크리티컬 확률 최대치 달성! 50%")


# -------------------------
# 오토 클릭커
# -------------------------

st.divider()

st.header("🤖 오토 클릭커")

if st.session_state.clicks >= 1000:

    if not st.session_state.auto_owned:

        st.write("가격: **10,000 GOLD**")
        st.write("1초마다 자동으로 GOLD +1")

        st.button(
            "오토 클릭커 구매",
            use_container_width=True,
            on_click=buy_auto
        )

    else:

        st.success("오토 클릭커 보유 중!")

        st.write(
            f"자동 획득량: **{st.session_state.auto_power} GOLD**"
        )

        st.write(
            f"획득 간격: **{st.session_state.auto_interval:.2f}초**"
        )

        st.write(
            f"업그레이드 가격: "
            f"**{st.session_state.auto_upgrade_price:,} GOLD**"
        )

        st.write("업그레이드 시 자동 골드 +1 및 간격 -0.05초")

        st.button(
            "⚙️ 오토 클릭커 업그레이드",
            use_container_width=True,
            disabled=(st.session_state.auto_interval <= 0.10),
            on_click=buy_auto_upgrade
        )

else:

    st.info(
        f"오토 클릭커 해금까지 "
        f"{1000 - st.session_state.clicks:,}번 클릭이 남았습니다."
    )


# =========================
# 통계
# =========================

st.divider()

st.subheader("📊 게임 통계")

st.write(f"총 클릭 횟수: {st.session_state.clicks:,}")
st.write(f"크리티컬 성공 횟수: {st.session_state.critical_hits:,}")
st.write(f"현재 크리티컬 확률: {st.session_state.critical_chance}%")
st.write(f"현재 클릭당 골드: {st.session_state.power}")

st.caption("GOLD CLICKER | Have fun!")
