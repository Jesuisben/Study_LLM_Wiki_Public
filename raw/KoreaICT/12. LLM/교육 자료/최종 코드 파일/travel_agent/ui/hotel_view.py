import streamlit as st

from chapter09_agent.travel_agent.constant.constants import AGENT_PRINT_FILE


def show_hotel(hotel_list):
    # 호텔 콤보 박스 담당
    if not hotel_list:
        print("호텔 목록 없음")
        return

    st.subheader(
        "🏨 호텔 선택"
    )

    def hotel_label(hotel):
        return (
            f"{hotel.name} | ⭐ {hotel.rating} | 💰 {hotel.price:,.0f}원"
        )

    selected_hotel = st.selectbox(
        "호텔을 선택하세요",
        hotel_list,
        format_func=hotel_label
    )

    st.subheader(
        "선택한 호텔 정보"
    )

    st.text(
        str(selected_hotel)
    )

    with open(AGENT_PRINT_FILE, "at", encoding="utf-8") as agent_file:
        print("\n===== 선택한 호텔 정보 출력 =====\n")
        agent_file.write(str(selected_hotel))

    return selected_hotel