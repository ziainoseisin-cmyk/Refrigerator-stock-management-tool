import streamlit as st
import pandas as pd
import time
from datetime import datetime

# --- 初期設定 ---
st.set_page_config(page_title="我が家の冷蔵庫", layout="centered")

# --- データの読み込み・保存のシミュレーション ---
# Web版ではブラウザを閉じても消えないよう、本来はDBが必要ですが、
# 動作確認用にセッション（開いている間だけ有効なメモリ）を使います。
if 'inventory' not in st.session_state:
    st.session_state.inventory = []
if 'egg_count' not in st.session_state:
    st.session_state.egg_count = 0

# --- カテゴリ定義 ---
VEGE_ICONS = {'大根':'🍢','にんじん':'🥕','玉ねぎ':'🧅','じゃがいも':'🥔','キャベツ':'🥬','レタス':'🥬','白菜':'🥬','ピーマン':'🫑','なす':'🍆','きゅうり':'🥒','トマト':'🍅'}
MEAT_TYPES = {
    '豚肉':{'icon':'🐷','parts':['細切れ','バラ','ロース','ひき肉','その他']},
    '鶏肉':{'icon':'🐔','parts':['もも','むね','ひき肉','その他']},
    '牛肉':{'icon':'🐮','parts':['バラ','ロース','ひき肉','その他']},
    'その他':{'icon':'🍖','parts':[]}
}

# --- ヘッダー・卵管理 ---
st.title("🧊 冷蔵庫管理 Web")
c1, c2 = st.columns([2, 1])
with c1:
    st.subheader(f"🥚 たまご残量: {st.session_state.egg_count}個")
with c2:
    if st.button("🥚＋1"):
        st.session_state.egg_count += 1
        st.rerun()
    if st.button("🥚ー1"):
        st.session_state.egg_count = max(0, st.session_state.egg_count - 1)
        st.rerun()

st.divider()

# --- アイテム追加エリア ---
with st.expander("➕ 新しいアイテムを追加する", expanded=False):
    tab_meat, tab_vege, tab_other = st.tabs(["🥩 肉", "🥬 野菜", "📦 その他"])
    
    cat_dest = st.radio("保存先", ["冷蔵庫", "冷凍庫", "常温"], horizontal=True)

    with tab_meat:
        m_type = st.selectbox("肉の種類", list(MEAT_TYPES.keys()))
        if m_type == "その他":
            m_part = st.text_input("名前を入力 (例: ラム肉)")
        else:
            m_part = st.selectbox("部位", MEAT_TYPES[m_type]['parts'])
        m_gram = st.number_input("グラム数(g)", value=200, step=50)
        if st.button("🥩 肉を保存"):
            name = f"{MEAT_TYPES[m_type].get('icon', '🍖')} {m_type} {m_part}"
            st.session_state.inventory.insert(0, {"name": name, "amount": f"{m_gram}g", "cat": cat_dest, "time": time.time()})
            st.success("保存しました！")
            st.rerun()

    with tab_vege:
        v_name = st.selectbox("野菜を選択", list(VEGE_ICONS.keys()) + ["その他"])
        if v_name == "その他":
            v_name = st.text_input("野菜名を入力")
        v_slider = st.select_slider("残量", options=["1/4", "1/3", "1/2", "2/3", "3/4", "全部"], value="全部")
        if st.button("🥬 野菜を保存"):
            icon = VEGE_ICONS.get(v_name, "🥗")
            st.session_state.inventory.insert(0, {"name": f"{icon} {v_name}", "amount": f"残量: {v_slider}", "cat": cat_dest, "time": time.time()})
            st.success("保存しました！")
            st.rerun()

    with tab_other:
        o_name = st.text_input("アイテム名 (例: 納豆、牛乳)")
        o_amount = st.text_input("残量 (例: 3パック, 50%)", value="全部")
        if st.button("📦 その他を保存"):
            st.session_state.inventory.insert(0, {"name": f"📦 {o_name}", "amount": o_amount, "cat": cat_dest, "time": time.time()})
            st.success("保存しました！")
            st.rerun()

# --- メインリスト表示 ---
st.write("### 📋 在庫リスト")
target_cat = st.segmented_control("場所を選択", ["冷蔵庫", "冷凍庫", "常温"], default="冷蔵庫")

# フィルタリング
items = [i for i in st.session_state.inventory if i['cat'] == target_cat]

if not items:
    st.info(f"{target_cat}は空っぽです。")
else:
    for idx, item in enumerate(items):
        with st.container(border=True):
            col_text, col_date, col_del = st.columns([3, 1, 1])
            with col_text:
                st.write(f"**{item['name']}**")
                st.caption(f"内容量: {item['amount']}")
            with col_date:
                dt = datetime.fromtimestamp(item['time']).strftime('%m/%d')
                st.write(f"📅 {dt}")
            with col_del:
                if st.button("🗑️", key=f"del_{idx}"):
                    st.session_state.inventory.remove(item)
                    st.rerun()

# --- 戻す機能 ---
if st.sidebar.button("↩︎ 直前の操作を取り消す"):
    st.sidebar.write("※Web版では実装準備中")
