
import streamlit as st
import random
import math
import time

# ==============================
# 기본 설정
# ==============================

st.set_page_config(
    page_title="GOLD CLICKER",
    page_icon="🪙",
    layout="centered"
)

# ==============================
# 게임 데이터
# ==============================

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

    # 고양이
    "cat_owned": False,
    "cat_interval": 10,
    "cat_upgrade_price": 100,
    "cat_last_time": time.time(),
    "cat_total_earned": 0,

    # 강아지
    "dog_owned": False,
    "dog_interval": 15,
    "dog_upgrade_price": 100,
    "dog_last_time": time.time(),
    "dog_total_earned": 0,

    # 성장 미션
    "claimed_milestones": [],

    # 알림
    "notice": "",
    "notice_type": "info"
}

for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value


# ==============================
# 성장 미션 목록
# ==============================

MILESTONES = [
    (100, "🥉 첫 번째 도전", 250),
    (250, "🥈 성실한 광부", 500),
    (500, "🥇 금광 탐험가", 1500),
    (750, "💎 황금의 전설", 3000)
]


# ==============================
# 알림
# ==============================

def notify(message, kind="info"):
    st.session_state.notice = message
    st.session_state.notice_type = kind


# ==============================
# 미션 보상 확인
# ==============================

def check_milestones():

    claimed = set(st.session_state.claimed_milestones)
    completed = []

    for target, name, reward in MILESTONES:

        if (
            st.session_state.clicks >= target
            and target not in claimed
        ):

            st.session_state.gold += reward
            claimed.add(target)

            completed.append(
                f"{name} 달성! +{reward:,} GOLD"
            )

    st.session_state.claimed_milestones = sorted(claimed)

    return completed


# ==============================
# 클릭 시스템
# ==============================

def click_gold():

    is_critical = (
        random.random()
        < st.session_state.critical_chance / 100
    )

    if is_critical:

        earned = st.session_state.power * 2

        st.session_state.gold += earned
        st.session_state.clicks += 2
        st.session_state.critical_hits += 1

        message = (
            f"⚡ CRITICAL! +{earned} GOLD! 클릭 +2!"
        )

    else:

        earned = st.session_state.power

        st.session_state.gold += earned
        st.session_state.clicks += 1

        message = f"+{earned} GOLD 획득!"

    # 미션 보상 확인
    rewards = check_milestones()

    if rewards:
        message += " | 🏆 " + " / ".join(rewards)

    notify(
        message,
        "success" if is_critical or rewards else "info"
    )


# ==============================
# 클릭 강화 구매
# ==============================

def buy_click_upgrade():

    price = st.session_state.price

    if st.session_state.gold < price:
        notify("골드가 부족합니다!", "error")
        return

    st.session_state.gold -= price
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
        price * multiplier + 0.5
    )

    notify(
        f"클릭 강화 성공! {result}",
        "success"
    )


# ==============================
# 크리티컬 구매
# ==============================

def buy_critical():

    if st.session_state.critical_chance >= 50:
        notify("크리티컬 확률 최대치입니다!", "info")
        return

    price = st.session_state.critical_price

    if st.session_state.gold < price:
        notify("골드가 부족합니다!", "error")
        return

    st.session_state.gold -= price
    st.session_state.critical_chance += 1

    st.session_state.critical_price = math.floor(
        price * 1.5 + 0.5
    )

    notify(
        f"크리티컬 확률 +1%! 현재 {st.session_state.critical_chance}%",
        "success"
    )


# ==============================
# 오토 클릭커 구매
# ==============================

def buy_auto():

    if st.session_state.gold < 10000:
        notify("골드가 부족합니다!", "error")
        return

    st.session_state.gold -= 10000
    st.session_state.auto_owned = True
    st.session_state.last_auto_time = time.time()

    notify("🤖 오토 클릭커 구매 성공!", "success")


# ==============================
# 오토 클릭커 강화
# ==============================

def buy_auto_upgrade():

    if st.session_state.auto_interval <= 0.10:
        notify("최대 속도에 도달했습니다!", "info")
        return

    price = st.session_state.auto_upgrade_price

    if st.session_state.gold < price:
        notify("골드가 부족합니다!", "error")
        return

    st.session_state.gold -= price

    st.session_state.auto_power += 1

    st.session_state.auto_interval = round(
        max(
            0.10,
            st.session_state.auto_interval - 0.05
        ),
        2
    )

    st.session_state.auto_upgrade_price *= 2

    st.session_state.last_auto_time = time.time()

    notify("오토 클릭커 강화 성공!", "success")


# ==============================
# 고양이 구매
# ==============================

def buy_cat():

    if st.session_state.cat_owned:
        return

    if st.session_state.gold < 2500:
        notify("골드가 부족합니다!", "error")
        return

    st.session_state.gold -= 2500
    st.session_state.cat_owned = True
    st.session_state.cat_last_time = time.time()

    notify("🐱 고양이를 구매했습니다!", "success")


# ==============================
# 강아지 구매
# ==============================

def buy_dog():

    if st.session_state.dog_owned:
        return

    if st.session_state.gold < 2500:
        notify("골드가 부족합니다!", "error")
        return

    st.session_state.gold -= 2500
    st.session_state.dog_owned = True
    st.session_state.dog_last_time = time.time()

    notify("🐶 강아지를 구매했습니다!", "success")


# ==============================
# 고양이 업그레이드
# ==============================

def upgrade_cat():

    if st.session_state.cat_interval <= 1:
        notify("고양이 속도가 최대입니다!", "info")
        return

    price = st.session_state.cat_upgrade_price

    if st.session_state.gold < price:
        notify("골드가 부족합니다!", "error")
        return

    st.session_state.gold -= price

    st.session_state.cat_interval = max(
        1,
        st.session_state.cat_interval - 1
    )

    st.session_state.cat_upgrade_price *= 5
    st.session_state.cat_last_time = time.time()

    notify("🐱 고양이 업그레이드 성공!", "success")


# ==============================
# 강아지 업그레이드
# ==============================

def upgrade_dog():

    if st.session_state.dog_interval <= 1:
        notify("강아지 속도가 최대입니다!", "info")
        return

    price = st.session_state.dog_upgrade_price

    if st.session_state.gold < price:
        notify("골드가 부족합니다!", "error")
        return

    st.session_state.gold -= price

    st.session_state.dog_interval = max(
        1,
        st.session_state.dog_interval - 1
    )

    st.session_state.dog_upgrade_price *= 5
    st.session_state.dog_last_time = time.time()

    notify("🐶 강아지 업그레이드 성공!", "success")


# ==============================
# 디자인
# ==============================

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

.gold-box {
    background-color: #252a3a;
    padding: 15px;
    border-radius: 14px;
    text-align: center;
    border: 1px solid #454b60;
}

.pet-box {
    background-color: #252a3a;
    padding: 15px;
    border-radius: 14px;
    border: 1px solid #454b60;
}
</style>
""", unsafe_allow_html=True)


# ==============================
# 게임 제목
# ==============================

st.title("🪙 GOLD CLICKER")


# ==============================
# 알림 표시
# ==============================

if st.session_state.notice:

    kind = st.session_state.notice_type

    if kind == "success":
        st.success(st.session_state.notice)

    elif kind == "error":
        st.error(st.session_state.notice)

    else:
        st.info(st.session_state.notice)

    st.session_state.notice = ""


# ==============================
# 자동 수익 시스템
# ==============================

has_producer = (
    st.session_state.auto_owned
    or st.session_state.cat_owned
    or st.session_state.dog_owned
)


@st.fragment(
    run_every=1.0 if has_producer else None
)
def passive_income():

    now = time.time()

    # 오토 클릭커
    if st.session_state.auto_owned:

        interval = st.session_state.auto_interval

        elapsed = max(
            0,
            now - st.session_state.last_auto_time
        )

        ticks = int(elapsed / interval)

        if ticks > 0:

            st.session_state.gold += (
                ticks * st.session_state.auto_power
            )

            st.session_state.last_auto_time += (
                ticks * interval
            )

    # 고양이
    if st.session_state.cat_owned:

        interval = st.session_state.cat_interval

        elapsed = max(
            0,
            now - st.session_state.cat_last_time
        )

        ticks = int(elapsed / interval)

        if ticks > 0:

            earnings = sum(
                random.randint(100, 200)
                for _ in range(ticks)
            )

            st.session_state.gold += earnings
            st.session_state.cat_total_earned += earnings

            st.session_state.cat_last_time += (
                ticks * interval
            )

    # 강아지
    if st.session_state.dog_owned:

        interval = st.session_state.dog_interval

        elapsed = max(
            0,
            now - st.session_state.dog_last_time
        )

        ticks = int(elapsed / interval)

        if ticks > 0:

            earnings = sum(
                random.randint(10, 500)
                for _ in range(ticks)
            )

            st.session_state.gold += earnings
            st.session_state.dog_total_earned += earnings

            st.session_state.dog_last_time += (
                ticks * interval
            )

    # 골드 화면
    st.markdown(
        f"""
        <div class="gold-box">
            <div style="color:#ffd43b;font-size:14px;">
                YOUR GOLD
            </div>
            <div style="
                color:#ffd43b;
                font-size:42px;
                font-weight:bold;">
                🪙 {st.session_state.gold:,}
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )

    if st.session_state.auto_owned:

        rate = (
            st.session_state.auto_power
            / st.session_state.auto_interval
        )

        st.caption(
            f"🤖 오토 클릭커: 초당 약 {rate:.2f} GOLD"
        )

    if st.session_state.cat_owned:
        st.caption(
            f"🐱 고양이: {st.session_state.cat_interval}초마다 보상"
        )

    if st.session_state.dog_owned:
        st.caption(
            f"🐶 강아지: {st.session_state.dog_interval}초마다 보상"
        )


passive_income()


# ==============================
# 능력치
# ==============================

st.divider()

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


# ==============================
# 클릭 버튼
# ==============================

st.divider()

st.button(
    "🪙 GOLD 획득!",
    use_container_width=True,
    on_click=click_gold,
    key="main_click_button"
)


# ==============================
# 성장 미션
# ==============================

st.divider()

with st.expander(
    "🏆 성장 미션 및 오토 클릭커 해금",
    expanded=True
):

    clicks = st.session_state.clicks

    st.write(
        f"현재 클릭 횟수: **{clicks:,} / 1,000**"
    )

    st.progress(
        min(clicks / 1000, 1.0)
    )

    for target, name, reward in MILESTONES:

        if target in st.session_state.claimed_milestones:

            st.success(
                f"✅ {name} - 보상 획득 완료"
            )

        else:

            st.write(
                f"🔒 {name} - {target:,} 클릭 "
                f"(보상 +{reward:,} GOLD)"
            )

    if clicks >= 1000:
        st.success("🤖 오토 클릭커 해금 조건 달성!")

    else:
        st.info(
            f"오토 클릭커 해금까지 "
            f"{1000 - clicks:,} 클릭 남았습니다!"
        )


# ==============================
# 상점 탭
# ==============================

shop_tab, pet_tab = st.tabs([
    "🛒 일반 상점",
    "🐾 펫 상점"
])


# ==============================
# 일반 상점
# ==============================

with shop_tab:

    st.header("🛒 업그레이드 상점")

    # 클릭 강화
    st.subheader("⚡ 클릭 강화")

    st.write("클릭당 골드 획득량 +1")

    st.write(
        f"현재 가격: **{st.session_state.price:,} GOLD**"
    )

    st.caption("다음 구매 가격 상승 확률")

    st.write("🟢 50% 확률 → 가격 1.5배")
    st.write("🟡 45% 확률 → 가격 2배")
    st.write("🔵 5% 확률 → 가격 1.1배")

    st.button(
        "⚡ 클릭 강화 구매",
        use_container_width=True,
        on_click=buy_click_upgrade,
        key="shop_click_upgrade"
    )

    # 크리티컬
    st.divider()

    st.subheader("💥 크리티컬 강화")

    st.metric(
        "현재 확률",
        f"{st.session_state.critical_chance}%"
    )

    st.write("성공 시 골드 2배 + 클릭 횟수 2배")
    st.write("최대 확률: 50%")

    if st.session_state.critical_chance < 50:

        st.write(
            f"다음 가격: "
            f"**{st.session_state.critical_price:,} GOLD**"
        )

        st.button(
            "💥 크리티컬 구매",
            use_container_width=True,
            on_click=buy_critical,
            key="shop_critical"
        )

    else:

        st.success("크리티컬 최대 확률 달성!")


    # 오토 클릭커
    st.divider()

    st.subheader("🤖 오토 클릭커")

    if st.session_state.clicks >= 1000:

        if not st.session_state.auto_owned:

            st.write("구매 가격: **10,000 GOLD**")
            st.write("1초마다 자동으로 골드 +1")

            st.button(
                "🤖 오토 클릭커 구매",
                use_container_width=True,
                on_click=buy_auto,
                key="shop_auto"
            )

        else:

            st.success("오토 클릭커 보유 중!")

            st.write(
                f"자동 획득량: "
                f"{st.session_state.auto_power} GOLD"
            )

            st.write(
                f"획득 간격: "
                f"{st.session_state.auto_interval:.2f}초"
            )

            st.write(
                f"강화 가격: "
                f"{st.session_state.auto_upgrade_price:,} GOLD"
            )

            st.button(
                "⚙️ 오토 클릭커 업그레이드",
                use_container_width=True,
                disabled=st.session_state.auto_interval <= 0.10,
                on_click=buy_auto_upgrade,
                key="shop_auto_upgrade"
            )

    else:

        st.info(
            f"오토 클릭커 해금까지 "
            f"{1000 - st.session_state.clicks:,}번 클릭!"
        )


# ==============================
# 펫 상점
# ==============================

with pet_tab:

    st.header("🐾 펫 상점")

    st.write(
        "귀여운 펫들이 주기적으로 골드를 가져옵니다!"
    )

    # 고양이
    st.divider()

    st.subheader("🐱 고양이")

    if st.session_state.cat_owned:

        st.success("고양이를 보유 중입니다!")

        st.write("보상: 100 ~ 200 GOLD")

        st.write(
            f"현재 획득 간격: "
            f"{st.session_state.cat_interval}초"
        )

        st.write(
            f"누적 수익: "
            f"{st.session_state.cat_total_earned:,} GOLD"
        )

        if st.session_state.cat_interval > 1:

            st.write(
                f"업그레이드 가격: "
                f"{st.session_state.cat_upgrade_price:,} GOLD"
            )

            st.caption(
                "업그레이드 시 간격 -1초 / 가격 5배"
            )

            st.button(
                "🐱 고양이 업그레이드",
                use_container_width=True,
                on_click=upgrade_cat,
                key="pet_cat_upgrade"
            )

        else:

            st.success("고양이 최대 속도 달성! (1초)")

    else:

        st.write("10초마다 100 ~ 200 GOLD 획득")
        st.write("구매 가격: **2,500 GOLD**")

        st.button(
            "🐱 고양이 구매",
            use_container_width=True,
            on_click=buy_cat,
            key="pet_cat_buy"
        )


    # 강아지
    st.divider()

    st.subheader("🐶 강아지")

    if st.session_state.dog_owned:

        st.success("강아지를 보유 중입니다!")

        st.write("보상: 10 ~ 500 GOLD")

        st.write(
            f"현재 획득 간격: "
            f"{st.session_state.dog_interval}초"
        )

        st.write(
            f"누적 수익: "
            f"{st.session_state.dog_total_earned:,} GOLD"
        )

        if st.session_state.dog_interval > 1:

            st.write(
                f"업그레이드 가격: "
                f"{st.session_state.dog_upgrade_price:,} GOLD"
            )

            st.caption(
                "업그레이드 시 간격 -1초 / 가격 5배"
            )

            st.button(
                "🐶 강아지 업그레이드",
                use_container_width=True,
                on_click=upgrade_dog,
                key="pet_dog_upgrade"
            )

        else:

            st.success("강아지 최대 속도 달성! (1초)")

    else:

        st.write("15초마다 10 ~ 500 GOLD 획득")
        st.write("구매 가격: **2,500 GOLD**")

        st.button(
            "🐶 강아지 구매",
            use_container_width=True,
            on_click=buy_dog,
            key="pet_dog_buy"
        )


# ==============================
# 통계
# ==============================

st.divider()

with st.expander("📊 전체 게임 통계"):

    st.write(
        f"총 클릭 횟수: {st.session_state.clicks:,}"
    )

    st.write(
        f"클릭당 골드: {st.session_state.power}"
    )

    st.write(
        f"크리티컬 성공 횟수: "
        f"{st.session_state.critical_hits:,}"
    )

    st.write(
        f"크리티컬 확률: "
        f"{st.session_state.critical_chance}%"
    )

    st.write(
        f"고양이 누적 수익: "
        f"{st.session_state.cat_total_earned:,} GOLD"
    )

    st.write(
        f"강아지 누적 수익: "
        f"{st.session_state.dog_total_earned:,} GOLD"
    )

    st.write(
        f"오토 클릭커 보유: "
        f"{'예' if st.session_state.auto_owned else '아니오'}"
    )


# ==============================
# 하단
# ==============================

st.divider()

st.caption("🪙 GOLD CLICKER | Have fun!")
