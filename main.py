
import streamlit as st
import random
import math

st.set_page_config(
    page_title="Gold Clicker",
    page_icon="🪙",
    layout="centered"
)

# -------------------------
# 게임 데이터
# -------------------------

defaults = {
    "gold": 0,
    "power": 1,
    "price": 50,
    "clicks": 0,
    "auto_owned": False,
    "auto_power": 1,
    "auto_interval": 1.0,
    "auto_upgrade_price": 25000
}

for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value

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
</style>
""", unsafe_allow_html=True)

st.title("🪙 GOLD CLICKER")

# -------------------------
# 자동 골드 표시 및 획득
# -------------------------

@st.fragment(
    run_every=(
        st.session_state.auto_interval
        if st.session_state.auto_owned
        else None
    )
)
def auto_system():

    if st.session_state.auto_owned:
        st.session_state.gold += st.session_state.auto_power

    st.markdown(
        f"""
        <h1 style="color:#ffd43b;text-align:center">
        🪙 {st.session_state.gold:,} GOLD
        </h1>
        """,
        unsafe_allow_html=True
    )

    if st.session_state.auto_owned:
        st.success(
            f"🤖 자동 획득: {st.session_state.auto_power} 골드 "
            f"/ {st.session_state.auto_interval:.2f}초"
        )

auto_system()

# -------------------------
# 능력치
# -------------------------

col1, col2 = st.columns(2)

with col1:
    st.metric("총 클릭 횟수", f"{st.session_state.clicks:,}")

with col2:
    st.metric("클릭당 골드", f"+{st.session_state.power}")

st.divider()

# -------------------------
# 수동 클릭
# -------------------------

if st.button("🪙 GOLD 획득!", use_container_width=True):

    st.session_state.clicks += 1
    st.session_state.gold += st.session_state.power

    st.rerun()

st.divider()

# -------------------------
# 클릭 강화 상점
# -------------------------

st.header("🛒 상점")

st.subheader("⚡ 클릭 강화")

st.write("클릭당 골드 획득량 +1")
st.write(f"가격: **{st.session_state.price:,} GOLD**")

st.markdown("### 🎲 다음 가격 상승 확률")
st.write("🟢 50% → 가격 1.5배")
st.write("🟡 45% → 가격 2배")
st.write("🔵 5% → 가격 1.1배")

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

        st.success(f"구매 성공! {result}")

    else:
        st.error("골드가 부족합니다!")

    st.rerun()

# -------------------------
# 오토 클릭커 구매
# -------------------------

if st.session_state.clicks >= 1000:

    st.divider()
    st.subheader("🤖 오토 클릭커")

    if not st.session_state.auto_owned:

        st.write("가격: **10,000 GOLD**")
        st.write("1초마다 자동으로 골드 +1")

        if st.button("오토 클릭커 구매", use_container_width=True):

            if st.session_state.gold >= 10000:

                st.session_state.gold -= 10000
                st.session_state.auto_owned = True

                st.success("오토 클릭커 구매 성공!")

            else:
                st.error("골드가 부족합니다!")

            st.rerun()

    else:
        st.success("오토 클릭커 보유 중!")

        st.write(
            f"현재 자동 획득량: **{st.session_state.auto_power} 골드**"
        )

        st.write(
            f"현재 획득 간격: **{st.session_state.auto_interval:.2f}초**"
        )

        st.divider()

        # -------------------------
        # 오토 클릭커 업그레이드
        # -------------------------

        st.subheader("⚙️ 오토 클릭커 강화")

        st.write("구매 효과:")
        st.write("• 자동 획득 골드 +1")
        st.write("• 자동 획득 간격 -0.05초")

        st.write(
            f"업그레이드 가격: **{st.session_state.auto_upgrade_price:,} GOLD**"
        )

        if st.button("오토 클릭커 업그레이드", use_container_width=True):

            if st.session_state.gold >= st.session_state.auto_upgrade_price:

                if st.session_state.auto_interval > 0.10:

                    st.session_state.gold -= st.session_state.auto_upgrade_price

                    st.session_state.auto_power += 1

                    st.session_state.auto_interval = round(
                        max(0.10, st.session_state.auto_interval - 0.05),
                        2
                    )

                    st.session_state.auto_upgrade_price *= 2

                    st.success("오토 클릭커 업그레이드 성공!")

                else:
                    st.error("자동 획득 속도가 최대치에 도달했습니다!")

            else:
                st.error("골드가 부족합니다!")

            st.rerun()

else:

    st.divider()

    st.info(
        f"오토 클릭커 해금까지 "
        f"{1000 - st.session_state.clicks:,}번 클릭이 남았습니다."
    )

st.divider()

st.caption("GOLD CLICKER")
