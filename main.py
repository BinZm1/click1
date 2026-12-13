
import streamlit as st
import random
import math

st.set_page_config(
    page_title="Gold Clicker",
    page_icon="🪙",
    layout="centered"
)

# 게임 데이터 초기화
if "gold" not in st.session_state:
    st.session_state.gold = 0

if "power" not in st.session_state:
    st.session_state.power = 1

if "price" not in st.session_state:
    st.session_state.price = 50

# 디자인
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

st.markdown(
    f"<h1>{st.session_state.gold:,} GOLD</h1>",
    unsafe_allow_html=True
)

st.markdown(
    f"<h3 style='text-align:center'>클릭당 +{st.session_state.power} Gold</h3>",
    unsafe_allow_html=True
)

st.divider()

# 골드 획득
if st.button("🪙 GOLD 획득!", use_container_width=True):
    st.session_state.gold += st.session_state.power
    st.rerun()

st.divider()

# 상점
st.subheader("🛒 업그레이드 상점")

st.write("클릭당 골드 획득량 +1")
st.write(f"현재 가격: **{st.session_state.price:,} Gold**")

if st.button("업그레이드 구매", use_container_width=True):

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

        st.success(f"구매 성공! 다음 가격 {result}")

    else:
        st.error("골드가 부족합니다!")

    st.rerun()

st.divider()

st.caption("GOLD CLICKER | 나만의 클릭커 게임")
