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
