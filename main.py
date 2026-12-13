
import streamlit as st
import random
import math
import time
from streamlit_autorefresh import st_autorefresh

st.set_page_config(
    page_title="Gold Clicker",
    page_icon="🪙",
    layout="centered"
)

# -------------------------
# 게임 데이터 초기화
# -------------------------

defaults = {
    "gold": 0,
    "power": 1,
    "price": 50,
    "clicks": 0,
    "auto_owned": False,
    "last_auto_time": time.time()
}

for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value

# -------------------------
# 오토 클릭커 자동 수익
# -------------------------

if st.session_state.auto_owned:
    now = time.time()
    elapsed = now - st.session_state.last_auto_time
    earned_seconds = int(elapsed)

    if earned_seconds > 0:
        st.session_state.gold += earned_seconds
        st.session_state.last_auto_time += earned_seconds

    st_autorefresh(
        interval=1000,
        key="auto_refresh"
    )

# -------------------------
# 디자인
# -------------------------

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

.gold {
    color: #ffd43b;
    font-size: 42px;
    font-weight: bold;
    text-align: center;
}

.stat {
    background: #252a3a;
    padding: 15px;
    border-radius: 12px;
    text-align: center;
}
</style>
""", unsafe_allow_html=True)

# -------------------------
# 게임 화면
# -------------------------

st.title("🪙 GOLD CLICKER")

st.markdown(
    f'<div class="gold">{st.session_state.gold:,} GOLD</div>',
    unsafe_allow_html=True
)

col1, col2 = st.columns(2)

with col1:
    st.metric("총 클릭 횟수", f"{st.session_state.clicks:,}")

with col2:
    st.metric("클릭당 골드", f"+{st.session_state.power}")

if st.session_state.auto_owned:
    st.success("🤖 오토 클릭커 작동 중! 초당 +1 GOLD")

st.divider()

# -------------------------
# 클릭 버튼
# -------------------------

if st.button("🪙 GOLD 획득!", use_container_width=True):
    st.session_state.clicks += 1
    st.session_state.gold += st.session_state.power
    st.rerun()

st.divider()

# -------------------------
# 상점
# -------------------------

st.header("🛒 업그레이드 상점")

st.subheader("⚡ 클릭 강화")

st.write("구매하면 클릭당 골드 획득량이 +1 증가합니다.")

st.write(f"현재 가격: **{st.session_state.price:,} GOLD**")

st.caption("다음 구매 가격 상승 확률")

st.write("🟢 50% 확률 → 가격 1.5배")
st.write("🟡 45% 확률 → 가격 2배")
st.write("🔵 5% 확률 → 가격 1.1배")

if st.button("클릭 강화 구매", use_container_width=True):

    if st.session_state.gold >= st.session_state.price:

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

        st.success(f"업그레이드 성공! {result}")

    else:
        st.error("골드가 부족합니다!")

    st.rerun()

# -------------------------
# 오토 클릭커
# -------------------------

if st.session_state.clicks >= 1000:

    st.divider()
    st.subheader("🤖 오토 클릭커")

    st.write("자동으로 1초마다 골드 +1을 획득합니다.")
    st.write("가격: **10,000 GOLD**")

    if st.session_state.auto_owned:
        st.success("오토 클릭커를 보유하고 있습니다!")

    else:
        if st.button("오토 클릭커 구매", use_container_width=True):

            if st.session_state.gold >= 10000:

                st.session_state.gold -= 10000
                st.session_state.auto_owned = True
                st.session_state.last_auto_time = time.time()

                st.success("오토 클릭커 구매 성공!")

            else:
                st.error("골드가 부족합니다!")

            st.rerun()

else:
    st.divider()
    remaining = 1000 - st.session_state.clicks

    st.info(
        f"🤖 오토 클릭커 해금까지 {remaining:,}번 클릭이 남았습니다!"
    )

st.divider()

st.caption("GOLD CLICKER | Have fun!")
