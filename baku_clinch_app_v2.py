
# baku_clinch_app_v2.py
# Streamlit app to check if McLaren clinches after Baku
# Input: finishing positions ONLY for McLaren, Ferrari, Mercedes, Red Bull (two cars each).
# Other teams' positions are ignored (they just consume the remaining points).

import streamlit as st
import pandas as pd

st.set_page_config(page_title="F1 Constructors Clinch – Baku (4 Teams Only)", page_icon="🏁", layout="wide")

st.title("🏁 Baku What‑If: Clinch Checker (4 Teams Only)")
st.caption("Assign only the finishing positions for McLaren, Ferrari, Mercedes, and Red Bull. Race points only (no FL).")

# ------------------------------
# Constants
# ------------------------------
TITLE_TEAMS = ["McLaren", "Ferrari", "Mercedes", "Red Bull"]

CURRENT_POINTS = {
    "McLaren": 617,
    "Ferrari": 280,
    "Mercedes": 260,
    "Red Bull": 239,
    # Other teams omitted intentionally
}

# Standard race points (no FL) -> sums to 101 across top 10
POINTS_TABLE = {1:25, 2:18, 3:15, 4:12, 5:10, 6:8, 7:6, 8:4, 9:2, 10:1}

# Remaining schedule AFTER Baku (no FL), as provided
REMAINING_ROUNDS = [
    ("Singapore", 43),
    ("Austin (Sprint)", 58),
    ("Mexico City", 43),
    ("Brazil (Sprint)", 58),
    ("Las Vegas", 43),
    ("Qatar (Sprint)", 58),
    ("Abu Dhabi", 43),
]
REMAINING_MAX_PER_TEAM = sum(x[1] for x in REMAINING_ROUNDS)  # 346

# ------------------------------
# Sidebar explainer
# ------------------------------
with st.sidebar:
    st.header("Method")
    st.markdown(
        """
        - Input **only** the finishing positions for the 4 contenders (two cars each).  
        - Points are awarded via the standard F1 race scale (no FL).  
        - We add Baku points to current totals and apply the **strict** clinch rule:  
          **McLaren_after_Baku > (max rival_after_Baku + 346)**.  
          (No tie-breakers modeled, so ties do **not** clinch.)
        - Empty or out-of-range inputs count as **no points** for that car.
        """
    )
    st.markdown("---")
    st.write("**Remaining schedule (no FL):**")
    st.dataframe(pd.DataFrame(REMAINING_ROUNDS, columns=["Round", "Team Max"]), use_container_width=True, hide_index=True)
    st.metric("Remaining Max Per Team", REMAINING_MAX_PER_TEAM)

# ------------------------------
# Input grid
# ------------------------------
st.subheader("Input: Baku Finishing Positions for Title Contenders")

def pos_input(label_key: str):
    """Helper: numeric input for position 1..20 (or blank)."""
    return st.text_input(label_key, value="", placeholder="e.g., 1 ... 20", key=label_key)

cols = st.columns(4)
inputs = {}

with cols[0]:
    st.markdown("### McLaren")
    inputs["McLaren_1"] = pos_input("McLaren Car 1")
    inputs["McLaren_2"] = pos_input("McLaren Car 2")

with cols[1]:
    st.markdown("### Ferrari")
    inputs["Ferrari_1"] = pos_input("Ferrari Car 1")
    inputs["Ferrari_2"] = pos_input("Ferrari Car 2")

with cols[2]:
    st.markdown("### Mercedes")
    inputs["Mercedes_1"] = pos_input("Mercedes Car 1")
    inputs["Mercedes_2"] = pos_input("Mercedes Car 2")

with cols[3]:
    st.markdown("### Red Bull")
    inputs["Red Bull_1"] = pos_input("Red Bull Car 1")
    inputs["Red Bull_2"] = pos_input("Red Bull Car 2")

def parse_pos(s: str):
    s = (s or "").strip().upper()
    if not s:
        return None
    # allow formats like "P5" or "5"
    if s.startswith("P"):
        s = s[1:]
    try:
        v = int(s)
    except Exception:
        return None
    return v if 1 <= v <= 20 else None

# Parse & validate uniqueness among the 8 positions
parsed_positions = {k: parse_pos(v) for k, v in inputs.items()}
non_null_positions = [p for p in parsed_positions.values() if p is not None]

errors = []
# Uniqueness: no duplicate positions among these 8 entries
dups = {}
for k, v in parsed_positions.items():
    if v is None:
        continue
    dups.setdefault(v, []).append(k)
dup_list = [pos for pos, who in dups.items() if len(who) > 1]
if dup_list:
    errors.append(f"Duplicate positions detected among the 8 cars: {', '.join('P'+str(p) for p in dup_list)}")

if errors:
    st.warning("⚠️ Please fix the issues below:")
    for e in errors:
        st.write("-", e)

compute = st.button("🔢 Compute Clinch Status", disabled=bool(errors), type="primary")

def team_points_from_inputs(team_prefix: str) -> int:
    p1 = parsed_positions.get(f"{team_prefix}_1")
    p2 = parsed_positions.get(f"{team_prefix}_2")
    pts = 0
    if p1 is not None:
        pts += POINTS_TABLE.get(p1, 0)
    if p2 is not None:
        pts += POINTS_TABLE.get(p2, 0)
    return pts

def standings_after_baku(baku_pts_4: dict) -> dict:
    return {t: CURRENT_POINTS[t] + baku_pts_4.get(t, 0) for t in TITLE_TEAMS}

def clinch_analysis(stand_after: dict) -> dict:
    mcl = stand_after["McLaren"]
    rivals = {t: pts for t, pts in stand_after.items() if t != "McLaren"}
    rival_caps = {t: pts + REMAINING_MAX_PER_TEAM for t, pts in rivals.items()}
    top_rival_team, top_rival_cap = max(rival_caps.items(), key=lambda kv: kv[1])

    clinched = mcl > top_rival_cap
    shortfall = 0 if clinched else (top_rival_cap - mcl + 1)
    alive = sorted([t for t, cap in rival_caps.items() if mcl <= cap], key=lambda t: rival_caps[t], reverse=True)
    eliminated = sorted([t for t, cap in rival_caps.items() if mcl > cap], key=lambda t: rival_caps[t], reverse=True)
    return {
        "clinched": clinched,
        "mclaren_after_baku": mcl,
        "top_rival_team": top_rival_team,
        "top_rival_cap": top_rival_cap,
        "shortfall_to_clinch_now": shortfall,
        "alive_teams": alive,
        "eliminated_teams": eliminated,
    }

if compute and not errors:
    baku_pts_4 = {
        t: team_points_from_inputs(t) for t in TITLE_TEAMS
    }
    stand_after = standings_after_baku(baku_pts_4)
    analysis = clinch_analysis(stand_after)

    # Outcome
    st.subheader("Outcome")
    if analysis["clinched"]:
        st.success(
            f"✅ **McLaren CLINCHED** after Baku.\n\n"
            f"McLaren: **{analysis['mclaren_after_baku']} pts** | "
            f"Max possible for {analysis['top_rival_team']} after season: **{analysis['top_rival_cap']} pts**\n\n"
            "Even if the strongest rival swept every remaining point (346), they cannot overtake."
        )
    else:
        st.info(
            f"❌ **Not clinched** after Baku.\n\n"
            f"McLaren: **{analysis['mclaren_after_baku']} pts** | "
            f"Top rival cap: **{analysis['top_rival_cap']} pts** "
            f"({analysis['top_rival_team']})\n\n"
            f"➡️ Shortfall to clinch **now**: **{analysis['shortfall_to_clinch_now']} pts**."
        )
        if analysis["alive_teams"]:
            st.write("**Still alive mathematically:** " + ", ".join(analysis["alive_teams"]))
        if analysis["eliminated_teams"]:
            st.write("**Eliminated after Baku:** " + ", ".join(analysis["eliminated_teams"]))

    # Tables
    st.markdown("---")
    st.subheader("Baku Points (4 Teams)")
    baku_df = pd.DataFrame(
        [{"Team": t, "Baku Points": baku_pts_4[t]} for t in TITLE_TEAMS]
    ).sort_values(["Baku Points", "Team"], ascending=[False, True]).reset_index(drop=True)
    st.dataframe(baku_df, use_container_width=True)

    st.subheader("Standings After Baku (4 Teams)")
    stand_df = pd.DataFrame(
        [{"Team": t, "Points After Baku": stand_after[t]} for t in TITLE_TEAMS]
    ).sort_values(["Points After Baku", "Team"], ascending=[False, True]).reset_index(drop=True)
    stand_df.index = stand_df.index + 1
    st.dataframe(stand_df, use_container_width=True)

    # Check for plausibility note
    entered_positions_count = sum(1 for v in parsed_positions.values() if v is not None)
    if entered_positions_count == 0:
        st.caption("No positions entered. All four teams score 0 for Baku in this scenario.")
    elif any(p is not None and p > 10 for p in parsed_positions.values()):
        st.caption("Positions beyond P10 score 0 points under standard rules (no FL).")

else:
    st.info("Enter distinct P1–P20 values for up to 8 cars (two per team). Leave blank for cars you don't want to place.")
