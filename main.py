
import streamlit as st
import random
import math
import time

# ==========================================
# 1. 기본 설정
# ==========================================

st.set_page_config(
    page_title="GOLD CLICKER",
    page_icon="🪙",
    layout="centered"
)

RARITIES = [
    "나무", "브론즈", "은", "골드",
    "에메랄드", "루비", "사파이어"
]

RARITY_STATS = {
    "나무": 1,
    "브론즈": 5,
    "은": 10,
    "골드": 15,
    "에메랄드": 20,
    "루비": 25,
    "사파이어": 30
}

RARITY_EMOJI = {
    "나무": "🪵",
    "브론즈": "🥉",
    "은": "🥈",
    "골드": "🥇",
    "에메랄드": "💚",
    "루비": "❤️",
    "사파이어": "💎"
}

CHESTS = {
    "wood": {
        "name": "🪵 나무 상자",
        "price": 500,
        "weights": {
            "나무": 50,
            "브론즈": 40,
            "은": 10
        }
    },

    "basic": {
        "name": "📦 기본 상자",
        "price": 2500,
        "weights": {
            "나무": 10,
            "브론즈": 30,
            "은": 40,
            "골드": 20
        }
    },

    "treasure": {
        "name": "💎 보물 상자",
        "price": 5000,
        "weights": {
            "은": 60,
            "골드": 20,
            "에메랄드": 10,
            "루비": 8,
            "사파이어": 2
        }
    }
}


# ==========================================
# 2. 장비 초기화
# ==========================================

def make_equipment():

    return {
        slot: {
            rarity: {
                "owned": False,
                "duplicates": 0,
                "level": 0
            }
            for rarity in RARITIES
        }
        for slot in ["necklace", "ring"]
    }


# ==========================================
# 3. 게임 데이터
# ==========================================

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

    # 장비
    "equipment": make_equipment(),
    "chest_opened": 0,

    # 알림
    "notice": "",
    "notice_type": "info"
}

for key, value in defaults.items():

    if key not in st.session_state:
        st.session_state[key] = value


# ==========================================
# 4. 성장 미션
# ==========================================

MILESTONES = [
    (100, "🥉 첫 번째 도전", 250),
    (250, "🥈 성실한 광부", 500),
    (500, "🥇 금광 탐험가", 1500),
    (750, "💎 황금의 전설", 3000)
]


# ==========================================
# 5. 장비 능력치
# ==========================================

def best_equipment(slot):

    owned_items = []

    for index, rarity in enumerate(RARITIES):

        item = st.session_state.equipment[slot][rarity]

        if item["owned"]:

            bonus = (
                RARITY_STATS[rarity]
                + item["level"] * 0.5
            )

            owned_items.append(
                (bonus, index, rarity, item["level"])
            )

    if not owned_items:
        return None, 0

    best = max(owned_items)

    return best[2], best[3]


def equipment_bonus(slot):

    rarity, level = best_equipment(slot)

    if rarity is None:
        return 0

    return (
        RARITY_STATS[rarity]
        + level * 0.5
    )


def gold_multiplier():

    return 1 + equipment_bonus("necklace") / 100


def effective_critical():

    return min(
        100,
        st.session_state.critical_chance
        + equipment_bonus("ring")
    )


def get_gold(amount):

    return math.floor(
        amount * gold_multiplier() + 0.5
    )


def format_percent(value):

    return f"{value:g}%"


def slot_name(slot):

    return "목걸이" if slot == "necklace" else "반지"


# ==========================================
# 6. 알림
# ==========================================

def notify(message, kind="info"):

    st.session_state.notice = message
    st.session_state.notice_type = kind


# ==========================================
# 7. 성장 미션 확인
# ==========================================

def check_milestones():

    claimed = set(
        st.session_state.claimed_milestones
    )

    completed = []

    for target, name, reward in MILESTONES:

        if target not in claimed and st.session_state.clicks >= target:

            earned = get_gold(reward)

            st.session_state.gold += earned

            claimed.add(target)

            completed.append(
                f"{name} +{earned:,} GOLD"
            )

    st.session_state.claimed_milestones = sorted(claimed)

    return completed


# ==========================================
# 8. 클릭 시스템
# ==========================================

def click_gold():

    chance = effective_critical()

    is_critical = (
        random.random() < chance / 100
    )

    if is_critical:

        earned = get_gold(
            st.session_state.power * 2
        )

        st.session_state.gold += earned
        st.session_state.clicks += 2
        st.session_state.critical_hits += 1

        message = (
            f"⚡ CRITICAL! +{earned} GOLD! 클릭 +2!"
        )

    else:

        earned = get_gold(
            st.session_state.power
        )

        st.session_state.gold += earned
        st.session_state.clicks += 1

        message = f"+{earned} GOLD 획득!"

    rewards = check_milestones()

    if rewards:
        message += " | 🏆 " + " / ".join(rewards)

    notify(
        message,
        "success" if is_critical or rewards else "info"
    )


# ==========================================
# 9. 클릭 강화
# ==========================================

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


# ==========================================
# 10. 크리티컬 강화
# ==========================================

def buy_critical():

    if st.session_state.critical_chance >= 50:
        notify("기본 크리티컬 확률 최대치입니다!", "info")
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

    notify("크리티컬 확률 +1%!", "success")


# ==========================================
# 11. 오토 클릭커
# ==========================================

def buy_auto():

    if st.session_state.gold < 10000:
        notify("골드가 부족합니다!", "error")
        return

    st.session_state.gold -= 10000
    st.session_state.auto_owned = True
    st.session_state.last_auto_time = time.time()

    notify("🤖 오토 클릭커 구매 성공!", "success")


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


# ==========================================
# 12. 펫 시스템
# ==========================================

def buy_cat():

    if st.session_state.cat_owned:
        return

    if st.session_state.gold < 2500:
        notify("골드가 부족합니다!", "error")
        return

    st.session_state.gold -= 2500
    st.session_state.cat_owned = True
    st.session_state.cat_last_time = time.time()

    notify("🐱 고양이 구매 성공!", "success")


def buy_dog():

    if st.session_state.dog_owned:
        return

    if st.session_state.gold < 2500:
        notify("골드가 부족합니다!", "error")
        return

    st.session_state.gold -= 2500
    st.session_state.dog_owned = True
    st.session_state.dog_last_time = time.time()

    notify("🐶 강아지 구매 성공!", "success")


def upgrade_cat():

    if st.session_state.cat_interval <= 1:
        notify("고양이 최대 속도입니다!", "info")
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


def upgrade_dog():

    if st.session_state.dog_interval <= 1:
        notify("강아지 최대 속도입니다!", "info")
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


# ==========================================
# 13. 장비 상자
# ==========================================

def open_chest(chest_type):

    chest = CHESTS[chest_type]

    if st.session_state.gold < chest["price"]:
        notify("골드가 부족합니다!", "error")
        return

    st.session_state.gold -= chest["price"]

    weights = chest["weights"]

    rarity = random.choices(
        list(weights.keys()),
        weights=list(weights.values()),
        k=1
    )[0]

    slot = random.choice([
        "necklace",
        "ring"
    ])

    item = st.session_state.equipment[slot][rarity]

    if not item["owned"]:

        item["owned"] = True
        result = "새로운 장비 획득!"

    else:

        item["duplicates"] += 1

        result = (
            f"중복 장비 획득! "
            f"중복 {item['duplicates']}개"
        )

    st.session_state.chest_opened += 1

    notify(
        f"🎁 {RARITY_EMOJI[rarity]} {rarity} "
        f"{slot_name(slot)}! {result}",
        "success"
    )


# ==========================================
# 14. 장비 강화
# ==========================================

def upgrade_equipment(slot, rarity):

    item = st.session_state.equipment[slot][rarity]

    if not item["owned"]:
        return

    if item["level"] >= 10:
        notify("최대 강화 단계입니다!", "info")
        return

    if item["duplicates"] < 10:
        notify("중복 장비 10개가 필요합니다!", "error")
        return

    item["duplicates"] -= 10
    item["level"] += 1

    notify(
        f"{rarity} {slot_name(slot)} "
        f"+{item['level']}강 성공!",
        "success"
    )


# ==========================================
# 15. 디자인
# ==========================================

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

[data-testid="stSidebar"] {
    background-color: #202433;
}

</style>
""", unsafe_allow_html=True)


# ==========================================
# 16. 왼쪽 메뉴
# ==========================================

st.sidebar.title("🪙 GOLD CLICKER")

page = st.sidebar.radio(
    "메뉴",
    [
        "🎮 게임",
        "👤 플레이어 스탯"
    ],
    label_visibility="collapsed"
)

st.sidebar.divider()

st.sidebar.caption("GOLD CLICKER")
st.sidebar.caption("나만의 골드 제국을 만들어 보세요!")


# ==========================================
# 17. 게임 제목
# ==========================================

st.title("🪙 GOLD CLICKER")


# ==========================================
# 18. 자동 골드 수익 계산
# ==========================================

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

            earned = sum(
                get_gold(st.session_state.auto_power)
                for _ in range(ticks)
            )

            st.session_state.gold += earned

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

            earned = sum(
                get_gold(random.randint(100, 200))
                for _ in range(ticks)
            )

            st.session_state.gold += earned
            st.session_state.cat_total_earned += earned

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

            earned = sum(
                get_gold(random.randint(10, 500))
                for _ in range(ticks)
            )

            st.session_state.gold += earned
            st.session_state.dog_total_earned += earned

            st.session_state.dog_last_time += (
                ticks * interval
            )

    # ==================================
    # 게임 페이지
    # ==================================

    if page == "🎮 게임":

        col1, col2 = st.columns(2)

        with col1:

            st.metric(
                "🪙 보유 골드",
                f"{st.session_state.gold:,}"
            )

        with col2:

            st.metric(
                "🖱️ 총 클릭 수",
                f"{st.session_state.clicks:,}"
            )

    # ==================================
    # 플레이어 스탯 페이지
    # ==================================

    else:

        st.header("👤 PLAYER STATUS")

        # 현재 장착 장비
        necklace_rarity, necklace_level = best_equipment("necklace")
        ring_rarity, ring_level = best_equipment("ring")

        necklace_text = (
            f"{RARITY_EMOJI[necklace_rarity]} "
            f"{necklace_rarity} +{necklace_level}강"
            if necklace_rarity
            else "미착용"
        )

        ring_text = (
            f"{RARITY_EMOJI[ring_rarity]} "
            f"{ring_rarity} +{ring_level}강"
            if ring_rarity
            else "미착용"
        )

        # 기본 능력치
        col1, col2 = st.columns(2)

        with col1:

            st.metric(
                "🪙 보유 골드",
                f"{st.session_state.gold:,}"
            )

        with col2:

            st.metric(
                "🖱️ 총 클릭 수",
                f"{st.session_state.clicks:,}"
            )

        st.divider()

        # 장비
        st.subheader("⚔️ 현재 장착 장비")

        gear1, gear2 = st.columns(2)

        with gear1:

            st.markdown("### 📿 목걸이")

            if necklace_rarity:
                st.success(necklace_text)
            else:
                st.info("목걸이 미착용")

            st.write(
                f"골드 보너스: "
                f"+{format_percent(equipment_bonus('necklace'))}"
            )

        with gear2:

            st.markdown("### 💍 반지")

            if ring_rarity:
                st.success(ring_text)
            else:
                st.info("반지 미착용")

            st.write(
                f"크리티컬 보너스: "
                f"+{format_percent(equipment_bonus('ring'))}"
            )

        st.divider()

        # 플레이어 능력치
        st.subheader("📊 플레이어 능력치")

        col1, col2 = st.columns(2)

        with col1:

            st.metric(
                "클릭당 골드",
                f"+{st.session_state.power}"
            )

        with col2:

            st.metric(
                "기본 크리티컬",
                f"{st.session_state.critical_chance}%"
            )

        st.metric(
            "최종 크리티컬 확률",
            format_percent(effective_critical())
        )

        st.metric(
            "크리티컬 성공 횟수",
            f"{st.session_state.critical_hits:,}"
        )

        st.divider()

        # 펫 현황
        st.subheader("🐾 펫 보유 현황")

        if st.session_state.cat_owned:

            st.success("🐱 고양이 보유 중")

            st.write(
                f"보상 간격: {st.session_state.cat_interval}초"
            )

            st.write(
                f"누적 수익: "
                f"{st.session_state.cat_total_earned:,} GOLD"
            )

        else:

            st.info("🐱 고양이 미보유")

        if st.session_state.dog_owned:

            st.success("🐶 강아지 보유 중")

            st.write(
                f"보상 간격: {st.session_state.dog_interval}초"
            )

            st.write(
                f"누적 수익: "
                f"{st.session_state.dog_total_earned:,} GOLD"
            )

        else:

            st.info("🐶 강아지 미보유")

        st.divider()

        # 자동화
        st.subheader("🤖 자동화 현황")

        if st.session_state.auto_owned:

            st.success("오토 클릭커 보유 중")

            st.write(
                f"획득량: {st.session_state.auto_power} GOLD"
            )

            st.write(
                f"획득 간격: {st.session_state.auto_interval:.2f}초"
            )

        else:

            st.info("오토 클릭커 미보유")

        st.divider()

        # 수집 통계
        st.subheader("🎁 수집 통계")

        st.metric(
            "총 상자 개봉 횟수",
            f"{st.session_state.chest_opened:,}"
        )

        necklace_count = sum(
            1
            for rarity in RARITIES
            if st.session_state.equipment["necklace"][rarity]["owned"]
        )

        ring_count = sum(
            1
            for rarity in RARITIES
            if st.session_state.equipment["ring"][rarity]["owned"]
        )

        st.write(
            f"목걸이 수집: {necklace_count} / 7"
        )

        st.write(
            f"반지 수집: {ring_count} / 7"
        )

        st.divider()

        # 미션
        st.subheader("🏆 성장 미션")

        for target, name, reward in MILESTONES:

            if target in st.session_state.claimed_milestones:

                st.success(f"✅ {name}")

            else:

                st.write(
                    f"🔒 {name}: {target:,} 클릭 필요"
                )


# 자동 수익 및 현재 페이지 표시
passive_income()


# ==========================================
# 19. 알림
# ==========================================

if st.session_state.notice:

    if st.session_state.notice_type == "success":

        st.success(st.session_state.notice)

    elif st.session_state.notice_type == "error":

        st.error(st.session_state.notice)

    else:

        st.info(st.session_state.notice)

    st.session_state.notice = ""


# 플레이어 스탯 페이지에서는 여기서 종료
if page == "👤 플레이어 스탯":
    st.stop()


# ==========================================
# 20. 게임 클릭 버튼
# ==========================================

st.divider()

st.button(
    "🪙 GOLD 획득!",
    use_container_width=True,
    on_click=click_gold,
    key="main_click"
)


# ==========================================
# 21. 성장 미션
# ==========================================

st.divider()

with st.expander(
    "🏆 성장 미션 및 오토 클릭커 해금",
    expanded=True
):

    clicks = st.session_state.clicks

    st.write(
        f"진행도: {clicks:,} / 1,000"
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

        st.success("🤖 오토 클릭커 해금 완료!")

    else:

        st.info(
            f"오토 클릭커까지 {1000 - clicks:,} 클릭 남음!"
        )


# ==========================================
# 22. 상점 탭
# ==========================================

shop_tab, pet_tab, equipment_tab = st.tabs([
    "🛒 일반 상점",
    "🐾 펫 상점",
    "⚔️ 장비 상점"
])


# ==========================================
# 23. 일반 상점
# ==========================================

with shop_tab:

    st.header("🛒 일반 상점")

    # 클릭 강화
    st.subheader("⚡ 클릭 강화")

    st.write("클릭당 골드 획득량 +1")

    st.write(
        f"현재 가격: {st.session_state.price:,} GOLD"
    )

    st.write("🟢 50% 확률 → 1.5배")
    st.write("🟡 45% 확률 → 2배")
    st.write("🔵 5% 확률 → 1.1배")

    st.button(
        "⚡ 클릭 강화 구매",
        use_container_width=True,
        on_click=buy_click_upgrade,
        key="shop_click"
    )

    st.divider()

    # 크리티컬
    st.subheader("💥 크리티컬 강화")

    st.write(
        f"기본 확률: {st.session_state.critical_chance}%"
    )

    st.write(
        f"반지 보너스: "
        f"+{format_percent(equipment_bonus('ring'))}"
    )

    st.write(
        f"최종 크리티컬 확률: "
        f"**{format_percent(effective_critical())}**"
    )

    st.write("기본 강화 최대 확률: 50%")

    if st.session_state.critical_chance < 50:

        st.write(
            f"가격: {st.session_state.critical_price:,} GOLD"
        )

        st.button(
            "💥 크리티컬 업그레이드",
            use_container_width=True,
            on_click=buy_critical,
            key="shop_critical"
        )

    else:

        st.success("크리티컬 기본 확률 최대치!")

    st.divider()

    # 오토 클릭커
    st.subheader("🤖 오토 클릭커")

    if st.session_state.clicks >= 1000:

        if not st.session_state.auto_owned:

            st.write("구매 가격: 10,000 GOLD")
            st.write("1초마다 자동으로 +1 GOLD")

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
                "⚙️ 오토 클릭커 강화",
                use_container_width=True,
                disabled=st.session_state.auto_interval <= 0.10,
                on_click=buy_auto_upgrade,
                key="shop_auto_upgrade"
            )

    else:

        st.info(
            f"해금까지 {1000 - st.session_state.clicks:,} 클릭"
        )


# ==========================================
# 24. 펫 상점
# ==========================================

with pet_tab:

    st.header("🐾 펫 상점")

    st.caption("펫들은 자동으로 골드를 가져옵니다.")

    # 고양이
    st.subheader("🐱 고양이")

    if st.session_state.cat_owned:

        st.success("고양이 보유 중!")

        st.write("100~200 GOLD 획득")

        st.write(
            f"현재 간격: {st.session_state.cat_interval}초"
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

            st.caption("간격 -1초 / 다음 가격 5배")

            st.button(
                "🐱 고양이 강화",
                use_container_width=True,
                on_click=upgrade_cat,
                key="pet_cat_upgrade"
            )

        else:

            st.success("고양이 최대 속도 달성!")

    else:

        st.write("10초마다 100~200 GOLD")
        st.write("가격: 2,500 GOLD")

        st.button(
            "🐱 고양이 구매",
            use_container_width=True,
            on_click=buy_cat,
            key="pet_cat_buy"
        )

    st.divider()

    # 강아지
    st.subheader("🐶 강아지")

    if st.session_state.dog_owned:

        st.success("강아지 보유 중!")

        st.write("10~500 GOLD 획득")

        st.write(
            f"현재 간격: {st.session_state.dog_interval}초"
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

            st.caption("간격 -1초 / 다음 가격 5배")

            st.button(
                "🐶 강아지 강화",
                use_container_width=True,
                on_click=upgrade_dog,
                key="pet_dog_upgrade"
            )

        else:

            st.success("강아지 최대 속도 달성!")

    else:

        st.write("15초마다 10~500 GOLD")
        st.write("가격: 2,500 GOLD")

        st.button(
            "🐶 강아지 구매",
            use_container_width=True,
            on_click=buy_dog,
            key="pet_dog_buy"
        )


# ==========================================
# 25. 장비 상점
# ==========================================

with equipment_tab:

    st.header("⚔️ 장비 상점")

    st.caption(
        "목걸이는 골드 획득량, 반지는 크리티컬 확률을 높입니다."
    )

    # 현재 장비
    st.subheader("현재 장착 장비")

    necklace_rarity, necklace_level = best_equipment("necklace")
    ring_rarity, ring_level = best_equipment("ring")

    col1, col2 = st.columns(2)

    with col1:

        st.metric(
            "📿 목걸이",
            necklace_rarity or "미착용"
        )

        if necklace_rarity:
            st.caption(f"+{necklace_level}강")

    with col2:

        st.metric(
            "💍 반지",
            ring_rarity or "미착용"
        )

        if ring_rarity:
            st.caption(f"+{ring_level}강")

    st.divider()

    # 상자 구매
    st.subheader("🎁 장비 상자")

    chest_cols = st.columns(3)

    chest_ids = [
        "wood",
        "basic",
        "treasure"
    ]

    for col, chest_id in zip(chest_cols, chest_ids):

        chest = CHESTS[chest_id]

        with col:

            st.write(f"**{chest['name']}**")

            st.write(
                f"{chest['price']:,} GOLD"
            )

            st.button(
                "열기",
                use_container_width=True,
                key=f"open_{chest_id}",
                on_click=open_chest,
                args=(chest_id,)
            )

    st.divider()

    # 상자 확률
    with st.expander("📊 상자 확률 확인"):

        for chest_id in chest_ids:

            chest = CHESTS[chest_id]

            st.write(f"**{chest['name']}**")

            for rarity, probability in chest["weights"].items():

                st.write(
                    f"{RARITY_EMOJI[rarity]} "
                    f"{rarity}: {probability}%"
                )

            st.write("목걸이 50% / 반지 50%")

            st.divider()

    # 인벤토리
    st.subheader("🎒 장비 인벤토리")

    st.caption(
        "같은 장비 중복 10개로 +1강 강화 가능"
    )

    st.caption(
        "강화마다 능력치 +0.5%p / 최대 +10강"
    )

    # 목걸이
    st.divider()

    st.subheader("📿 목걸이")

    for rarity in RARITIES:

        item = st.session_state.equipment["necklace"][rarity]

        with st.container(border=True):

            st.write(
                f"**{RARITY_EMOJI[rarity]} {rarity} 목걸이**"
            )

            if item["owned"]:

                bonus = (
                    RARITY_STATS[rarity]
                    + item["level"] * 0.5
                )

                current, _ = best_equipment("necklace")

                if current == rarity:
                    st.success("현재 장착 중")

                st.write(
                    f"골드 보너스: +{format_percent(bonus)}"
                )

                st.write(
                    f"강화: +{item['level']} / 10"
                )

                st.write(
                    f"중복: {item['duplicates']} / 10"
                )

                if item["level"] < 10:

                    st.progress(
                        min(item["duplicates"] / 10, 1.0)
                    )

                    st.button(
                        f"📿 {rarity} 목걸이 강화",
                        use_container_width=True,
                        disabled=item["duplicates"] < 10,
                        on_click=upgrade_equipment,
                        args=("necklace", rarity),
                        key=f"necklace_{rarity}"
                    )

                else:

                    st.success("최대 강화 완료!")

            else:

                st.caption("아직 획득하지 못한 장비입니다.")

    # 반지
    st.divider()

    st.subheader("💍 반지")

    for rarity in RARITIES:

        item = st.session_state.equipment["ring"][rarity]

        with st.container(border=True):

            st.write(
                f"**{RARITY_EMOJI[rarity]} {rarity} 반지**"
            )

            if item["owned"]:

                bonus = (
                    RARITY_STATS[rarity]
                    + item["level"] * 0.5
                )

                current, _ = best_equipment("ring")

                if current == rarity:
                    st.success("현재 장착 중")

                st.write(
                    f"크리티컬 보너스: +{format_percent(bonus)}"
                )

                st.write(
                    f"강화: +{item['level']} / 10"
                )

                st.write(
                    f"중복: {item['duplicates']} / 10"
                )

                if item["level"] < 10:

                    st.progress(
                        min(item["duplicates"] / 10, 1.0)
                    )

                    st.button(
                        f"💍 {rarity} 반지 강화",
                        use_container_width=True,
                        disabled=item["duplicates"] < 10,
                        on_click=upgrade_equipment,
                        args=("ring", rarity),
                        key=f"ring_{rarity}"
                    )

                else:

                    st.success("최대 강화 완료!")

            else:

                st.caption("아직 획득하지 못한 장비입니다.")


# ==========================================
# 26. 하단 통계
# ==========================================

st.divider()

with st.expander("📊 게임 통계"):

    st.write(
        f"보유 골드: {st.session_state.gold:,}"
    )

    st.write(
        f"총 클릭 수: {st.session_state.clicks:,}"
    )

    st.write(
        f"클릭당 골드: {st.session_state.power}"
    )

    st.write(
        f"크리티컬 성공: "
        f"{st.session_state.critical_hits:,}회"
    )

    st.write(
        f"최종 크리티컬: "
        f"{format_percent(effective_critical())}"
    )

    st.write(
        f"상자 개봉: "
        f"{st.session_state.chest_opened:,}회"
    )

    st.write(
        f"고양이 수익: "
        f"{st.session_state.cat_total_earned:,} GOLD"
    )

    st.write(
        f"강아지 수익: "
        f"{st.session_state.dog_total_earned:,} GOLD"
    )

    st.write(
        f"오토 클릭커: "
        f"{'보유' if st.session_state.auto_owned else '미보유'}"
    )

st.divider()

st.caption("🪙 GOLD CLICKER | Have fun!")
