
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

TITLES = [
    (0, "초보 클릭러"),
    (1, "첫 번째 환생자"),
    (3, "반복의 달인"),
    (5, "황금의 지배자"),
    (10, "환생의 전설"),
    (20, "불멸의 클릭러"),
    (50, "초월자"),
    (100, "클릭의 신")
]

MILESTONES = [
    (100, "🥉 첫 번째 도전", 250),
    (250, "🥈 성실한 광부", 500),
    (500, "🥇 금광 탐험가", 1500),
    (750, "💎 황금의 전설", 3000)
]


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

    # 기본 크리티컬
    "critical_chance": 0,
    "critical_price": 500,
    "critical_hits": 0,

    # 환생
    "rebirth_coins": 0,
    "total_rebirths": 0,

    # 미니건
    "minigun_owned": False,
    "minigun_interval": 0.10,
    "minigun_upgrade_price": 10000,
    "minigun_last_time": time.time(),

    # 골드 나무
    "gold_tree_count": 0,
    "gold_tree_last_time": time.time(),

    # 헤드샷
    "headshot_owned": False,
    "headshot_chance": 0,
    "headshot_hits": 0,

    # 칭호
    "title_choice": "초보 클릭러",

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
# 4. 장비 능력치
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

    return RARITY_STATS[rarity] + level * 0.5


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
# 5. 환생 관련 계산
# ==========================================

def rebirth_required_clicks():

    return 10000 * (
        st.session_state.total_rebirths + 1
    )


def unlocked_titles():

    total = st.session_state.total_rebirths

    return [
        name
        for required, name in TITLES
        if total >= required
    ]


# ==========================================
# 6. 알림
# ==========================================

def notify(message, kind="info"):

    st.session_state.notice = message
    st.session_state.notice_type = kind


# ==========================================
# 7. 성장 미션
# ==========================================

def check_milestones():

    claimed = set(
        st.session_state.claimed_milestones
    )

    completed = []

    for target, name, reward in MILESTONES:

        if (
            target not in claimed
            and st.session_state.clicks >= target
        ):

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

    critical = (
        random.random()
        < effective_critical() / 100
    )

    headshot = (
        st.session_state.headshot_owned
        and random.random()
        < st.session_state.headshot_chance / 100
    )

    multiplier = 1

    if critical:
        multiplier *= 2
        st.session_state.critical_hits += 1

    if headshot:
        multiplier *= 10
        st.session_state.headshot_hits += 1

    # 골드 획득
    earned = get_gold(
        st.session_state.power * multiplier
    )

    st.session_state.gold += earned

    # 클릭 수
    st.session_state.clicks += multiplier

    message = f"+{earned:,} GOLD!"

    if critical:
        message += " ⚡ CRITICAL!"

    if headshot:
        message += " 🎯 HEADSHOT!"

    if critical or headshot:
        message += f" 클릭 +{multiplier}!"

    rewards = check_milestones()

    if rewards:
        message += " | 🏆 " + " / ".join(rewards)

    notify(
        message,
        "success" if critical or headshot or rewards else "info"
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
# 11. 기존 오토 클릭커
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
        notify("최대 속도입니다!", "info")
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
# 12. 기존 펫 시스템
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
# 13. 기존 장비 상자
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
# 14. 기존 장비 강화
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
        f"{RARITY_EMOJI[rarity]} {rarity} "
        f"{slot_name(slot)} +{item['level']}강 성공!",
        "success"
    )


# ==========================================
# 15. 환생하기
# ==========================================

def perform_rebirth():

    requirement = rebirth_required_clicks()

    if st.session_state.clicks < requirement:

        notify(
            f"클릭이 부족합니다! {requirement:,}회 필요합니다.",
            "error"
        )

        return

    # 환생 코인 지급
    st.session_state.rebirth_coins += 1
    st.session_state.total_rebirths += 1

    # 골드와 현재 클릭 수 초기화
    st.session_state.gold = 0
    st.session_state.clicks = 0

    next_requirement = rebirth_required_clicks()

    notify(
        f"🔄 환생 성공! 환생 코인 +1! "
        f"보유 코인: {st.session_state.rebirth_coins}개 / "
        f"다음 목표: {next_requirement:,} 클릭",
        "success"
    )


# ==========================================
# 16. 미니건 구매 및 업그레이드
# ==========================================

def buy_minigun():

    if st.session_state.minigun_owned:
        notify("이미 미니건을 보유하고 있습니다!", "info")
        return

    if st.session_state.rebirth_coins < 5:
        notify("환생 코인이 부족합니다!", "error")
        return

    st.session_state.rebirth_coins -= 5
    st.session_state.minigun_owned = True
    st.session_state.minigun_last_time = time.time()

    notify(
        "🔫 미니건 구매 성공! 0.1초마다 골드 +1!",
        "success"
    )


def upgrade_minigun():

    interval = st.session_state.minigun_interval

    if interval <= 0.03:
        notify("미니건 최대 속도입니다!", "info")
        return

    price = st.session_state.minigun_upgrade_price

    if st.session_state.gold < price:
        notify("골드가 부족합니다!", "error")
        return

    st.session_state.gold -= price

    st.session_state.minigun_interval = round(
        max(0.03, interval - 0.01),
        2
    )

    st.session_state.minigun_last_time = time.time()

    notify(
        f"🔫 미니건 강화 성공! 현재 간격 "
        f"{st.session_state.minigun_interval:.2f}초",
        "success"
    )


# ==========================================
# 17. 골드 나무 구매
# ==========================================

def buy_gold_tree():

    if st.session_state.rebirth_coins < 1:
        notify("환생 코인이 부족합니다!", "error")
        return

    st.session_state.rebirth_coins -= 1

    st.session_state.gold_tree_count += 1

    st.session_state.gold_tree_last_time = time.time()

    notify(
        f"🌳 골드 나무 구매 성공! "
        f"현재 {st.session_state.gold_tree_count}그루!",
        "success"
    )


# ==========================================
# 18. 헤드샷 구매 및 강화
# ==========================================

def buy_headshot():

    if st.session_state.headshot_owned:
        return

    if st.session_state.rebirth_coins < 2:
        notify("환생 코인이 부족합니다!", "error")
        return

    st.session_state.rebirth_coins -= 2

    st.session_state.headshot_owned = True
    st.session_state.headshot_chance = 1

    notify(
        "🎯 헤드샷 획득! 발동 확률 1%!",
        "success"
    )


def upgrade_headshot():

    if not st.session_state.headshot_owned:
        return

    if st.session_state.headshot_chance >= 10:
        notify("헤드샷 확률 최대치입니다!", "info")
        return

    if st.session_state.rebirth_coins < 1:
        notify("환생 코인이 부족합니다!", "error")
        return

    st.session_state.rebirth_coins -= 1
    st.session_state.headshot_chance += 1

    notify(
        f"🎯 헤드샷 확률 +1%! "
        f"현재 {st.session_state.headshot_chance}%",
        "success"
    )


# ==========================================
# 19. 칭호 관리
# ==========================================

def show_title():

    titles = unlocked_titles()

    current = st.session_state.title_choice

    if current not in titles:
        current = titles[0]
        st.session_state.title_choice = current

    selected = st.selectbox(
        "칭호 선택",
        options=titles,
        index=titles.index(current),
        key="title_selector"
    )

    st.session_state.title_choice = selected

    st.success(f"🏅 현재 장착 칭호: {selected}")


# ==========================================
# 20. 자동 골드 수익
# ==========================================

def process_passive_income():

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
                ticks * get_gold(st.session_state.auto_power)
            )

            st.session_state.last_auto_time += (
                ticks * interval
            )

    # 미니건
    if st.session_state.minigun_owned:

        interval = st.session_state.minigun_interval

        elapsed = max(
            0,
            now - st.session_state.minigun_last_time
        )

        ticks = int(elapsed / interval)

        if ticks > 0:

            st.session_state.gold += (
                ticks * get_gold(1)
            )

            st.session_state.minigun_last_time += (
                ticks * interval
            )

    # 골드 나무
    if st.session_state.gold_tree_count > 0:

        interval = 60

        elapsed = max(
            0,
            now - st.session_state.gold_tree_last_time
        )

        ticks = int(elapsed / interval)

        if ticks > 0:

            earnings = (
                ticks
                * st.session_state.gold_tree_count
                * get_gold(5000)
            )

            st.session_state.gold += earnings

            st.session_state.gold_tree_last_time += (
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
                get_gold(random.randint(100, 200))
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
                get_gold(random.randint(10, 500))
                for _ in range(ticks)
            )

            st.session_state.gold += earnings
            st.session_state.dog_total_earned += earnings

            st.session_state.dog_last_time += (
                ticks * interval
            )


# ==========================================
# 21. 게임 상태창
# ==========================================

has_producer = (
    st.session_state.auto_owned
    or st.session_state.minigun_owned
    or st.session_state.gold_tree_count > 0
    or st.session_state.cat_owned
    or st.session_state.dog_owned
)


@st.fragment(
    run_every=1.0 if has_producer else None
)
def show_game_status():

    process_passive_income()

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

    if st.session_state.auto_owned:
        st.caption("🤖 오토 클릭커 작동 중")

    if st.session_state.minigun_owned:
        st.caption(
            f"🔫 미니건: {st.session_state.minigun_interval:.2f}초마다 +1 GOLD"
        )

    if st.session_state.gold_tree_count > 0:
        st.caption(
            f"🌳 골드 나무 {st.session_state.gold_tree_count}그루 작동 중"
        )


# ==========================================
# 22. 플레이어 스탯
# ==========================================

@st.fragment(
    run_every=1.0 if has_producer else None
)
def show_player_stats():

    process_passive_income()

    st.header("👤 PLAYER STATUS")

    st.metric(
        "🪙 보유 골드",
        f"{st.session_state.gold:,}"
    )

    st.metric(
        "🖱️ 현재 클릭 수",
        f"{st.session_state.clicks:,}"
    )

    st.metric(
        "🔄 환생 코인",
        f"{st.session_state.rebirth_coins:,}"
    )

    st.metric(
        "총 환생 횟수",
        f"{st.session_state.total_rebirths:,}회"
    )

    st.divider()

    st.subheader("🏅 현재 칭호")

    show_title()

    st.divider()

    st.subheader("⚔️ 장착 장비")

    necklace, necklace_level = best_equipment("necklace")
    ring, ring_level = best_equipment("ring")

    col1, col2 = st.columns(2)

    with col1:

        st.write("📿 목걸이")

        if necklace:
            st.success(
                f"{RARITY_EMOJI[necklace]} {necklace} +{necklace_level}강"
            )
        else:
            st.info("미착용")

        st.write(
            f"골드 보너스: +{format_percent(equipment_bonus('necklace'))}"
        )

    with col2:

        st.write("💍 반지")

        if ring:
            st.success(
                f"{RARITY_EMOJI[ring]} {ring} +{ring_level}강"
            )
        else:
            st.info("미착용")

        st.write(
            f"크리티컬 보너스: +{format_percent(equipment_bonus('ring'))}"
        )

    st.divider()

    st.subheader("📊 전투 능력치")

    st.metric(
        "클릭당 골드",
        f"+{st.session_state.power}"
    )

    st.metric(
        "최종 크리티컬 확률",
        format_percent(effective_critical())
    )

    st.metric(
        "헤드샷 확률",
        f"{st.session_state.headshot_chance}%"
    )

    st.metric(
        "크리티컬 성공",
        f"{st.session_state.critical_hits:,}회"
    )

    st.metric(
        "헤드샷 성공",
        f"{st.session_state.headshot_hits:,}회"
    )

    st.divider()

    st.subheader("🐾 펫 현황")

    st.write(
        f"고양이: {'보유' if st.session_state.cat_owned else '미보유'}"
    )

    if st.session_state.cat_owned:
        st.write(
            f"간격: {st.session_state.cat_interval}초"
        )

    st.write(
        f"강아지: {'보유' if st.session_state.dog_owned else '미보유'}"
    )

    if st.session_state.dog_owned:
        st.write(
            f"간격: {st.session_state.dog_interval}초"
        )

    st.divider()

    st.subheader("🔄 환생 장비 현황")

    st.write(
        f"미니건: {'보유' if st.session_state.minigun_owned else '미보유'}"
    )

    if st.session_state.minigun_owned:
        st.write(
            f"미니건 간격: {st.session_state.minigun_interval:.2f}초"
        )

    st.write(
        f"골드 나무: {st.session_state.gold_tree_count}그루"
    )

    st.write(
        f"헤드샷: {'보유' if st.session_state.headshot_owned else '미보유'}"
    )

    st.divider()

    st.subheader("🎁 수집 통계")

    st.write(
        f"상자 개봉 횟수: {st.session_state.chest_opened:,}"
    )

    necklace_count = sum(
        1 for rarity in RARITIES
        if st.session_state.equipment["necklace"][rarity]["owned"]
    )

    ring_count = sum(
        1 for rarity in RARITIES
        if st.session_state.equipment["ring"][rarity]["owned"]
    )

    st.write(f"목걸이 수집: {necklace_count}/7")
    st.write(f"반지 수집: {ring_count}/7")


# ==========================================
# 23. 디자인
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

</style>
""", unsafe_allow_html=True)


# ==========================================
# 24. 제목과 알림
# ==========================================

st.title("🪙 GOLD CLICKER")

if st.session_state.notice:

    if st.session_state.notice_type == "success":
        st.success(st.session_state.notice)

    elif st.session_state.notice_type == "error":
        st.error(st.session_state.notice)

    else:
        st.info(st.session_state.notice)

    st.session_state.notice = ""


# ==========================================
# 25. 메인 탭
# ==========================================

game_tab, stats_tab = st.tabs([
    "🎮 게임",
    "👤 플레이어 스탯"
])


# ==========================================
# 26. 게임 화면
# ==========================================

with game_tab:

    show_game_status()

    st.divider()

    st.button(
        "🪙 GOLD 획득!",
        use_container_width=True,
        on_click=click_gold,
        key="main_click"
    )

    # 성장 미션
    st.divider()

    with st.expander(
        "🏆 성장 미션",
        expanded=True
    ):

        requirement = rebirth_required_clicks()

        st.write(
            f"현재 환생 진행도: "
            f"{st.session_state.clicks:,} / {requirement:,}"
        )

        st.progress(
            min(
                st.session_state.clicks / requirement,
                1.0
            )
        )

        for target, name, reward in MILESTONES:

            if target in st.session_state.claimed_milestones:

                st.success(f"✅ {name}")

            else:

                st.write(
                    f"🔒 {name}: {target:,} 클릭 "
                    f"(보상 +{reward:,} GOLD)"
                )

        if st.session_state.clicks >= requirement:
            st.success("🔄 환생 조건 달성!")

        else:
            st.info(
                f"환생까지 "
                f"{requirement - st.session_state.clicks:,} 클릭 남음!"
            )

    # 내부 상점
    shop_tab, pet_tab, equipment_tab, rebirth_tab = st.tabs([
        "🛒 일반 상점",
        "🐾 펫 상점",
        "⚔️ 장비 상점",
        "🔄 환생 상점"
    ])

    # ======================================
    # 일반 상점
    # ======================================

    with shop_tab:

        st.header("🛒 일반 상점")

        st.subheader("⚡ 클릭 강화")

        st.write("클릭당 골드 +1")
        st.write(f"가격: {st.session_state.price:,} GOLD")

        st.write("50% 확률 → 1.5배")
        st.write("45% 확률 → 2배")
        st.write("5% 확률 → 1.1배")

        st.button(
            "클릭 강화 구매",
            use_container_width=True,
            on_click=buy_click_upgrade,
            key="shop_click"
        )

        st.divider()

        st.subheader("💥 크리티컬 강화")

        st.write(
            f"기본 확률: {st.session_state.critical_chance}%"
        )

        st.write(
            f"반지 보너스: +{format_percent(equipment_bonus('ring'))}"
        )

        st.write(
            f"최종 확률: {format_percent(effective_critical())}"
        )

        if st.session_state.critical_chance < 50:

            st.write(
                f"가격: {st.session_state.critical_price:,} GOLD"
            )

            st.button(
                "크리티컬 업그레이드",
                use_container_width=True,
                on_click=buy_critical,
                key="shop_critical"
            )

        else:
            st.success("기본 크리티컬 최대치!")

        st.divider()

        st.subheader("🤖 오토 클릭커")

        if st.session_state.clicks >= 1000:

            if not st.session_state.auto_owned:

                st.write("가격: 10,000 GOLD")
                st.write("1초마다 +1 GOLD")

                st.button(
                    "오토 클릭커 구매",
                    use_container_width=True,
                    on_click=buy_auto,
                    key="shop_auto"
                )

            else:

                st.success("오토 클릭커 보유 중")

                st.write(
                    f"자동 획득량: {st.session_state.auto_power}"
                )

                st.write(
                    f"간격: {st.session_state.auto_interval:.2f}초"
                )

                st.write(
                    f"강화 가격: {st.session_state.auto_upgrade_price:,} GOLD"
                )

                st.button(
                    "오토 클릭커 업그레이드",
                    use_container_width=True,
                    disabled=st.session_state.auto_interval <= 0.10,
                    on_click=buy_auto_upgrade,
                    key="shop_auto_upgrade"
                )

        else:

            st.info(
                f"오토 클릭커 해금까지 "
                f"{1000 - st.session_state.clicks:,} 클릭"
            )

    # ======================================
    # 펫 상점
    # ======================================

    with pet_tab:

        st.header("🐾 펫 상점")

        st.subheader("🐱 고양이")

        if st.session_state.cat_owned:

            st.success("고양이 보유 중!")

            st.write("100~200 GOLD")
            st.write(f"수익 간격: {st.session_state.cat_interval}초")

            st.write(
                f"누적 수익: {st.session_state.cat_total_earned:,} GOLD"
            )

            if st.session_state.cat_interval > 1:

                st.write(
                    f"업그레이드 가격: "
                    f"{st.session_state.cat_upgrade_price:,} GOLD"
                )

                st.button(
                    "고양이 업그레이드",
                    use_container_width=True,
                    on_click=upgrade_cat,
                    key="pet_cat_upgrade"
                )

            else:
                st.success("최대 속도!")

        else:

            st.write("10초마다 100~200 GOLD")
            st.write("가격: 2,500 GOLD")

            st.button(
                "고양이 구매",
                use_container_width=True,
                on_click=buy_cat,
                key="pet_cat_buy"
            )

        st.divider()

        st.subheader("🐶 강아지")

        if st.session_state.dog_owned:

            st.success("강아지 보유 중!")

            st.write("10~500 GOLD")
            st.write(f"수익 간격: {st.session_state.dog_interval}초")

            st.write(
                f"누적 수익: {st.session_state.dog_total_earned:,} GOLD"
            )

            if st.session_state.dog_interval > 1:

                st.write(
                    f"업그레이드 가격: "
                    f"{st.session_state.dog_upgrade_price:,} GOLD"
                )

                st.button(
                    "강아지 업그레이드",
                    use_container_width=True,
                    on_click=upgrade_dog,
                    key="pet_dog_upgrade"
                )

            else:
                st.success("최대 속도!")

        else:

            st.write("15초마다 10~500 GOLD")
            st.write("가격: 2,500 GOLD")

            st.button(
                "강아지 구매",
                use_container_width=True,
                on_click=buy_dog,
                key="pet_dog_buy"
            )

    # ======================================
    # 장비 상점
    # ======================================

    with equipment_tab:

        st.header("⚔️ 장비 상점")

        st.caption(
            "목걸이: 골드 획득량 증가 / 반지: 크리티컬 확률 증가"
        )

        necklace, necklace_level = best_equipment("necklace")
        ring, ring_level = best_equipment("ring")

        col1, col2 = st.columns(2)

        with col1:

            st.metric(
                "목걸이",
                necklace or "미착용"
            )

        with col2:

            st.metric(
                "반지",
                ring or "미착용"
            )

        st.divider()

        st.subheader("🎁 장비 상자")

        cols = st.columns(3)

        for col, chest_id in zip(
            cols,
            ["wood", "basic", "treasure"]
        ):

            chest = CHESTS[chest_id]

            with col:

                st.write(chest["name"])
                st.write(f"{chest['price']:,} GOLD")

                st.button(
                    "열기",
                    use_container_width=True,
                    on_click=open_chest,
                    args=(chest_id,),
                    key=f"open_{chest_id}"
                )

        with st.expander("📊 상자 확률"):

            for chest_id, chest in CHESTS.items():

                st.write(f"**{chest['name']}**")

                for rarity, probability in chest["weights"].items():

                    st.write(
                        f"{RARITY_EMOJI[rarity]} {rarity}: {probability}%"
                    )

                st.write("목걸이 50% / 반지 50%")

                st.divider()

        st.divider()

        st.subheader("🎒 장비 인벤토리")

        st.caption(
            "중복 10개를 소비하면 +1강 / 최대 +10강"
        )

        st.caption("강화마다 능력치 +0.5%p")

        for slot in ["necklace", "ring"]:

            st.subheader(
                "📿 목걸이" if slot == "necklace" else "💍 반지"
            )

            for rarity in RARITIES:

                item = st.session_state.equipment[slot][rarity]

                with st.container(border=True):

                    st.write(
                        f"{RARITY_EMOJI[rarity]} {rarity}"
                    )

                    if item["owned"]:

                        bonus = (
                            RARITY_STATS[rarity]
                            + item["level"] * 0.5
                        )

                        current, _ = best_equipment(slot)

                        if current == rarity:
                            st.success("현재 장착 중")

                        st.write(
                            f"능력치: +{format_percent(bonus)}"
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
                                f"{rarity} {slot_name(slot)} 강화",
                                use_container_width=True,
                                disabled=item["duplicates"] < 10,
                                on_click=upgrade_equipment,
                                args=(slot, rarity),
                                key=f"{slot}_{rarity}"
                            )

                        else:

                            st.success("최대 강화!")

                    else:

                        st.caption("미획득 장비")

    # ======================================
    # 환생 상점
    # ======================================

    with rebirth_tab:

        st.header("🔄 환생 시스템")

        st.metric(
            "보유 환생 코인",
            f"{st.session_state.rebirth_coins:,}"
        )

        st.metric(
            "누적 환생 횟수",
            f"{st.session_state.total_rebirths:,}"
        )

        requirement = rebirth_required_clicks()

        st.divider()

        st.subheader("🔄 환생")

        st.write(
            f"필요 클릭 수: **{requirement:,}**"
        )

        progress = min(
            st.session_state.clicks / requirement,
            1.0
        )

        st.progress(progress)

        st.write(
            f"현재 클릭: {st.session_state.clicks:,} / {requirement:,}"
        )

        st.caption(
            "환생하면 골드와 현재 클릭 수가 초기화됩니다."
        )

        st.caption(
            "환생 코인, 장비, 펫, 기존 업그레이드는 유지됩니다."
        )

        st.button(
            "🔄 환생하기 (+1 환생 코인)",
            use_container_width=True,
            disabled=st.session_state.clicks < requirement,
            on_click=perform_rebirth,
            key="rebirth_button"
        )

        st.divider()

        st.header("🏪 환생 전용 상점")

        # 미니건
        st.subheader("🔫 미니건")

        if not st.session_state.minigun_owned:

            st.write("0.1초마다 골드 +1")
            st.write("자동 수익은 클릭 수에 포함되지 않습니다.")
            st.write("가격: **5 환생 코인**")

            st.button(
                "🔫 미니건 구매",
                use_container_width=True,
                disabled=st.session_state.rebirth_coins < 5,
                on_click=buy_minigun,
                key="buy_minigun"
            )

        else:

            st.success("미니건 보유 중!")

            st.write(
                f"현재 간격: "
                f"{st.session_state.minigun_interval:.2f}초"
            )

            st.write(
                f"다음 업그레이드 비용: "
                f"{st.session_state.minigun_upgrade_price:,} GOLD"
            )

            st.write("업그레이드: 10,000 GOLD를 사용해 간격 -0.01초")

            st.button(
                "🔫 미니건 속도 업그레이드",
                use_container_width=True,
                disabled=st.session_state.minigun_interval <= 0.03,
                on_click=upgrade_minigun,
                key="upgrade_minigun"
            )

        st.divider()

        # 골드 나무
        st.subheader("🌳 골드 나무")

        st.write("나무 1그루당 1분마다 5,000 GOLD")
        st.write("클릭 수에는 포함되지 않습니다.")

        st.write(
            f"보유 나무: **{st.session_state.gold_tree_count}그루**"
        )

        st.write("가격: **1 환생 코인 / 그루**")

        st.button(
            "🌳 골드 나무 구매",
            use_container_width=True,
            disabled=st.session_state.rebirth_coins < 1,
            on_click=buy_gold_tree,
            key="buy_gold_tree"
        )

        st.divider()

        # 헤드샷
        st.subheader("🎯 헤드샷")

        if not st.session_state.headshot_owned:

            st.write("1% 확률로 골드와 클릭 수 10배")
            st.write("가격: **2 환생 코인**")

            st.button(
                "🎯 헤드샷 구매",
                use_container_width=True,
                disabled=st.session_state.rebirth_coins < 2,
                on_click=buy_headshot,
                key="buy_headshot"
            )

        else:

            st.success("헤드샷 보유 중!")

            st.metric(
                "현재 발동 확률",
                f"{st.session_state.headshot_chance}%"
            )

            st.write("발동 시 골드와 클릭 수 10배")

            if st.session_state.headshot_chance < 10:

                st.write("강화 가격: 1 환생 코인")

                st.button(
                    "🎯 헤드샷 확률 +1%",
                    use_container_width=True,
                    disabled=st.session_state.rebirth_coins < 1,
                    on_click=upgrade_headshot,
                    key="upgrade_headshot"
                )

            else:

                st.success("헤드샷 최대 확률 10% 달성!")

        st.divider()

        st.subheader("📌 환생 상점 효과")

        st.write(
            f"미니건: {'구매 완료' if st.session_state.minigun_owned else '미구매'}"
        )

        st.write(
            f"골드 나무: {st.session_state.gold_tree_count}그루"
        )

        st.write(
            f"헤드샷: "
            f"{st.session_state.headshot_chance}%"
        )


# ==========================================
# 27. 플레이어 스탯 탭
# ==========================================

with stats_tab:

    show_player_stats()


# ==========================================
# 28. 하단
# ==========================================

st.divider()

st.caption("🪙 GOLD CLICKER | REBIRTH UPDATE")
