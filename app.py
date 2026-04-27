"""
♠ Poker Analytics Engine — Streamlit Dashboard
================================================
Designed to match the React/JSX dashboard aesthetic.
Deploy: Push to GitHub → share.streamlit.io
"""

import streamlit as st
import streamlit.components.v1 as components
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
import numpy as np
import random
import time
import json
from collections import Counter
from treys import Card, Evaluator, Deck

# ─────────────────────────────────────────────────────────────
# CONFIG
# ─────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="♠ Poker Analytics Engine",
    page_icon="♠",
    layout="wide",
    initial_sidebar_state="collapsed",
)

RANKS = list("AKQJT98765432")
SUITS_MAP = {"s": "♠", "h": "♥", "d": "♦", "c": "♣"}
SUIT_COLORS = {"s": "#b0b8c8", "h": "#c0392b", "d": "#2980b9", "c": "#27ae60"}
SUIT_LIST = ["s", "h", "d", "c"]
HAND_CLASSES = [
    "Straight Flush", "Four of a Kind", "Full House", "Flush",
    "Straight", "Three of a Kind", "Two Pair", "Pair", "High Card",
]
RANKS_DATA = [
    ["AA",85.72,1],["KK",81.47,2],["QQ",80.42,3],["JJ",76.98,4],["TT",74.52,5],
    ["99",71.53,6],["88",69.63,7],["AKs",67.12,8],["AJo",65.62,9],["77",65.5,10],
    ["AKo",65.3,11],["AJs",64.78,12],["AQo",64.68,13],["AQs",64.48,14],["ATs",63.8,15],
    ["KJs",63.1,16],["KTs",62.72,17],["66",62.67,18],["KQs",62.63,19],["KJo",62.37,20],
    ["A8s",62.15,21],["A9s",62.15,22],["55",61.42,23],["ATo",61.35,24],["KQo",60.87,25],
    ["QTs",60.35,26],["A8o",60.3,27],["A7s",60.3,28],["QJs",60.25,29],["A4s",60.1,30],
    ["A6s",59.9,31],["A5s",59.63,32],["A9o",59.4,33],["K9s",58.87,34],["QJo",58.47,35],
    ["KTo",58.23,36],["A7o",58.12,37],["44",57.93,38],["Q9s",57.7,39],["K7s",57.7,40],
    ["QTo",57.68,41],["A5o",57.58,42],["A2s",57.52,43],["K9o",57.43,44],["A3s",57.4,45],
    ["K8s",57.38,46],["JTs",57.2,47],["J9s",57.12,48],["A3o",56.62,49],["A6o",56.6,50],
    ["A4o",56.57,51],["K7o",56.53,52],["K6s",56.27,53],["K8o",56.18,54],["A2o",55.88,55],
    ["Q9o",55.78,56],["K5s",55.75,57],["JTo",55.28,58],["K4s",55.05,59],["Q7s",54.77,60],
    ["T9s",54.68,61],["K5o",54.65,62],["J9o",54.58,63],["33",54.47,64],["Q8s",54.4,65],
    ["K6o",53.75,66],["K2s",53.33,67],["J8s",53.17,68],["Q6s",53.13,69],["Q5s",53.07,70],
    ["K3s",53.07,71],["T9o",52.83,72],["Q7o",52.78,73],["Q8o",52.77,74],["J7s",52.35,75],
    ["T8s",51.85,76],["K4o",51.72,77],["J6s",51.63,78],["98s",51.22,79],["Q3s",51.1,80],
    ["Q2s",51.02,81],["Q6o",50.93,82],["J8o",50.9,83],["Q5o",50.73,84],["Q4s",50.55,85],
    ["T6s",50.43,86],["J7o",50.4,87],["K3o",50.28,88],["J4s",50.12,89],["T7s",49.95,90],
    ["J5s",49.6,91],["Q3o",49.17,92],["22",49.13,93],["97s",48.98,94],["J6o",48.88,95],
    ["T8o",48.68,96],["K2o",48.5,97],["Q4o",48.33,98],["87s",47.92,99],["T7o",47.73,100],
    ["T5s",47.5,101],["J2s",47.13,102],["98o",46.92,103],["J3s",46.87,104],["86s",46.75,105],
    ["J3o",46.55,106],["J5o",46.38,107],["76s",46.35,108],["96s",46.27,109],["Q2o",46.2,110],
    ["J4o",45.7,111],["85s",45.5,112],["87o",45.45,113],["97o",45.43,114],["T4s",45.33,115],
    ["75s",44.95,116],["95s",44.8,117],["J2o",44.72,118],["T5o",44.72,119],["T6o",44.67,120],
    ["92s",43.93,121],["T3s",43.87,122],["96o",43.73,123],["95o",43.72,124],["93s",43.72,125],
    ["86o",43.48,126],["65s",43.4,127],["T3o",43.15,128],["T4o",43.12,129],["74s",43.03,130],
    ["84s",42.8,131],["T2s",42.67,132],["94s",42.47,133],["T2o",41.77,134],["85o",41.55,135],
    ["64s",41.55,136],["83s",41.55,137],["76o",41.35,138],["93o",40.48,139],["94o",40.37,140],
    ["73s",40.32,141],["75o",39.82,142],["53s",39.75,143],["82s",39.7,144],["65o",39.68,145],
    ["54s",39.33,146],["63s",38.95,147],["43s",38.77,148],["83o",38.73,149],["84o",38.72,150],
    ["72s",38.35,151],["92o",38.27,152],["74o",38.02,153],["54o",37.48,154],["62s",37.42,155],
    ["63o",37.2,156],["52s",36.88,157],["64o",36.42,158],["73o",36.25,159],["32s",36.1,160],
    ["82o",36.0,161],["53o",35.87,162],["42s",35.82,163],["72o",35.68,164],["62o",35.6,165],
    ["43o",35.52,166],["52o",33.62,167],["42o",32.7,168],["32o",31.12,169],
]

evaluator = Evaluator()

# ─────────────────────────────────────────────────────────────
# INJECT CUSTOM CSS — Matches JSX dark/gold aesthetic
# ─────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;700&family=JetBrains+Mono:wght@400;600;800&display=swap');

/* ── Global ─────────────────────────────── */
.stApp { background-color: #0a0a0f !important; }
section[data-testid="stSidebar"] { background-color: #0e0e16 !important; }
h1, h2, h3, h4 { font-family: 'JetBrains Mono', monospace !important; color: #e0e0e0 !important; }
p, span, li, label, .stMarkdown { color: #c0c0c8 !important; }
#MainMenu, footer, header, div[data-testid="stDecoration"] { display: none !important; }

/* ── Tabs ───────────────────────────────── */
.stTabs [data-baseweb="tab-list"] {
    gap: 8px; justify-content: center;
    background: transparent; border-bottom: none !important;
}
.stTabs [data-baseweb="tab"] {
    background: rgba(255,255,255,0.04) !important;
    border-radius: 8px !important; border: 1px solid rgba(255,255,255,0.08) !important;
    padding: 8px 24px !important;
    font-family: 'JetBrains Mono', monospace !important;
    font-weight: 700 !important; font-size: 12px !important;
    letter-spacing: 1px !important; color: rgba(255,255,255,0.45) !important;
}
.stTabs [aria-selected="true"] {
    background: linear-gradient(135deg, #e8b923, #f39c12) !important;
    color: #0a0a0f !important; border-color: transparent !important;
}
.stTabs [data-baseweb="tab-highlight"] { display: none !important; }
.stTabs [data-baseweb="tab-border"] { display: none !important; }

/* ── Inputs ─────────────────────────────── */
input[type="number"], .stSelectbox [data-baseweb="select"],
.stTextInput input, .stNumberInput input {
    background: rgba(255,255,255,0.04) !important;
    border: 1px solid rgba(255,255,255,0.1) !important;
    border-radius: 8px !important; color: #e0e0e0 !important;
    font-family: 'JetBrains Mono', monospace !important;
}
.stSelectbox label, .stNumberInput label, .stTextInput label, .stSlider label {
    font-family: 'JetBrains Mono', monospace !important;
    font-size: 11px !important; letter-spacing: 1px !important;
    text-transform: uppercase !important; color: rgba(255,255,255,0.4) !important;
}

/* ── Slider ─────────────────────────────── */
.stSlider [data-baseweb="slider"] [role="slider"] {
    background: #e8b923 !important; border-color: #e8b923 !important;
}
.stSlider [data-testid="stTickBar"] { display:none; }

/* ── Buttons ────────────────────────────── */
.stButton > button[kind="primary"], button[data-testid="stBaseButton-primary"] {
    background: linear-gradient(135deg, #e8b923, #f39c12) !important;
    color: #0a0a0f !important; border: none !important; border-radius: 8px !important;
    font-family: 'JetBrains Mono', monospace !important;
    font-weight: 800 !important; font-size: 13px !important; letter-spacing: 1px !important;
}
.stButton > button[kind="secondary"], button[data-testid="stBaseButton-secondary"] {
    background: rgba(255,255,255,0.04) !important;
    border: 1px solid rgba(255,255,255,0.1) !important; border-radius: 8px !important;
    color: rgba(255,255,255,0.5) !important;
    font-family: 'JetBrains Mono', monospace !important;
}

/* ── Dividers ───────────────────────────── */
hr { border-color: rgba(255,255,255,0.06) !important; }

/* ── Cards row ──────────────────────────── */
.card-chip {
    display: inline-flex; flex-direction: column;
    align-items: center; justify-content: center;
    width: 48px; height: 66px; border-radius: 8px;
    border: 2px solid rgba(232,185,35,0.5);
    background: linear-gradient(135deg, #1a1a2e, #16213e);
    font-family: 'JetBrains Mono', monospace; font-weight: 700;
    margin: 3px; box-shadow: 0 2px 10px rgba(0,0,0,0.4);
}
.card-chip .r { font-size: 16px; line-height: 1; }
.card-chip .s { font-size: 18px; line-height: 1; }

/* ── Surface panels ─────────────────────── */
.surface {
    background: rgba(255,255,255,0.02); border: 1px solid rgba(255,255,255,0.06);
    border-radius: 14px; padding: 20px; margin-bottom: 16px;
}
.surface-label {
    font-family: 'JetBrains Mono', monospace; font-size: 10px;
    color: rgba(255,255,255,0.35); letter-spacing: 2px; font-weight: 600;
    text-transform: uppercase; margin-bottom: 10px;
}

/* ── Decision banner ────────────────────── */
.decision-box {
    border-radius: 14px; padding: 20px; text-align: center; margin: 16px 0;
}
.decision-box.positive { background: rgba(39,174,96,0.1); border: 2px solid #27ae60; }
.decision-box.negative { background: rgba(192,57,43,0.1); border: 2px solid #c0392b; }
.decision-box .label { font-size: 11px; color: rgba(255,255,255,0.45); letter-spacing: 2px; margin-bottom: 4px; }
.decision-box .verdict {
    font-size: 32px; font-weight: 800; font-family: 'JetBrains Mono', monospace;
}
.decision-box .detail {
    font-size: 13px; color: rgba(255,255,255,0.5); margin-top: 6px;
    font-family: 'JetBrains Mono', monospace;
}

/* ── Metric cards ───────────────────────── */
.metric-card {
    background: rgba(255,255,255,0.03); border: 1px solid rgba(255,255,255,0.08);
    border-radius: 12px; padding: 16px; text-align: center;
}
.metric-card .val {
    font-family: 'JetBrains Mono', monospace; font-size: 22px; font-weight: 800; color: #e8b923;
}
.metric-card .lbl {
    font-size: 10px; letter-spacing: 2px; text-transform: uppercase;
    color: rgba(255,255,255,0.35); margin-top: 4px;
}

/* ── Mini bar chart ─────────────────────── */
.mini-bar-row { display: flex; align-items: center; gap: 8px; margin-bottom: 4px; }
.mini-bar-label {
    font-size: 11px; color: rgba(255,255,255,0.5); width: 110px;
    text-align: right; font-family: 'JetBrains Mono', monospace; flex-shrink: 0;
}
.mini-bar-track {
    flex: 1; height: 16px; background: rgba(255,255,255,0.04);
    border-radius: 4px; overflow: hidden;
}
.mini-bar-fill {
    height: 100%; border-radius: 4px;
    background: linear-gradient(90deg, #e8b923, #f39c12);
}
.mini-bar-pct {
    font-size: 11px; color: rgba(255,255,255,0.55); width: 45px;
    font-family: 'JetBrains Mono', monospace;
}

/* ── Preflop grid cell ──────────────────── */
.pf-cell {
    display: flex; align-items: center; justify-content: center;
    aspect-ratio: 1; border-radius: 3px; font-size: 9px; font-weight: 700;
    font-family: 'JetBrains Mono', monospace; color: #fff;
    cursor: default; transition: transform 0.1s;
}
.pf-cell:hover { transform: scale(1.12); opacity: 1 !important; }

/* ── Concept cards ──────────────────────── */
.concept-card {
    background: rgba(255,255,255,0.02); border: 1px solid rgba(255,255,255,0.06);
    border-radius: 10px; padding: 14px;
}
.concept-card .title {
    font-size: 12px; font-weight: 700; color: #e8b923; margin-bottom: 6px;
    font-family: 'JetBrains Mono', monospace;
}
.concept-card .desc { font-size: 11px; color: rgba(255,255,255,0.5); line-height: 1.5; }

/* ── Info box ───────────────────────────── */
div[data-testid="stAlert"] {
    background: rgba(255,255,255,0.03) !important;
    border: 1px solid rgba(255,255,255,0.08) !important;
    border-radius: 10px !important; color: rgba(255,255,255,0.5) !important;
}

/* ── Expander ───────────────────────────── */
details { background: rgba(255,255,255,0.02) !important; border: 1px solid rgba(255,255,255,0.06) !important; border-radius: 10px !important; }

/* ── Top/Bottom lists ───────────────────── */
.rank-row {
    display: flex; justify-content: space-between; padding: 3px 0;
    font-size: 12px; font-family: 'JetBrains Mono', monospace;
}

/* ── Footer ─────────────────────────────── */
.footer {
    text-align: center; margin-top: 40px; padding: 16px;
    font-size: 10px; color: rgba(255,255,255,0.15); letter-spacing: 1.5px;
}
</style>
""", unsafe_allow_html=True)


# ─────────────────────────────────────────────────────────────
# HELPERS
# ─────────────────────────────────────────────────────────────
def parse_card(s):
    s = s.strip()
    return Card.new(s[0].upper() + s[1].lower())


def card_html(rank, suit):
    color = SUIT_COLORS[suit]
    symbol = SUITS_MAP[suit]
    return f'<span class="card-chip"><span class="r" style="color:{color}">{rank}</span><span class="s" style="color:{color}">{symbol}</span></span>'


def monte_carlo_equity(hero_hand, villain_hand=None, board=None, num_villains=1, simulations=10000):
    if board is None:
        board = []
    dead_cards = set(hero_hand + board)
    if villain_hand:
        dead_cards |= set(villain_hand)
        num_villains = 1
    remaining = [c for c in Deck.GetFullDeck() if c not in dead_cards]
    cards_to_deal = 5 - len(board)
    wins = ties = losses = 0
    hero_classes = Counter()

    for _ in range(simulations):
        random.shuffle(remaining)
        idx = 0
        sim_board = board + remaining[idx:idx+cards_to_deal]
        idx += cards_to_deal
        v_hands = []
        if villain_hand:
            v_hands.append(villain_hand)
        else:
            for _ in range(num_villains):
                v_hands.append(remaining[idx:idx+2])
                idx += 2
        h_score = evaluator.evaluate(sim_board, hero_hand)
        h_class = evaluator.get_rank_class(h_score)
        hero_classes[evaluator.class_to_string(h_class)] += 1
        best_v = min(evaluator.evaluate(sim_board, vh) for vh in v_hands)
        if h_score < best_v:
            wins += 1
        elif h_score == best_v:
            ties += 1
        else:
            losses += 1

    total = wins + ties + losses
    eq = (wins + ties * 0.5) / total
    return {
        "equity": round(eq * 100, 2),
        "win_pct": round(wins / total * 100, 2),
        "tie_pct": round(ties / total * 100, 2),
        "loss_pct": round(losses / total * 100, 2),
        "simulations": total,
        "hand_distribution": dict(hero_classes.most_common()),
    }


def svg_gauge(value, label, color, size=140):
    """Generate an SVG semicircular gauge — matches the JSX Gauge component."""
    pct = max(0, min(100, value))
    r = size / 2 - 12
    circ = 3.14159 * r
    offset = circ * (1 - pct / 100)
    cy = size / 2 + 8
    return f"""
    <div style="display:flex;flex-direction:column;align-items:center;gap:4px;">
      <svg width="{size}" height="{int(size/2)+20}" viewBox="0 0 {size} {int(size/2)+20}">
        <path d="M 12,{cy} A {r},{r} 0 0 1 {size-12},{cy}"
          fill="none" stroke="rgba(255,255,255,0.06)" stroke-width="9" stroke-linecap="round"/>
        <path d="M 12,{cy} A {r},{r} 0 0 1 {size-12},{cy}"
          fill="none" stroke="{color}" stroke-width="9" stroke-linecap="round"
          stroke-dasharray="{circ}" stroke-dashoffset="{offset}"/>
        <text x="{size/2}" y="{cy - 8}" text-anchor="middle" fill="#fff"
          font-size="24" font-weight="800" font-family="'JetBrains Mono',monospace">{pct:.1f}%</text>
      </svg>
      <span style="font-size:11px;color:rgba(255,255,255,0.45);text-transform:uppercase;letter-spacing:1.5px;font-weight:600;">{label}</span>
    </div>
    """


def mini_bar_chart_html(data, max_val):
    """Generate HTML mini bar chart — matches the JSX MiniBar component."""
    if max_val == 0:
        return ""
    rows = ""
    for label, val in data:
        pct = val / max_val * 100
        rows += f"""
        <div class="mini-bar-row">
            <span class="mini-bar-label">{label}</span>
            <div class="mini-bar-track"><div class="mini-bar-fill" style="width:{pct:.1f}%"></div></div>
            <span class="mini-bar-pct">{pct:.0f}%</span>
        </div>"""
    return f'<div>{rows}</div>'


def preflop_grid_html():
    """Generate the 13×13 preflop heatmap grid — matches the JSX PreflopGrid."""
    ranks_str = "AKQJT98765432"
    lookup = {}
    for h, eq, rk in RANKS_DATA:
        lookup[h] = (eq, rk)

    def get_color(eq):
        if eq >= 66: return "#27ae60"
        if eq >= 55: return "#2ecc71"
        if eq >= 50: return "#f39c12"
        if eq >= 45: return "#e67e22"
        return "#c0392b"

    cells = ""
    for i, r1 in enumerate(ranks_str):
        for j, r2 in enumerate(ranks_str):
            if i < j:
                key = r1 + r2 + "s"
            elif i > j:
                key = r2 + r1 + "o"
            else:
                key = r1 + r2
            info = lookup.get(key, (50, 0))
            bg = get_color(info[0])
            cells += f'<div class="pf-cell" style="background:{bg};opacity:0.85;" title="{key}: {info[0]}% (#{info[1]})">{key}</div>'

    legend_items = ""
    for lbl, clr in [('> 66%','#27ae60'),('55-66%','#2ecc71'),('50-55%','#f39c12'),('45-50%','#e67e22'),('< 45%','#c0392b')]:
        legend_items += f'<div style="display:flex;align-items:center;gap:4px;"><div style="width:10px;height:10px;border-radius:2px;background:{clr};"></div><span style="font-size:10px;color:rgba(255,255,255,0.5);">{lbl}</span></div>'

    return f"""
    <div class="surface surface-14">
        <div class="surface-label">169 STARTING HANDS — PREFLOP EQUITY VS 1 VILLAIN (3,000 SIMS EACH)</div>
        <div style="display:grid;grid-template-columns:repeat(13,1fr);gap:2px;">
            {cells}
        </div>
        <div style="display:flex;gap:12px;margin-top:12px;justify-content:center;flex-wrap:wrap;">
            {legend_items}
        </div>
    </div>
    """


def card_picker_component(key_prefix):
    """Interactive card picker using Streamlit columns — matches the JSX card grid."""
    if f"{key_prefix}_hero" not in st.session_state:
        st.session_state[f"{key_prefix}_hero"] = []
    if f"{key_prefix}_board" not in st.session_state:
        st.session_state[f"{key_prefix}_board"] = []
    if f"{key_prefix}_mode" not in st.session_state:
        st.session_state[f"{key_prefix}_mode"] = "hero"

    hero_cards = st.session_state[f"{key_prefix}_hero"]
    board_cards = st.session_state[f"{key_prefix}_board"]
    mode = st.session_state[f"{key_prefix}_mode"]
    all_used = set(hero_cards + board_cards)

    # Mode toggle
    c1, c2, c3 = st.columns([1, 1, 0.5])
    with c1:
        if st.button(f"♠ HERO HAND ({len(hero_cards)}/2)", key=f"{key_prefix}_hero_btn",
                      type="primary" if mode == "hero" else "secondary", use_container_width=True):
            st.session_state[f"{key_prefix}_mode"] = "hero"
            st.rerun()
    with c2:
        if st.button(f"♦ BOARD ({len(board_cards)}/5)", key=f"{key_prefix}_board_btn",
                      type="primary" if mode == "board" else "secondary", use_container_width=True):
            st.session_state[f"{key_prefix}_mode"] = "board"
            st.rerun()
    with c3:
        if st.button("CLEAR", key=f"{key_prefix}_clear", type="secondary", use_container_width=True):
            st.session_state[f"{key_prefix}_hero"] = []
            st.session_state[f"{key_prefix}_board"] = []
            st.rerun()

    # Card grid — one row per suit
    for suit in SUIT_LIST:
        cols = st.columns(13)
        for idx, rank in enumerate(RANKS):
            card_id = rank + suit
            is_hero = card_id in hero_cards
            is_board = card_id in board_cards
            is_used = card_id in all_used
            symbol = SUITS_MAP[suit]
            display = f"{rank}{symbol}"

            with cols[idx]:
                disabled = False
                if mode == "hero" and is_board:
                    disabled = True
                if mode == "board" and is_hero:
                    disabled = True
                if mode == "hero" and len(hero_cards) >= 2 and not is_hero:
                    disabled = True
                if mode == "board" and len(board_cards) >= 5 and not is_board:
                    disabled = True

                btn_type = "primary" if is_used else "secondary"
                if st.button(display, key=f"{key_prefix}_{card_id}", disabled=disabled,
                             type=btn_type, use_container_width=True):
                    if mode == "hero":
                        if is_hero:
                            st.session_state[f"{key_prefix}_hero"].remove(card_id)
                        elif len(hero_cards) < 2:
                            st.session_state[f"{key_prefix}_hero"].append(card_id)
                    else:
                        if is_board:
                            st.session_state[f"{key_prefix}_board"].remove(card_id)
                        elif len(board_cards) < 5:
                            st.session_state[f"{key_prefix}_board"].append(card_id)
                    st.rerun()

    # Show selected cards
    hero_html = "".join(card_html(c[0], c[1]) for c in hero_cards) if hero_cards else '<span style="color:rgba(255,255,255,0.2);font-size:13px;">Select 2 cards</span>'
    board_html = "".join(card_html(c[0], c[1]) for c in board_cards) if board_cards else '<span style="color:rgba(255,255,255,0.2);font-size:13px;">Optional (flop/turn/river)</span>'

    col_h, col_b = st.columns([1, 2])
    with col_h:
        st.markdown(f"""
        <div class="surface">
            <div class="surface-label">YOUR HAND</div>
            <div style="display:flex;gap:6px;min-height:70px;align-items:center;">{hero_html}</div>
        </div>
        """, unsafe_allow_html=True)
    with col_b:
        st.markdown(f"""
        <div class="surface">
            <div class="surface-label">COMMUNITY CARDS</div>
            <div style="display:flex;gap:6px;min-height:70px;align-items:center;">{board_html}</div>
        </div>
        """, unsafe_allow_html=True)

    return hero_cards, board_cards


# ─────────────────────────────────────────────────────────────
# HEADER
# ─────────────────────────────────────────────────────────────
st.markdown("""
<div style="text-align:center;padding:8px 0 24px;">
    <div style="display:flex;align-items:center;justify-content:center;gap:10px;margin-bottom:6px;">
        <span style="font-size:28px;">♠</span>
        <h1 style="margin:0;font-size:24px;font-weight:800;
            background:linear-gradient(135deg,#e8b923,#f39c12);
            -webkit-background-clip:text;-webkit-text-fill-color:transparent;">
            POKER ANALYTICS ENGINE
        </h1>
        <span style="font-size:28px;">♦</span>
    </div>
    <p style="margin:0;font-size:11px;color:rgba(255,255,255,0.3) !important;letter-spacing:3px;text-transform:uppercase;">
        Monte Carlo Simulation · Equity · Expected Value · Built with Treys
    </p>
</div>
""", unsafe_allow_html=True)


# ─────────────────────────────────────────────────────────────
# TABS
# ─────────────────────────────────────────────────────────────
tab1, tab2, tab3 = st.tabs(["♠ EQUITY CALC", "♦ PREFLOP GRID", "♣ EV THEORY"])


# ═════════════════════════════════════════════════════════════
# TAB 1: EQUITY CALCULATOR
# ═════════════════════════════════════════════════════════════
with tab1:
    hero_cards, board_cards = card_picker_component("eq")

    # Controls
    cc1, cc2, cc3, cc4 = st.columns(4)
    with cc1:
        num_villains = st.number_input("VILLAINS", 1, 8, 1, key="eq_villains")
    with cc2:
        pot_size = st.number_input("POT SIZE", 10, 100000, 100, step=50, key="eq_pot")
    with cc3:
        bet_to_call = st.number_input("BET TO CALL", 1, 50000, 50, step=25, key="eq_bet")
    with cc4:
        simulations = st.selectbox("SIMULATIONS", [1000, 5000, 10000, 20000], index=1, key="eq_sims")

    run_col, _ = st.columns([1, 2])
    with run_col:
        run_btn = st.button("▶  RUN MONTE CARLO", type="primary", use_container_width=True,
                            disabled=len(hero_cards) != 2, key="eq_run")

    if run_btn and len(hero_cards) == 2:
        try:
            hero = [parse_card(c) for c in hero_cards]
            board = [parse_card(c) for c in board_cards] if board_cards else []

            all_c = hero + board
            if len(all_c) != len(set(all_c)):
                st.error("Duplicate cards detected!")
                st.stop()
            if board and len(board) < 3:
                st.error("Board must have 3, 4, or 5 cards.")
                st.stop()

            with st.spinner(f"Running {simulations:,} simulations..."):
                t0 = time.time()
                result = monte_carlo_equity(hero, board=board, num_villains=num_villains, simulations=simulations)
                elapsed = time.time() - t0

            equity_frac = result["equity"] / 100
            total_pot = pot_size + bet_to_call
            ev_call = equity_frac * total_pot - (1 - equity_frac) * bet_to_call
            pot_odds = bet_to_call / total_pot * 100
            is_call = ev_call > 0

            # ── Gauges row ──
            st.markdown(f"""
            <div class="surface" style="display:flex;justify-content:center;gap:32px;padding:24px 16px;flex-wrap:wrap;">
                {svg_gauge(result['equity'], 'Equity', '#27ae60')}
                {svg_gauge(result['win_pct'], 'Win Rate', '#2980b9')}
                {svg_gauge(pot_odds, 'Pot Odds', '#e8b923')}
            </div>
            """, unsafe_allow_html=True)

            # ── Decision banner ──
            css = "positive" if is_call else "negative"
            clr = "#27ae60" if is_call else "#c0392b"
            verdict = "CALL ✓" if is_call else "FOLD ✗"
            st.markdown(f"""
            <div class="decision-box {css}">
                <div class="label">DECISION</div>
                <div class="verdict" style="color:{clr};">{verdict}</div>
                <div class="detail">EV = ${ev_call:.2f} per call &nbsp;|&nbsp; {simulations:,} sims in {elapsed:.2f}s</div>
            </div>
            """, unsafe_allow_html=True)

            # ── Metric cards ──
            m1, m2, m3, m4 = st.columns(4)
            for col, lbl, val in [(m1,"WIN %",f"{result['win_pct']}%"),(m2,"TIE %",f"{result['tie_pct']}%"),
                                   (m3,"LOSS %",f"{result['loss_pct']}%"),(m4,"EV/CALL",f"${ev_call:.2f}")]:
                with col:
                    st.markdown(f'<div class="metric-card"><div class="val">{val}</div><div class="lbl">{lbl}</div></div>', unsafe_allow_html=True)

            # ── Hand distribution ──
            dist_data = [(hc, result["hand_distribution"].get(hc, 0)) for hc in HAND_CLASSES]
            dist_data = [(h, v) for h, v in dist_data if v > 0]
            max_v = max(v for _, v in dist_data) if dist_data else 1

            st.markdown(f"""
            <div class="surface" style="margin-top:16px;">
                <div class="surface-label">HAND DISTRIBUTION</div>
                {mini_bar_chart_html(dist_data, max_v)}
            </div>
            """, unsafe_allow_html=True)

        except Exception as e:
            st.error(f"Error: {e}")

    elif len(hero_cards) != 2:
        st.info("Select your 2 hole cards above, then press **RUN MONTE CARLO**.")


# ═════════════════════════════════════════════════════════════
# TAB 2: PREFLOP GRID
# ═════════════════════════════════════════════════════════════
with tab2:
    st.markdown(preflop_grid_html(), unsafe_allow_html=True)

    # Detail lookup
    st.markdown("")
    lookup_col1, lookup_col2 = st.columns([1, 2])
    with lookup_col1:
        hand_input = st.text_input("LOOK UP A HAND", placeholder="e.g. AKs, QQ, T9o", key="pf_lookup")

    if hand_input:
        hand_input = hand_input.strip()
        lookup_dict = {h: (eq, rk) for h, eq, rk in RANKS_DATA}
        if hand_input in lookup_dict:
            eq, rk = lookup_dict[hand_input]
            st.markdown(f"""
            <div class="surface" style="text-align:center;border-color:rgba(232,185,35,0.2);">
                <div style="font-size:28px;font-weight:800;font-family:'JetBrains Mono',monospace;color:#e8b923;">{hand_input}</div>
                <div style="font-size:14px;color:rgba(255,255,255,0.7);margin-top:8px;">
                    Equity: <strong>{eq}%</strong> &nbsp;·&nbsp; Rank: <strong>#{rk}</strong> / 169
                </div>
                <div style="margin-top:10px;height:6px;border-radius:3px;background:rgba(255,255,255,0.06);overflow:hidden;">
                    <div style="height:100%;width:{eq}%;border-radius:3px;background:linear-gradient(90deg,#c0392b,#f39c12,#27ae60);"></div>
                </div>
            </div>
            """, unsafe_allow_html=True)
        else:
            st.warning(f"Hand `{hand_input}` not found. Use format like `AKs`, `QQ`, `T9o`.")

    # Top / Bottom hands
    t_col, b_col = st.columns(2)
    with t_col:
        top_html = '<div class="surface" style="border-color:rgba(39,174,96,0.15);background:rgba(39,174,96,0.03);"><div class="surface-label" style="color:#27ae60;">TOP 10 HANDS</div>'
        for h, eq, rk in RANKS_DATA[:10]:
            top_html += f'<div class="rank-row"><span style="color:#27ae60;font-weight:700;">#{rk} {h}</span><span style="color:rgba(255,255,255,0.5);">{eq}%</span></div>'
        top_html += '</div>'
        st.markdown(top_html, unsafe_allow_html=True)

    with b_col:
        bot_html = '<div class="surface" style="border-color:rgba(192,57,43,0.15);background:rgba(192,57,43,0.03);"><div class="surface-label" style="color:#c0392b;">BOTTOM 10 HANDS</div>'
        for h, eq, rk in RANKS_DATA[-10:]:
            bot_html += f'<div class="rank-row"><span style="color:#c0392b;font-weight:700;">#{rk} {h}</span><span style="color:rgba(255,255,255,0.5);">{eq}%</span></div>'
        bot_html += '</div>'
        st.markdown(bot_html, unsafe_allow_html=True)


# ═════════════════════════════════════════════════════════════
# TAB 3: EV THEORY
# ═════════════════════════════════════════════════════════════
with tab3:
    # Theory explanation
    st.markdown("""
    <div class="surface surface-14">
        <h3 style="margin:0 0 12px;font-size:16px;color:#e8b923 !important;">Expected Value Theory</h3>
        <div style="font-size:13px;line-height:1.7;color:rgba(255,255,255,0.65);">
            <p style="margin:0 0 12px;"><strong style="color:#e0e0e0;">EV(call)</strong> = (Equity × Pot after call) − ((1 − Equity) × Bet to call)</p>
            <p style="margin:0 0 12px;">A positive EV means calling is profitable in the long run. This is the foundation of GTO (Game Theory Optimal) poker.</p>
            <p style="margin:0;"><strong style="color:#e0e0e0;">Pot Odds</strong> = Bet to call ÷ (Pot + Bet to call). If your equity exceeds pot odds, calling is +EV.</p>
        </div>
    </div>
    """, unsafe_allow_html=True)

    # Interactive EV Explorer
    st.markdown('<div class="surface-label" style="margin-bottom:4px;margin-top:8px;">INTERACTIVE EV EXPLORER</div>', unsafe_allow_html=True)

    ev_equity = st.slider("Equity (%)", 0, 100, 55, key="ev_eq")

    ev_c1, ev_c2 = st.columns(2)
    with ev_c1:
        ev_pot = st.number_input("POT SIZE", 10, 10000, 200, step=10, key="ev_pot")
    with ev_c2:
        ev_bet = st.number_input("BET TO CALL", 1, 5000, 100, step=5, key="ev_bet")

    ev_val = (ev_equity / 100) * (ev_pot + ev_bet) - (1 - ev_equity / 100) * ev_bet
    ev_po = ev_bet / (ev_pot + ev_bet) * 100
    ev_positive = ev_val > 0

    css_class = "positive" if ev_positive else "negative"
    clr = "#27ae60" if ev_positive else "#c0392b"
    st.markdown(f"""
    <div class="decision-box {css_class}">
        <div class="verdict" style="color:{clr};font-size:24px;">EV = ${ev_val:.2f}</div>
        <div class="detail">Pot Odds: {ev_po:.1f}% · Equity needed: {ev_po:.1f}% · You have: {ev_equity}%</div>
    </div>
    """, unsafe_allow_html=True)

    # EV vs Equity curve
    equities = np.arange(0, 101, 1)
    evs = [(e / 100) * (ev_pot + ev_bet) - (1 - e / 100) * ev_bet for e in equities]
    breakeven = ev_bet / (ev_pot + ev_bet) * 100

    fig_ev = go.Figure()
    fig_ev.add_trace(go.Scatter(
        x=equities, y=evs, mode="lines",
        line=dict(color="#e8b923", width=3), name="EV(call)",
        fill="tozeroy", fillcolor="rgba(232,185,35,0.08)",
    ))
    fig_ev.add_hline(y=0, line_dash="dash", line_color="rgba(255,255,255,0.15)")
    fig_ev.add_vline(x=breakeven, line_dash="dash", line_color="#e74c3c",
                     annotation_text=f"Breakeven: {breakeven:.1f}%",
                     annotation_font=dict(color="#e74c3c", size=11))
    fig_ev.add_trace(go.Scatter(
        x=[ev_equity], y=[ev_val], mode="markers",
        marker=dict(size=14, color=clr, symbol="circle", line=dict(width=2, color="white")),
        name="Your Position",
    ))
    fig_ev.update_layout(
        height=350, paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color="rgba(255,255,255,0.5)", family="JetBrains Mono", size=11),
        xaxis=dict(title="Equity (%)", gridcolor="rgba(255,255,255,0.04)"),
        yaxis=dict(title="Expected Value ($)", gridcolor="rgba(255,255,255,0.04)"),
        margin=dict(l=60, r=20, t=20, b=40), showlegend=False,
    )
    st.plotly_chart(fig_ev, use_container_width=True)

    # Concept cards
    concepts = [
        ("Monte Carlo Method", "Simulates thousands of random game outcomes to estimate probabilities. More simulations = higher accuracy, following the law of large numbers."),
        ("Equity", "Your probability of winning the pot. Calculated by simulating all possible remaining cards and counting wins."),
        ("Outs & Rule of 2/4", "Outs are cards that improve your hand. Multiply outs × 2 (turn or river) or × 4 (flop to river) for rough equity %."),
        ("Combinatorics", "C(52,5) = 2,598,960 possible 5-card hands. The treys library uses prime factorization for O(1) hand ranking."),
    ]
    cc1, cc2 = st.columns(2)
    for i, (title, desc) in enumerate(concepts):
        with (cc1 if i % 2 == 0 else cc2):
            st.markdown(f'<div class="concept-card"><div class="title">{title}</div><div class="desc">{desc}</div></div>', unsafe_allow_html=True)
            st.markdown("")


# ─────────────────────────────────────────────────────────────
# FOOTER
# ─────────────────────────────────────────────────────────────
st.markdown('<div class="footer">BUILT WITH TREYS · MONTE CARLO SIMULATION · PYTHON + STREAMLIT</div>', unsafe_allow_html=True)