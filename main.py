import math
import random
import time

import streamlit as st

# ============================================================
# 1. 페이지 설정 및 게임 상수
# ============================================================
st.set_page_config(
    page_title="GOLD CLICKER",
    page_icon="🪙",
    layout="centered",
)

RARITIES = ["나무", "브론즈", "은", "골드", "에메랄드", "루비", "사파이어"]
RARITY_STATS = {
    "나무": 1,
    "브론즈": 5,
    "은": 10,
    "골드": 15,
    "에메랄드": 20,
    "루비": 25,
    "사파이어": 30,
}
RARITY_EMOJI = {
    "나무": "🪵",
    "브론즈": "🥉",
    "은": "🥈",
    "골드": "🥇",
    "에메랄드": "💚",
    "루비": "❤️",
    "사파이어": "💎",
}

CHESTS = {
    "wood": {
        "name": "🪵 나무 상자",
        "price": 500,
        "weights": {"나무": 50, "브론즈": 40, "은": 10},
    },
    "basic": {
        "name": "📦 기본 상자",
        "price": 2500,
        "weights": {"나무": 10, "브론즈": 30, "은": 40, "골드": 20},
    },
    "treasure": {
        "name": "💎 보물 상자",
        "price": 5000,
        "weights": {
            "은": 60,
            "골드": 20,
            "에메랄드": 10,
            "루비": 8,
            "사파이어": 2,
        },
    },
}

MILESTONES = [
    (100, "🥉 첫 번째 도전", 250),
    (250, "🥈 성실한 광부", 500),
    (500, "🥇 금광 탐험가", 1500),
    (750, "💎 황금의 전설", 3000),
]

TITLES = [
    (0, "초보 클릭러"),
    (1, "첫 번째 환생자"),
    (3, "반복의 달인"),
    (5, "황금의 지배자"),
    (10, "환생의 전설"),
    (20, "불멸의 클릭러"),
    (50, "초월자"),
    (100, "클릭의 신"),
]

PLAY_REWARD_INTERVAL = 5 * 60


# ============================================================
# 2. 초기 데이터
# ============================================================
def make_equipment():
    return {
        slot: {
            rarity: {"owned": False, "duplicates": 0, "level": 0}
            for rarity in RARITIES
        }
        for slot in ("necklace", "ring")
    }


def initialize_state():
    defaults = {
        "gold": 0,
        "power": 1,
        "price": 50,
        "clicks": 0,
        # 일반 크리티컬
        "critical_chance": 0,
        "critical_price": 500,
        "critical_hits": 0,
        # 환생
        "rebirth_coins": 0,
        "total_rebirths": 0,
        # 미니건
        "minigun_owned": False,
        "minigun_interval": 0.10,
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
        # 기존 오토 클릭커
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
        # 5분 플레이 보상
        "play_time_seconds": 0.0,
        "last_play_tick": time.time(),
        "next_play_reward": PLAY_REWARD_INTERVAL,
        "play_reward_count": 0,
        "last_time_reward_message": "",
        "last_time_reward_at": 0.0,
        # 30초 클릭 수 두 배 효과
        "click_double_until": 0.0,
        # 알림
        "notice": "",
        "notice_type": "info",
    }

    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value

    # 이전 버전 세션에 새로 추가된 설정값이 없을 경우 보정
    if not isinstance(st.session_state.equipment, dict):
        st.session_state.equipment = make_equipment()

    for slot in ("necklace", "ring"):
        st.session_state.equipment.setdefault(slot, {})
        for rarity in RARITIES:
            st.session_state.equipment[slot].setdefault(
                rarity,
                {"owned": False, "duplicates": 0, "level": 0},
            )

    if st.session_state.title_choice not in [name for _, name in TITLES]:
        st.session_state.title_choice = "초보 클릭러"


initialize_state()


# ============================================================
# 3. 장비 효과 및 공통 계산
# ============================================================
def best_equipment(slot):
    owned_items = []
    for index, rarity in enumerate(RARITIES):
        item = st.session_state.equipment[slot][rarity]
        if item["owned"]:
            bonus = RARITY_STATS[rarity] + item["level"] * 0.5
            owned_items.append((bonus, index, rarity, item["level"]))

    if not owned_items:
        return None, 0

    best = max(owned_items)
    return best[2], best[3]


def equipment_bonus(slot):
    rarity, level = best_equipment(slot)
    if rarity is None:
        return 0.0
    return RARITY_STATS[rarity] + level * 0.5


def gold_multiplier():
    return 1 + equipment_bonus("necklace") / 100


def effective_critical():
    return min(
        100,
        st.session_state.critical_chance + equipment_bonus("ring"),
    )


def get_gold(amount):
    return math.floor(amount * gold_multiplier() + 0.5)


def format_percent(value):
    return f"{value:g}%"


def slot_name(slot):
    return "목걸이" if slot == "necklace" else "반지"


def rebirth_required_clicks():
    return 10000 * (st.session_state.total_rebirths + 1)


def unlocked_titles():
    total = st.session_state.total_rebirths
    return [name for required, name in TITLES if total >= required]


def notify(message, kind="info"):
    st.session_state.notice = message
    st.session_state.notice_type = kind


# ============================================================
# 4. 성장 미션
# ============================================================
def check_milestones():
    claimed = set(st.session_state.claimed_milestones)
    completed = []

    for target, name, reward in MILESTONES:
        if target not in claimed and st.session_state.clicks >= target:
            earned = get_gold(reward)
            st.session_state.gold += earned
            claimed.add(target)
            completed.append(f"{name} +{earned:,} GOLD")

    st.session_state.claimed_milestones = sorted(claimed)
    return completed


# ============================================================
# 5. 클릭 및 강화
# ============================================================
def click_gold():
    now = time.time()
    critical = random.random() < effective_critical() / 100
    headshot = (
        st.session_state.headshot_owned
        and random.random() < st.session_state.headshot_chance / 100
    )
    temporary_double = now < st.session_state.click_double_until

    # 크리티컬은 골드와 클릭 수 2배, 헤드샷은 둘 다 10배
    gold_multiplier_from_hit = (2 if critical else 1) * (10 if headshot else 1)
    click_multiplier_from_hit = gold_multiplier_from_hit * (2 if temporary_double else 1)

    earned = get_gold(st.session_state.power * gold_multiplier_from_hit)
    st.session_state.gold += earned
    st.session_state.clicks += click_multiplier_from_hit

    if critical:
        st.session_state.critical_hits += 1
    if headshot:
        st.session_state.headshot_hits += 1

    messages = [f"+{earned:,} GOLD"]
    if critical:
        messages.append("⚡ CRITICAL!")
    if headshot:
        messages.append("🎯 HEADSHOT!")
    if temporary_double:
        messages.append("🖱️ 클릭 수 2배 효과!")
    messages.append(f"클릭 +{click_multiplier_from_hit}")

    rewards = check_milestones()
    if rewards:
        messages.extend(rewards)

    notify(" | ".join(messages), "success" if critical or headshot or rewards else "info")


def buy_click_upgrade():
    price = st.session_state.price
    if st.session_state.gold < price:
        notify("골드가 부족합니다!", "error")
        return

    st.session_state.gold -= price
    st.session_state.power += 1

    roll = random.random()
    if roll < 0.50:
        multiplier, result = 1.5, "1.5배 상승!"
    elif roll < 0.95:
        multiplier, result = 2.0, "2배 상승!"
    else:
        multiplier, result = 1.1, "1.1배 상승!"

    st.session_state.price = math.floor(price * multiplier + 0.5)
    notify(f"클릭 강화 성공! 다음 가격 {result}", "success")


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
    st.session_state.critical_price = math.floor(price * 1.5 + 0.5)
    notify("크리티컬 확률 +1%!", "success")


# ============================================================
# 6. 오토 클릭커 및 펫
# ============================================================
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
        notify("오토 클릭커 최대 속도입니다!", "info")
        return

    price = st.session_state.auto_upgrade_price
    if st.session_state.gold < price:
        notify("골드가 부족합니다!", "error")
        return

    st.session_state.gold -= price
    st.session_state.auto_power += 1
    st.session_state.auto_interval = round(
        max(0.10, st.session_state.auto_interval - 0.05), 2
    )
    st.session_state.auto_upgrade_price *= 2
    st.session_state.last_auto_time = time.time()
    notify("오토 클릭커 강화 성공!", "success")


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
    st.session_state.cat_interval = max(1, st.session_state.cat_interval - 1)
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
    st.session_state.dog_interval = max(1, st.session_state.dog_interval - 1)
    st.session_state.dog_upgrade_price *= 5
    st.session_state.dog_last_time = time.time()
    notify("🐶 강아지 업그레이드 성공!", "success")


# ============================================================
# 7. 장비 상자 및 강화
# ============================================================
def open_chest(chest_type):
    chest = CHESTS[chest_type]
    if st.session_state.gold < chest["price"]:
        notify("골드가 부족합니다!", "error")
        return

    st.session_state.gold -= chest["price"]
    weights = chest["weights"]
    rarity = random.choices(
        list(weights.keys()), weights=list(weights.values()), k=1
    )[0]
    slot = random.choice(["necklace", "ring"])
    item = st.session_state.equipment[slot][rarity]

    if not item["owned"]:
        item["owned"] = True
        result = "새로운 장비 획득!"
    else:
        item["duplicates"] += 1
        result = f"중복 장비 획득! 중복 {item['duplicates']}개"

    st.session_state.chest_opened += 1
    notify(
        f"🎁 {RARITY_EMOJI[rarity]} {rarity} {slot_name(slot)}! {result}",
        "success",
    )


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
        f"{RARITY_EMOJI[rarity]} {rarity} {slot_name(slot)} "
        f"+{item['level']}강 성공!",
        "success",
    )


# ============================================================
# 8. 환생 및 환생 상점
# ============================================================
def perform_rebirth():
    requirement = rebirth_required_clicks()
    if st.session_state.clicks < requirement:
        notify(f"클릭이 부족합니다! {requirement:,}회 필요합니다.", "error")
        return

    st.session_state.rebirth_coins += 1
    st.session_state.total_rebirths += 1
    st.session_state.gold = 0
    st.session_state.clicks = 0

    # 다음 생의 미션은 다시 진행할 수 있도록 초기화
    st.session_state.claimed_milestones = []

    notify(
        f"🔄 환생 성공! 환생 코인 +1! "
        f"보유 코인 {st.session_state.rebirth_coins}개 / "
        f"다음 목표 {rebirth_required_clicks():,} 클릭",
        "success",
    )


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
    notify("🔫 미니건 구매 성공! 0.1초마다 골드 +1!", "success")


def upgrade_minigun():
    if st.session_state.minigun_interval <= 0.03:
        notify("미니건 최대 속도입니다!", "info")
        return
    if st.session_state.gold < 10000:
        notify("골드가 부족합니다!", "error")
        return

    st.session_state.gold -= 10000
    st.session_state.minigun_interval = round(
        max(0.03, st.session_state.minigun_interval - 0.01), 2
    )
    st.session_state.minigun_last_time = time.time()
    notify(
        f"🔫 미니건 강화 성공! 현재 간격 "
        f"{st.session_state.minigun_interval:.2f}초",
        "success",
    )


def buy_gold_tree():
    if st.session_state.gold_tree_count >= 5:
        notify("골드 나무는 최대 5개까지 구매할 수 있습니다!", "info")
        return
    if st.session_state.rebirth_coins < 1:
        notify("환생 코인이 부족합니다!", "error")
        return

    st.session_state.rebirth_coins -= 1
    if st.session_state.gold_tree_count == 0:
        st.session_state.gold_tree_last_time = time.time()
    st.session_state.gold_tree_count += 1
    notify(
        f"🌳 골드 나무 구매 성공! 현재 {st.session_state.gold_tree_count}/5그루",
        "success",
    )


def buy_headshot():
    if st.session_state.headshot_owned:
        return
    if st.session_state.rebirth_coins < 2:
        notify("환생 코인이 부족합니다!", "error")
        return

    st.session_state.rebirth_coins -= 2
    st.session_state.headshot_owned = True
    st.session_state.headshot_chance = 1
    notify("🎯 헤드샷 획득! 발동 확률 1%", "success")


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
        f"🎯 헤드샷 확률 +1%! 현재 {st.session_state.headshot_chance}%",
        "success",
    )


# ============================================================
# 9. 칭호
# ============================================================
def show_title_selector():
    titles = unlocked_titles()
    if st.session_state.title_choice not in titles:
        st.session_state.title_choice = titles[0]

    st.selectbox(
        "장착할 칭호",
        options=titles,
        key="title_choice",
    )
    st.success(f"🏅 현재 칭호: {st.session_state.title_choice}")


# ============================================================
# 10. 자동 수익 및 5분 플레이 보상
# ============================================================
def process_background():
    now = time.time()

    # 실제 앱이 활성 상태로 주기적으로 갱신된 시간만 플레이 시간에 포함
    last_tick = st.session_state.last_play_tick
    delta = now - last_tick
    if 0 <= delta <= 3:
        st.session_state.play_time_seconds += delta
    st.session_state.last_play_tick = now

    # 기존 오토 클릭커
    if st.session_state.auto_owned:
        interval = st.session_state.auto_interval
        elapsed = max(0, now - st.session_state.last_auto_time)
        ticks = int(elapsed / interval)
        if ticks > 0:
            st.session_state.gold += get_gold(ticks * st.session_state.auto_power)
            st.session_state.last_auto_time += ticks * interval

    # 미니건: 골드만 생산, 클릭 수는 증가하지 않음
    if st.session_state.minigun_owned:
        interval = st.session_state.minigun_interval
        elapsed = max(0, now - st.session_state.minigun_last_time)
        ticks = int(elapsed / interval)
        if ticks > 0:
            st.session_state.gold += get_gold(ticks)
            st.session_state.minigun_last_time += ticks * interval

    # 골드 나무: 나무 1개당 1분마다 5,000 골드
    if st.session_state.gold_tree_count > 0:
        interval = 60
        elapsed = max(0, now - st.session_state.gold_tree_last_time)
        ticks = int(elapsed / interval)
        if ticks > 0:
            raw_income = ticks * st.session_state.gold_tree_count * 5000
            st.session_state.gold += get_gold(raw_income)
            st.session_state.gold_tree_last_time += ticks * interval

    # 고양이
    if st.session_state.cat_owned:
        interval = st.session_state.cat_interval
        elapsed = max(0, now - st.session_state.cat_last_time)
        ticks = int(elapsed / interval)
        if ticks > 0:
            earnings = sum(get_gold(random.randint(100, 200)) for _ in range(ticks))
            st.session_state.gold += earnings
            st.session_state.cat_total_earned += earnings
            st.session_state.cat_last_time += ticks * interval

    # 강아지
    if st.session_state.dog_owned:
        interval = st.session_state.dog_interval
        elapsed = max(0, now - st.session_state.dog_last_time)
        ticks = int(elapsed / interval)
        if ticks > 0:
            earnings = sum(get_gold(random.randint(10, 500)) for _ in range(ticks))
            st.session_state.gold += earnings
            st.session_state.dog_total_earned += earnings
            st.session_state.dog_last_time += ticks * interval

    # 5분마다 플레이 시간 보상 지급
    while st.session_state.play_time_seconds >= st.session_state.next_play_reward:
        st.session_state.next_play_reward += PLAY_REWARD_INTERVAL
        st.session_state.play_reward_count += 1
        roll = random.random()

        # 49.5%: 환생 코인 500개
        if roll < 0.495:
            st.session_state.rebirth_coins += 500
            message = "⏱️ 5분 플레이 보상! 환생 코인 +500개!"

        # 49.5%: 클릭 수 +100
        elif roll < 0.99:
            st.session_state.clicks += 100
            message = "⏱️ 5분 플레이 보상! 클릭 수 +100!"
            mission_rewards = check_milestones()
            if mission_rewards:
                message += " | " + " / ".join(mission_rewards)

        # 1%: 30초 동안 클릭 수 2배
        else:
            st.session_state.click_double_until = max(
                st.session_state.click_double_until, now
            ) + 30
            message = "🌟 희귀 보상! 30초 동안 클릭 수 2배!"

        st.session_state.last_time_reward_message = message
        st.session_state.last_time_reward_at = now


def format_duration(seconds):
    total = max(0, int(seconds))
    hours = total // 3600
    minutes = (total % 3600) // 60
    secs = total % 60
    if hours:
        return f"{hours:02d}:{minutes:02d}:{secs:02d}"
    return f"{minutes:02d}:{secs:02d}"


@st.fragment(run_every=1.0)
def live_status():
    process_background()

    col1, col2 = st.columns(2)
    with col1:
        st.metric("🪙 보유 골드", f"{st.session_state.gold:,}")
    with col2:
        st.metric("🖱️ 총 클릭 수", f"{st.session_state.clicks:,}")

    elapsed_in_cycle = st.session_state.play_time_seconds % PLAY_REWARD_INTERVAL
    remaining = PLAY_REWARD_INTERVAL - elapsed_in_cycle
    progress = elapsed_in_cycle / PLAY_REWARD_INTERVAL

    st.caption(
        f"⏱️ 플레이 타임 {format_duration(st.session_state.play_time_seconds)}"
        f"  ·  다음 랜덤 보상까지 {format_duration(remaining)}"
    )
    st.progress(progress)

    now = time.time()
    buff_remaining = st.session_state.click_double_until - now
    if buff_remaining > 0:
        st.success(f"🌟 클릭 수 2배 효과 활성화! 남은 시간 {buff_remaining:.1f}초")

    if (
        st.session_state.last_time_reward_message
        and now - st.session_state.last_time_reward_at < 15
    ):
        st.info(st.session_state.last_time_reward_message)


# ============================================================
# 11. 플레이어 스탯 화면
# ============================================================
def show_player_stats():
    process_background()
    st.header("👤 PLAYER STATUS")

    col1, col2 = st.columns(2)
    with col1:
        st.metric("🪙 보유 골드", f"{st.session_state.gold:,}")
    with col2:
        st.metric("🖱️ 현재 클릭 수", f"{st.session_state.clicks:,}")

    col3, col4 = st.columns(2)
    with col3:
        st.metric("🔄 환생 코인", f"{st.session_state.rebirth_coins:,}")
    with col4:
        st.metric("환생 횟수", f"{st.session_state.total_rebirths:,}회")

    st.divider()
    st.subheader("🏅 칭호")
    show_title_selector()

    with st.expander("칭호 해금 조건"):
        for required, title in TITLES:
            status = "✅ 해금" if st.session_state.total_rebirths >= required else "🔒 잠김"
            st.write(f"{status} · 환생 {required}회 — {title}")

    st.divider()
    st.subheader("⚔️ 장착 장비")
    necklace, necklace_level = best_equipment("necklace")
    ring, ring_level = best_equipment("ring")
    col1, col2 = st.columns(2)

    with col1:
        st.markdown("### 📿 목걸이")
        if necklace:
            st.success(f"{RARITY_EMOJI[necklace]} {necklace} +{necklace_level}강")
        else:
            st.info("미착용")
        st.write(f"골드 보너스: +{format_percent(equipment_bonus('necklace'))}")

    with col2:
        st.markdown("### 💍 반지")
        if ring:
            st.success(f"{RARITY_EMOJI[ring]} {ring} +{ring_level}강")
        else:
            st.info("미착용")
        st.write(f"크리티컬 보너스: +{format_percent(equipment_bonus('ring'))}")

    st.divider()
    st.subheader("📊 능력치")
    col1, col2 = st.columns(2)
    with col1:
        st.metric("클릭당 골드", f"+{st.session_state.power}")
        st.metric("기본 크리티컬", f"{st.session_state.critical_chance}%")
    with col2:
        st.metric("최종 크리티컬", format_percent(effective_critical()))
        st.metric("헤드샷 확률", f"{st.session_state.headshot_chance}%")
    st.write(f"크리티컬 성공: {st.session_state.critical_hits:,}회")
    st.write(f"헤드샷 성공: {st.session_state.headshot_hits:,}회")

    st.divider()
    st.subheader("🐾 펫")
    st.write(
        f"🐱 고양이: {'보유' if st.session_state.cat_owned else '미보유'}"
        + (f" · {st.session_state.cat_interval}초 간격 · 누적 {st.session_state.cat_total_earned:,} GOLD" if st.session_state.cat_owned else "")
    )
    st.write(
        f"🐶 강아지: {'보유' if st.session_state.dog_owned else '미보유'}"
        + (f" · {st.session_state.dog_interval}초 간격 · 누적 {st.session_state.dog_total_earned:,} GOLD" if st.session_state.dog_owned else "")
    )

    st.divider()
    st.subheader("🔄 환생 장비")
    st.write(f"미니건: {'보유' if st.session_state.minigun_owned else '미보유'}")
    if st.session_state.minigun_owned:
        st.write(f"미니건 간격: {st.session_state.minigun_interval:.2f}초")
    st.write(f"골드 나무: {st.session_state.gold_tree_count}/5그루")
    st.write(f"헤드샷: {'보유' if st.session_state.headshot_owned else '미보유'}")

    st.divider()
    st.subheader("⏱️ 플레이 기록")
    st.metric("누적 플레이 시간", format_duration(st.session_state.play_time_seconds))
    st.metric("받은 5분 보상 횟수", f"{st.session_state.play_reward_count:,}회")
    st.metric("장비 상자 개봉", f"{st.session_state.chest_opened:,}회")


# ============================================================
# 12. 간단한 디자인
# ============================================================
st.markdown("""
<style>
.stApp { background-color: #171923; color: white; }
h1 { color: #ffd43b !important; text-align: center; }
h2, h3 { color: #f5d16b !important; }
div.stButton > button { border-radius: 12px; min-height: 44px; font-weight: bold; }
</style>
""", unsafe_allow_html=True)


# ============================================================
# 13. 제목 및 알림
# ============================================================
st.title("🪙 GOLD CLICKER")

if st.session_state.notice:
    kind = st.session_state.notice_type
    if kind == "success":
        st.success(st.session_state.notice)
    elif kind == "error":
        st.error(st.session_state.notice)
    else:
        st.info(st.session_state.notice)
    st.session_state.notice = ""


# ============================================================
# 14. 메인 탭: 게임 / 상점 / 플레이어 스탯
# ============================================================
game_tab, shop_tab, stats_tab = st.tabs([
    "🎮 게임",
    "🛒 상점",
    "👤 플레이어 스탯",
])


# ============================================================
# 15. 게임 탭
# ============================================================
with game_tab:
    live_status()
    st.divider()

    st.button(
        "🪙 GOLD 획득!",
        use_container_width=True,
        on_click=click_gold,
        key="main_click_button",
    )

    st.divider()
    with st.expander("🏆 성장 미션 및 환생 진행도", expanded=True):
        requirement = rebirth_required_clicks()
        current_clicks = st.session_state.clicks
        st.write(f"현재 클릭 수: **{current_clicks:,} / {requirement:,}**")
        st.progress(min(current_clicks / requirement, 1.0))

        for target, name, reward in MILESTONES:
            if target in st.session_state.claimed_milestones:
                st.success(f"✅ {name} · 보상 수령 완료")
            else:
                st.write(f"🔒 {name} · {target:,} 클릭 · 보상 {reward:,} GOLD")

        if current_clicks >= requirement:
            st.success("🔄 환생 조건 달성! 상점의 환생 탭에서 환생할 수 있어요.")
        else:
            st.info(f"다음 환생까지 {requirement - current_clicks:,} 클릭 남음")

    st.divider()
    st.caption("자동 수익은 골드만 증가시키며 클릭 수에는 포함되지 않습니다.")


# ============================================================
# 16. 상점 탭
# ============================================================
with shop_tab:
    normal_tab, pet_tab, equipment_tab, rebirth_tab = st.tabs([
        "⚡ 일반",
        "🐾 펫",
        "⚔️ 장비",
        "🔄 환생",
    ])

    # 일반 상점
    with normal_tab:
        st.subheader("⚡ 클릭 강화")
        st.write("클릭당 골드 획득량 +1")
        st.write(f"현재 가격: **{st.session_state.price:,} GOLD**")
        st.caption("구매 후 다음 가격 상승 확률")
        st.write("50% → 1.5배 · 45% → 2배 · 5% → 1.1배")
        st.button("클릭 강화 구매", use_container_width=True, on_click=buy_click_upgrade, key="buy_click_upgrade")

        st.divider()
        st.subheader("💥 크리티컬 강화")
        st.write(f"기본 확률: {st.session_state.critical_chance}% / 반지 보너스: +{format_percent(equipment_bonus('ring'))}")
        st.write(f"최종 확률: **{format_percent(effective_critical())}** · 기본 강화 최대 50%")
        if st.session_state.critical_chance < 50:
            st.write(f"다음 가격: {st.session_state.critical_price:,} GOLD")
            st.button("크리티컬 업그레이드", use_container_width=True, on_click=buy_critical, key="buy_critical")
        else:
            st.success("기본 크리티컬 강화 최대치 달성!")

        st.divider()
        st.subheader("🤖 기존 오토 클릭커")
        if st.session_state.clicks >= 1000:
            if not st.session_state.auto_owned:
                st.write("10,000 GOLD · 1초마다 +1 GOLD")
                st.button("오토 클릭커 구매", use_container_width=True, on_click=buy_auto, key="buy_auto")
            else:
                st.success("오토 클릭커 보유 중")
                st.write(f"획득량: {st.session_state.auto_power} GOLD / 간격: {st.session_state.auto_interval:.2f}초")
                st.write(f"업그레이드 가격: {st.session_state.auto_upgrade_price:,} GOLD")
                st.button(
                    "오토 클릭커 업그레이드",
                    use_container_width=True,
                    disabled=st.session_state.auto_interval <= 0.10,
                    on_click=buy_auto_upgrade,
                    key="upgrade_auto",
                )
        else:
            st.info(f"오토 클릭커는 클릭 1,000회부터 해금됩니다. 현재 {st.session_state.clicks:,}회")

    # 펫 상점
    with pet_tab:
        st.subheader("🐱 고양이")
        if st.session_state.cat_owned:
            st.success("고양이 보유 중")
            st.write("보상: 10초 기본 · 100~200 GOLD")
            st.write(f"현재 간격: {st.session_state.cat_interval}초 · 누적 수익: {st.session_state.cat_total_earned:,} GOLD")
            if st.session_state.cat_interval > 1:
                st.write(f"업그레이드 가격: {st.session_state.cat_upgrade_price:,} GOLD")
                st.caption("구매 시 간격 -1초 · 다음 가격 5배")
                st.button("고양이 업그레이드", use_container_width=True, on_click=upgrade_cat, key="upgrade_cat")
            else:
                st.success("최대 속도 달성! (1초)")
        else:
            st.write("가격: 2,500 GOLD · 10초마다 100~200 GOLD")
            st.button("고양이 구매", use_container_width=True, on_click=buy_cat, key="buy_cat")

        st.divider()
        st.subheader("🐶 강아지")
        if st.session_state.dog_owned:
            st.success("강아지 보유 중")
            st.write("보상: 15초 기본 · 10~500 GOLD")
            st.write(f"현재 간격: {st.session_state.dog_interval}초 · 누적 수익: {st.session_state.dog_total_earned:,} GOLD")
            if st.session_state.dog_interval > 1:
                st.write(f"업그레이드 가격: {st.session_state.dog_upgrade_price:,} GOLD")
                st.caption("구매 시 간격 -1초 · 다음 가격 5배")
                st.button("강아지 업그레이드", use_container_width=True, on_click=upgrade_dog, key="upgrade_dog")
            else:
                st.success("최대 속도 달성! (1초)")
        else:
            st.write("가격: 2,500 GOLD · 15초마다 10~500 GOLD")
            st.button("강아지 구매", use_container_width=True, on_click=buy_dog, key="buy_dog")

    # 장비 상점
    with equipment_tab:
        st.subheader("🎁 장비 상자")
        st.caption("목걸이: 골드 획득량 증가 · 반지: 크리티컬 확률 증가")
        cols = st.columns(3)
        for col, chest_id in zip(cols, ["wood", "basic", "treasure"]):
            chest = CHESTS[chest_id]
            with col:
                st.write(f"**{chest['name']}**")
                st.caption(f"{chest['price']:,} GOLD")
                st.button("열기", use_container_width=True, on_click=open_chest, args=(chest_id,), key=f"open_{chest_id}")

        with st.expander("상자별 등장 확률"):
            for chest_id, chest in CHESTS.items():
                st.write(f"**{chest['name']}**")
                for rarity, probability in chest["weights"].items():
                    st.write(f"{RARITY_EMOJI[rarity]} {rarity}: {probability}%")
                st.caption("목걸이 50% · 반지 50%")
                st.divider()

        st.divider()
        st.subheader("🎒 장비 인벤토리")
        st.caption("같은 장비 중복 10개 소비 → +1강 · 강화당 +0.5%p · 최대 +10강")

        for slot in ["necklace", "ring"]:
            st.markdown("#### 📿 목걸이" if slot == "necklace" else "#### 💍 반지")
            current_rarity, _ = best_equipment(slot)
            for rarity in RARITIES:
                item = st.session_state.equipment[slot][rarity]
                if not item["owned"]:
                    continue
                with st.container(border=True):
                    st.write(f"**{RARITY_EMOJI[rarity]} {rarity} {slot_name(slot)}**")
                    if current_rarity == rarity:
                        st.success("현재 장착 중")
                    bonus = RARITY_STATS[rarity] + item["level"] * 0.5
                    stat_name = "골드 획득량" if slot == "necklace" else "크리티컬 확률"
                    st.write(f"{stat_name}: +{format_percent(bonus)}")
                    st.write(f"강화: +{item['level']}/10 · 중복: {item['duplicates']}/10")
                    if item["level"] < 10:
                        st.progress(min(item["duplicates"] / 10, 1.0))
                        st.button(
                            f"{rarity} {slot_name(slot)} 강화",
                            use_container_width=True,
                            disabled=item["duplicates"] < 10,
                            on_click=upgrade_equipment,
                            args=(slot, rarity),
                            key=f"upgrade_{slot}_{rarity}",
                        )
                    else:
                        st.success("최대 강화")

        if not any(
            st.session_state.equipment[slot][rarity]["owned"]
            for slot in ["necklace", "ring"]
            for rarity in RARITIES
        ):
            st.info("아직 획득한 장비가 없습니다. 상자를 열어 장비를 모아 보세요!")

    # 환생 상점
    with rebirth_tab:
        st.subheader("🔄 환생")
        st.metric("보유 환생 코인", f"{st.session_state.rebirth_coins:,}개")
        st.metric("누적 환생 횟수", f"{st.session_state.total_rebirths:,}회")
        requirement = rebirth_required_clicks()
        st.write(f"환생 필요 클릭 수: **{requirement:,}회**")
        st.progress(min(st.session_state.clicks / requirement, 1.0))
        st.write(f"현재 클릭 수: {st.session_state.clicks:,}회")
        st.caption("환생하면 골드와 현재 클릭 수가 초기화됩니다. 장비, 펫, 업그레이드, 환생 코인은 유지됩니다.")
        st.button(
            "🔄 환생하기 · 환생 코인 +1",
            use_container_width=True,
            disabled=st.session_state.clicks < requirement,
            on_click=perform_rebirth,
            key="perform_rebirth",
        )

        st.divider()
        st.subheader("🔫 미니건")
        if not st.session_state.minigun_owned:
            st.write("0.1초마다 골드 +1 · 클릭 수에는 포함되지 않음")
            st.write("가격: **5 환생 코인**")
            st.button(
                "미니건 구매",
                use_container_width=True,
                disabled=st.session_state.rebirth_coins < 5,
                on_click=buy_minigun,
                key="buy_minigun",
            )
        else:
            st.success("미니건 보유 중")
            st.write(f"현재 간격: {st.session_state.minigun_interval:.2f}초")
            st.write("업그레이드: 10,000 GOLD를 사용해 간격 -0.01초 · 최소 0.03초")
            st.button(
                "미니건 속도 업그레이드 · 10,000 GOLD",
                use_container_width=True,
                disabled=(st.session_state.minigun_interval <= 0.03 or st.session_state.gold < 10000),
                on_click=upgrade_minigun,
                key="upgrade_minigun",
            )

        st.divider()
        st.subheader("🌳 골드 나무")
        st.write("나무 1그루당 1분마다 5,000 GOLD · 클릭 수에는 포함되지 않음")
        st.write(f"보유: **{st.session_state.gold_tree_count}/5그루**")
        st.write("가격: 1 환생 코인 / 그루")
        st.button(
            "골드 나무 구매",
            use_container_width=True,
            disabled=(st.session_state.gold_tree_count >= 5 or st.session_state.rebirth_coins < 1),
            on_click=buy_gold_tree,
            key="buy_gold_tree",
        )

        st.divider()
        st.subheader("🎯 헤드샷")
        if not st.session_state.headshot_owned:
            st.write("1% 확률로 골드와 클릭 수 10배")
            st.write("가격: 2 환생 코인")
            st.button(
                "헤드샷 구매",
                use_container_width=True,
                disabled=st.session_state.rebirth_coins < 2,
                on_click=buy_headshot,
                key="buy_headshot",
            )
        else:
            st.success("헤드샷 보유 중")
            st.metric("현재 발동 확률", f"{st.session_state.headshot_chance}%")
            st.write("발동 시 골드와 클릭 수 10배")
            st.button(
                "헤드샷 확률 +1% · 환생 코인 1개",
                use_container_width=True,
                disabled=(st.session_state.headshot_chance >= 10 or st.session_state.rebirth_coins < 1),
                on_click=upgrade_headshot,
                key="upgrade_headshot",
            )

        st.divider()
        st.subheader("⏱️ 5분 플레이 보상")
        st.write("플레이 시간 5분마다 아래 보상 중 하나를 무작위로 획득합니다.")
        st.write("• 49.5%: 환생 코인 +500개")
        st.write("• 49.5%: 클릭 수 +100")
        st.write("• 1%: 30초 동안 클릭 수 2배")


# ============================================================
# 17. 플레이어 스탯 탭
# ============================================================
with stats_tab:
    show_player_stats()


# ============================================================
# 18. 하단
# ============================================================
st.divider()
st.caption("🪙 GOLD CLICKER · REBIRTH & PLAYTIME UPDATE")
