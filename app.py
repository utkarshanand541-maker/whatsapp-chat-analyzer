import streamlit as st
import preprocessor, helper
import matplotlib.pyplot as plt
import matplotlib
import seaborn as sns

# ─── Page Config ───────────────────────────────────────────────
st.set_page_config(
    page_title="WhatsApp Chat Analyzer",
    page_icon="💬",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─── Inject Global CSS via st.html (reliable rendering) ────────
st.html("""
<style>
/* ── Google Fonts ────────────────────────────────── */
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800;900&display=swap');

/* ── CSS Variables ───────────────────────────────── */
:root {
    --wa-green: #25D366;
    --wa-green-dark: #128C7E;
    --wa-teal: #075E54;
    --accent-glow: rgba(37, 211, 102, 0.3);
    --bg-dark: #0a0f1a;
    --bg-card: rgba(255, 255, 255, 0.04);
    --bg-card-hover: rgba(255, 255, 255, 0.08);
    --text-primary: #e8eaed;
    --text-secondary: #9aa0a6;
    --border-subtle: rgba(255, 255, 255, 0.06);
    --gradient-1: linear-gradient(135deg, #25D366 0%, #128C7E 50%, #075E54 100%);
}

/* ── Global ──────────────────────────────────────── */
.stApp {
    font-family: 'Inter', sans-serif !important;
}

#MainMenu {visibility: hidden;}
footer {visibility: hidden;}

/* ── Sidebar Styling ─────────────────────────────── */
section[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #0d1117 0%, #111827 100%) !important;
    border-right: 1px solid rgba(255,255,255,0.05) !important;
}

/* ── Override Streamlit defaults ─────────────────── */
.stSelectbox label, .stFileUploader label {
    font-family: 'Inter', sans-serif !important;
    font-weight: 500 !important;
}

div[data-testid="stMetric"] {
    background: var(--bg-card);
    border: 1px solid var(--border-subtle);
    border-radius: 16px;
    padding: 1rem;
}
</style>
""")


# ─── Matplotlib Dark Theme ─────────────────────────────────────
matplotlib.rcParams.update({
    'figure.facecolor': '#0a0f1a',
    'axes.facecolor': '#111827',
    'axes.edgecolor': '#1f2937',
    'axes.labelcolor': '#9aa0a6',
    'text.color': '#e8eaed',
    'xtick.color': '#9aa0a6',
    'ytick.color': '#9aa0a6',
    'grid.color': '#1f2937',
    'grid.alpha': 0.5,
    'axes.grid': True,
    'font.family': 'sans-serif',
})

# WhatsApp-inspired color palette for charts
CHART_COLORS = {
    'primary': '#25D366',
    'secondary': '#128C7E',
    'accent1': '#34B7F1',
    'accent2': '#00A884',
    'accent3': '#8696a0',
    'accent4': '#667781',
    'warm1': '#FFA726',
    'warm2': '#EF5350',
    'gradient': ['#25D366', '#128C7E', '#34B7F1', '#00A884', '#075E54',
                 '#FFA726', '#AB47BC', '#EF5350'],
}


# ─── Sidebar ───────────────────────────────────────────────────
with st.sidebar:
    st.html("""
    <div style="text-align:center; padding: 1rem 0 0.5rem;">
        <div style="font-size: 2.5rem; margin-bottom: 0.5rem;">💬</div>
        <div style="font-size: 1.2rem; font-weight: 700; letter-spacing: -0.02em;
                    background: linear-gradient(135deg, #25D366, #128C7E);
                    -webkit-background-clip: text; -webkit-text-fill-color: transparent;
                    background-clip: text;">WhatsApp Chat Analyzer</div>
        <div style="font-size: 0.75rem; color: #9aa0a6; margin-top: 0.25rem;">
            Decode your conversations</div>
    </div>
    <div style="height: 1px; background: linear-gradient(90deg, transparent,
                rgba(37,211,102,0.3), transparent); margin: 1rem 0;"></div>
    """)

    uploaded_file = st.file_uploader("📂  Upload chat export (.txt)", type=["txt"])

    if uploaded_file:
        st.html("""
        <div style="background: rgba(37,211,102,0.08); border: 1px solid rgba(37,211,102,0.15);
                    border-radius: 10px; padding: 0.6rem 0.8rem; margin: 0.5rem 0;
                    font-size: 0.78rem; color: #25D366;">
            ✅  File loaded successfully
        </div>
        """)


# ─── Hero Landing Page ────────────────────────────────────────
if uploaded_file is None:
    st.html("""
    <style>
    @keyframes fadeInUp {
        from { opacity: 0; transform: translateY(40px); }
        to { opacity: 1; transform: translateY(0); }
    }
    @keyframes fadeIn {
        from { opacity: 0; }
        to { opacity: 1; }
    }
    @keyframes scaleIn {
        from { opacity: 0; transform: scale(0.8); }
        to { opacity: 1; transform: scale(1); }
    }
    @keyframes float {
        0%, 100% { transform: translateY(0px) rotate(0deg); }
        25% { transform: translateY(-20px) rotate(5deg); }
        50% { transform: translateY(-10px) rotate(-3deg); }
        75% { transform: translateY(-25px) rotate(3deg); }
    }
    @keyframes pulse-glow {
        0%, 100% { box-shadow: 0 0 20px rgba(37, 211, 102, 0.15); }
        50% { box-shadow: 0 0 40px rgba(37, 211, 102, 0.3); }
    }
    @keyframes gradient-shift {
        0% { background-position: 0% 50%; }
        50% { background-position: 100% 50%; }
        100% { background-position: 0% 50%; }
    }
    @keyframes typing-dot {
        0%, 60%, 100% { transform: translateY(0); opacity: 0.4; }
        30% { transform: translateY(-8px); opacity: 1; }
    }
    @keyframes particle-float-1 {
        0%, 100% { transform: translate(0, 0) scale(1); opacity: 0.3; }
        25% { transform: translate(100px, -150px) scale(1.2); opacity: 0.6; }
        50% { transform: translate(-50px, -250px) scale(0.8); opacity: 0.4; }
        75% { transform: translate(80px, -100px) scale(1.1); opacity: 0.5; }
    }
    @keyframes particle-float-2 {
        0%, 100% { transform: translate(0, 0) scale(1); opacity: 0.2; }
        33% { transform: translate(-120px, -200px) scale(1.3); opacity: 0.5; }
        66% { transform: translate(60px, -300px) scale(0.9); opacity: 0.3; }
    }
    </style>

    <div style="position: relative; min-height: 78vh; display: flex; flex-direction: column;
                align-items: center; justify-content: center; text-align: center;
                padding: 2rem; overflow: hidden;">

        <!-- Floating Particles -->
        <div style="position: absolute; top: 0; left: 0; right: 0; bottom: 0; pointer-events: none; z-index: 0;">
            <div style="position: absolute; width: 6px; height: 6px; border-radius: 50%;
                        background: #25D366; opacity: 0.15; top: 20%; left: 15%;
                        animation: particle-float-1 12s ease-in-out infinite;"></div>
            <div style="position: absolute; width: 4px; height: 4px; border-radius: 50%;
                        background: #25D366; opacity: 0.15; top: 60%; left: 80%;
                        animation: particle-float-2 15s ease-in-out infinite 2s;"></div>
            <div style="position: absolute; width: 8px; height: 8px; border-radius: 50%;
                        background: #25D366; opacity: 0.15; top: 40%; left: 50%;
                        animation: particle-float-1 18s ease-in-out infinite 4s;"></div>
            <div style="position: absolute; width: 3px; height: 3px; border-radius: 50%;
                        background: #128C7E; opacity: 0.15; top: 75%; left: 25%;
                        animation: particle-float-2 10s ease-in-out infinite 1s;"></div>
            <div style="position: absolute; width: 5px; height: 5px; border-radius: 50%;
                        background: #128C7E; opacity: 0.15; top: 30%; left: 70%;
                        animation: particle-float-1 14s ease-in-out infinite 3s;"></div>
            <div style="position: absolute; width: 7px; height: 7px; border-radius: 50%;
                        background: #25D366; opacity: 0.15; top: 85%; left: 60%;
                        animation: particle-float-2 16s ease-in-out infinite 5s;"></div>
        </div>

        <!-- Hero Icon -->
        <div style="font-size: 4.5rem; margin-bottom: 1.5rem; position: relative; z-index: 1;
                    filter: drop-shadow(0 0 30px rgba(37, 211, 102, 0.4));
                    opacity: 0; animation: scaleIn 0.8s cubic-bezier(0.16, 1, 0.3, 1) forwards,
                    float 6s ease-in-out infinite 0.8s;">💬</div>

        <!-- Title -->
        <div style="font-size: 3.5rem; font-weight: 800; letter-spacing: -0.03em; line-height: 1.1;
                    margin-bottom: 0.75rem; position: relative; z-index: 1;
                    background: linear-gradient(135deg, #ffffff 0%, #25D366 40%, #128C7E 70%, #25D366 100%);
                    background-size: 300% 300%;
                    -webkit-background-clip: text; -webkit-text-fill-color: transparent;
                    background-clip: text;
                    opacity: 0;
                    animation: fadeInUp 0.9s cubic-bezier(0.16, 1, 0.3, 1) 0.2s forwards,
                               gradient-shift 8s ease infinite;">
            WhatsApp Chat<br>Analyzer
        </div>

        <!-- Subtitle -->
        <div style="font-size: 1.15rem; color: #9aa0a6; max-width: 520px; margin: 0 auto 2.5rem;
                    line-height: 1.7; font-weight: 400; position: relative; z-index: 1;
                    opacity: 0; animation: fadeInUp 0.9s cubic-bezier(0.16, 1, 0.3, 1) 0.4s forwards;">
            Uncover hidden patterns, discover who texts the most,
            track emoji trends, and visualize your conversation
            dynamics — all from a simple chat export.
        </div>

        <!-- Steps -->
        <div style="display: flex; gap: 1.5rem; justify-content: center; flex-wrap: wrap;
                    margin-bottom: 2rem; position: relative; z-index: 1;">

            <div style="background: rgba(255,255,255,0.04); border: 1px solid rgba(255,255,255,0.06);
                        border-radius: 16px; padding: 1.5rem 1.75rem; width: 200px;
                        backdrop-filter: blur(20px); -webkit-backdrop-filter: blur(20px);
                        transition: all 0.4s cubic-bezier(0.16, 1, 0.3, 1);
                        opacity: 0; animation: fadeInUp 0.7s cubic-bezier(0.16, 1, 0.3, 1) 0.6s forwards;">
                <div style="display: inline-flex; align-items: center; justify-content: center;
                            width: 32px; height: 32px; border-radius: 10px;
                            background: linear-gradient(135deg, #25D366, #128C7E, #075E54);
                            color: white; font-weight: 700; font-size: 0.85rem; margin-bottom: 0.75rem;">1</div>
                <div style="font-size: 0.95rem; font-weight: 600; color: #e8eaed; margin-bottom: 0.35rem;">Export Chat</div>
                <div style="font-size: 0.8rem; color: #9aa0a6; line-height: 1.5;">Open any WhatsApp chat → Tap ⋮ → Export chat → Without media</div>
            </div>

            <div style="background: rgba(255,255,255,0.04); border: 1px solid rgba(255,255,255,0.06);
                        border-radius: 16px; padding: 1.5rem 1.75rem; width: 200px;
                        backdrop-filter: blur(20px); -webkit-backdrop-filter: blur(20px);
                        transition: all 0.4s cubic-bezier(0.16, 1, 0.3, 1);
                        opacity: 0; animation: fadeInUp 0.7s cubic-bezier(0.16, 1, 0.3, 1) 0.75s forwards;">
                <div style="display: inline-flex; align-items: center; justify-content: center;
                            width: 32px; height: 32px; border-radius: 10px;
                            background: linear-gradient(135deg, #25D366, #128C7E, #075E54);
                            color: white; font-weight: 700; font-size: 0.85rem; margin-bottom: 0.75rem;">2</div>
                <div style="font-size: 0.95rem; font-weight: 600; color: #e8eaed; margin-bottom: 0.35rem;">Upload File</div>
                <div style="font-size: 0.8rem; color: #9aa0a6; line-height: 1.5;">Use the sidebar to upload your exported .txt chat file</div>
            </div>

            <div style="background: rgba(255,255,255,0.04); border: 1px solid rgba(255,255,255,0.06);
                        border-radius: 16px; padding: 1.5rem 1.75rem; width: 200px;
                        backdrop-filter: blur(20px); -webkit-backdrop-filter: blur(20px);
                        transition: all 0.4s cubic-bezier(0.16, 1, 0.3, 1);
                        opacity: 0; animation: fadeInUp 0.7s cubic-bezier(0.16, 1, 0.3, 1) 0.9s forwards;">
                <div style="display: inline-flex; align-items: center; justify-content: center;
                            width: 32px; height: 32px; border-radius: 10px;
                            background: linear-gradient(135deg, #25D366, #128C7E, #075E54);
                            color: white; font-weight: 700; font-size: 0.85rem; margin-bottom: 0.75rem;">3</div>
                <div style="font-size: 0.95rem; font-weight: 600; color: #e8eaed; margin-bottom: 0.35rem;">Get Insights</div>
                <div style="font-size: 0.8rem; color: #9aa0a6; line-height: 1.5;">Explore timelines, word clouds, emoji stats &amp; activity maps</div>
            </div>
        </div>

        <!-- CTA Arrow -->
        <div style="opacity: 0; animation: fadeIn 1s ease 1.2s forwards; position: relative; z-index: 1;">
            <div style="display: inline-flex; align-items: center; gap: 0.5rem;
                        color: #25D366; font-weight: 500; font-size: 0.9rem;
                        padding: 0.6rem 1.2rem; border-radius: 12px;
                        background: rgba(37, 211, 102, 0.08);
                        border: 1px solid rgba(37, 211, 102, 0.15);
                        animation: pulse-glow 3s ease-in-out infinite;">
                ← Open sidebar to begin
                <span style="display: inline-flex; gap: 4px; align-items: center; margin-left: 4px;">
                    <span style="width: 5px; height: 5px; border-radius: 50%; background: #25D366;
                                animation: typing-dot 1.4s ease-in-out infinite;"></span>
                    <span style="width: 5px; height: 5px; border-radius: 50%; background: #25D366;
                                animation: typing-dot 1.4s ease-in-out infinite 0.2s;"></span>
                    <span style="width: 5px; height: 5px; border-radius: 50%; background: #25D366;
                                animation: typing-dot 1.4s ease-in-out infinite 0.4s;"></span>
                </span>
            </div>
        </div>
    </div>
    """)

    st.stop()


# ─── Process Data ──────────────────────────────────────────────
bytes_data = uploaded_file.getvalue()
data = bytes_data.decode("utf-8")
df = preprocessor.preprocess(data)

# fetch unique users
user_list = df['user'].unique().tolist()
if 'group_notification' in user_list:
    user_list.remove('group_notification')
user_list.sort()
user_list.insert(0, "Overall")

with st.sidebar:
    selected_user = st.selectbox("👤  Analyze user", user_list)
    show_analysis = st.button("🚀  Show Analysis", use_container_width=True, type="primary")

    st.html("""
    <div style="height: 1px; background: linear-gradient(90deg, transparent,
                rgba(37,211,102,0.15), transparent); margin: 1.5rem 0 1rem;"></div>
    <div style="font-size: 0.7rem; color: #667781; text-align: center;">
        Built with ❤️ using Streamlit
    </div>
    """)


# ─── Analysis Dashboard ───────────────────────────────────────
if show_analysis:

    # ── Top Statistics ─────────────────────────────────────────
    num_messages, words, num_media_messages, num_links = helper.fetch_stats(selected_user, df)

    st.html("""
    <style>
    @keyframes fadeInUp {
        from { opacity: 0; transform: translateY(40px); }
        to { opacity: 1; transform: translateY(0); }
    }
    @keyframes slideInLeft {
        from { opacity: 0; transform: translateX(-60px); }
        to { opacity: 1; transform: translateX(0); }
    }
    @keyframes fadeIn {
        from { opacity: 0; }
        to { opacity: 1; }
    }
    </style>
    <div style="display: flex; align-items: center; gap: 0.75rem; margin: 1rem 0 1.25rem;
                opacity: 0; animation: slideInLeft 0.6s cubic-bezier(0.16, 1, 0.3, 1) forwards;">
        <div style="display: inline-flex; align-items: center; justify-content: center;
                    width: 40px; height: 40px; border-radius: 12px;
                    background: rgba(37, 211, 102, 0.1); font-size: 1.2rem;">📊</div>
        <div style="font-size: 1.5rem; font-weight: 700; letter-spacing: -0.02em;
                    color: #e8eaed;">Overview</div>
    </div>
    """)

    col1, col2, col3, col4 = st.columns(4)
    stats = [
        ("💬", num_messages, "Messages"),
        ("📝", words, "Words"),
        ("📷", num_media_messages, "Media Shared"),
        ("🔗", num_links, "Links Shared"),
    ]
    for col, (icon, value, label) in zip([col1, col2, col3, col4], stats):
        with col:
            st.html(f"""
            <div style="background: rgba(255,255,255,0.04); border: 1px solid rgba(255,255,255,0.06);
                        border-radius: 16px; padding: 1.5rem; text-align: center;
                        backdrop-filter: blur(20px); -webkit-backdrop-filter: blur(20px);
                        opacity: 0; animation: fadeInUp 0.6s cubic-bezier(0.16, 1, 0.3, 1) forwards;">
                <div style="font-size: 1.8rem; margin-bottom: 0.5rem;">{icon}</div>
                <div style="font-size: 2.2rem; font-weight: 800; letter-spacing: -0.03em;
                            background: linear-gradient(135deg, #25D366, #128C7E, #075E54);
                            -webkit-background-clip: text; -webkit-text-fill-color: transparent;
                            background-clip: text; margin-bottom: 0.25rem;">{value:,}</div>
                <div style="font-size: 0.8rem; font-weight: 500; color: #9aa0a6;
                            text-transform: uppercase; letter-spacing: 0.08em;">{label}</div>
            </div>
            """)

    # divider
    st.html('<div style="height: 1px; background: linear-gradient(90deg, transparent, rgba(37,211,102,0.2), transparent); margin: 2rem 0;"></div>')

    # ── Monthly Timeline ───────────────────────────────────────
    st.html("""
    <div style="display: flex; align-items: center; gap: 0.75rem; margin: 1rem 0 1.25rem;
                opacity: 0; animation: slideInLeft 0.6s cubic-bezier(0.16, 1, 0.3, 1) forwards;">
        <div style="display: inline-flex; align-items: center; justify-content: center;
                    width: 40px; height: 40px; border-radius: 12px;
                    background: rgba(37, 211, 102, 0.1); font-size: 1.2rem;">📅</div>
        <div style="font-size: 1.5rem; font-weight: 700; letter-spacing: -0.02em;
                    color: #e8eaed;">Monthly Timeline</div>
    </div>
    """)

    timeline = helper.monthly_timeline(selected_user, df)
    fig, ax = plt.subplots(figsize=(12, 4))
    ax.fill_between(range(len(timeline)), timeline['message'], alpha=0.15, color=CHART_COLORS['primary'])
    ax.plot(timeline['time'], timeline['message'], color=CHART_COLORS['primary'],
            linewidth=2.5, marker='o', markersize=4, markerfacecolor='white',
            markeredgecolor=CHART_COLORS['primary'], markeredgewidth=2)
    ax.set_xlabel('')
    ax.set_ylabel('Messages', fontsize=10)
    plt.xticks(rotation=45, ha='right', fontsize=8)
    plt.tight_layout()
    st.pyplot(fig)

    # ── Daily Timeline ─────────────────────────────────────────
    st.html("""
    <div style="display: flex; align-items: center; gap: 0.75rem; margin: 1.5rem 0 1.25rem;
                opacity: 0; animation: slideInLeft 0.6s cubic-bezier(0.16, 1, 0.3, 1) forwards;">
        <div style="display: inline-flex; align-items: center; justify-content: center;
                    width: 40px; height: 40px; border-radius: 12px;
                    background: rgba(37, 211, 102, 0.1); font-size: 1.2rem;">📆</div>
        <div style="font-size: 1.5rem; font-weight: 700; letter-spacing: -0.02em;
                    color: #e8eaed;">Daily Timeline</div>
    </div>
    """)

    daily_timeline = helper.daily_timeline(selected_user, df)
    fig, ax = plt.subplots(figsize=(12, 4))
    ax.fill_between(range(len(daily_timeline)), daily_timeline['message'],
                    alpha=0.12, color=CHART_COLORS['accent1'])
    ax.plot(daily_timeline['only_date'], daily_timeline['message'],
            color=CHART_COLORS['accent1'], linewidth=1.5)
    ax.set_xlabel('')
    ax.set_ylabel('Messages', fontsize=10)
    plt.xticks(rotation=45, ha='right', fontsize=8)
    plt.tight_layout()
    st.pyplot(fig)

    st.html('<div style="height: 1px; background: linear-gradient(90deg, transparent, rgba(37,211,102,0.2), transparent); margin: 2rem 0;"></div>')

    # ── Activity Map ───────────────────────────────────────────
    st.html("""
    <div style="display: flex; align-items: center; gap: 0.75rem; margin: 1rem 0 1.25rem;
                opacity: 0; animation: slideInLeft 0.6s cubic-bezier(0.16, 1, 0.3, 1) forwards;">
        <div style="display: inline-flex; align-items: center; justify-content: center;
                    width: 40px; height: 40px; border-radius: 12px;
                    background: rgba(37, 211, 102, 0.1); font-size: 1.2rem;">⚡</div>
        <div style="font-size: 1.5rem; font-weight: 700; letter-spacing: -0.02em;
                    color: #e8eaed;">Activity Map</div>
    </div>
    """)

    col1, col2 = st.columns(2)

    with col1:
        st.html('<p style="font-weight:600; color:#e8eaed; margin-bottom:0.5rem;">🗓️ Most Active Day</p>')
        busy_day = helper.week_activity_map(selected_user, df)
        fig, ax = plt.subplots(figsize=(6, 4))
        colors_day = [CHART_COLORS['primary'] if v == busy_day.max() else CHART_COLORS['accent3']
                      for v in busy_day.values]
        ax.bar(busy_day.index, busy_day.values, color=colors_day, edgecolor='none', width=0.6)
        ax.set_xlabel('')
        plt.xticks(rotation=45, ha='right', fontsize=9)
        plt.tight_layout()
        st.pyplot(fig)

    with col2:
        st.html('<p style="font-weight:600; color:#e8eaed; margin-bottom:0.5rem;">📅 Most Active Month</p>')
        busy_month = helper.month_activity_map(selected_user, df)
        fig, ax = plt.subplots(figsize=(6, 4))
        colors_month = [CHART_COLORS['warm1'] if v == busy_month.max() else CHART_COLORS['accent4']
                        for v in busy_month.values]
        ax.bar(busy_month.index, busy_month.values, color=colors_month, edgecolor='none', width=0.6)
        ax.set_xlabel('')
        plt.xticks(rotation=45, ha='right', fontsize=9)
        plt.tight_layout()
        st.pyplot(fig)

    # ── Weekly Activity Heatmap ────────────────────────────────
    st.html("""
    <div style="display: flex; align-items: center; gap: 0.75rem; margin: 1.5rem 0 1.25rem;
                opacity: 0; animation: slideInLeft 0.6s cubic-bezier(0.16, 1, 0.3, 1) forwards;">
        <div style="display: inline-flex; align-items: center; justify-content: center;
                    width: 40px; height: 40px; border-radius: 12px;
                    background: rgba(37, 211, 102, 0.1); font-size: 1.2rem;">🔥</div>
        <div style="font-size: 1.5rem; font-weight: 700; letter-spacing: -0.02em;
                    color: #e8eaed;">Weekly Activity Heatmap</div>
    </div>
    """)

    user_heatmap = helper.activity_heatmap(selected_user, df)
    fig, ax = plt.subplots(figsize=(14, 5))
    cmap = sns.light_palette("#25D366", as_cmap=True)
    sns.heatmap(user_heatmap, ax=ax, cmap=cmap, linewidths=0.5,
                linecolor='#1f2937', cbar_kws={'shrink': 0.6})
    ax.set_xlabel('Time Period', fontsize=10)
    ax.set_ylabel('Day', fontsize=10)
    plt.xticks(fontsize=8)
    plt.yticks(fontsize=9)
    plt.tight_layout()
    st.pyplot(fig)

    st.html('<div style="height: 1px; background: linear-gradient(90deg, transparent, rgba(37,211,102,0.2), transparent); margin: 2rem 0;"></div>')

    # ── Most Busy Users (Group level) ──────────────────────────
    if selected_user == 'Overall':
        st.html("""
        <div style="display: flex; align-items: center; gap: 0.75rem; margin: 1rem 0 1.25rem;
                    opacity: 0; animation: slideInLeft 0.6s cubic-bezier(0.16, 1, 0.3, 1) forwards;">
            <div style="display: inline-flex; align-items: center; justify-content: center;
                        width: 40px; height: 40px; border-radius: 12px;
                        background: rgba(37, 211, 102, 0.1); font-size: 1.2rem;">👥</div>
            <div style="font-size: 1.5rem; font-weight: 700; letter-spacing: -0.02em;
                        color: #e8eaed;">Most Active Users</div>
        </div>
        """)

        x, new_df = helper.most_busy_users(df)
        col1, col2 = st.columns(2)

        with col1:
            fig, ax = plt.subplots(figsize=(6, 5))
            palette = CHART_COLORS['gradient'][:len(x)]
            ax.barh(x.index[::-1], x.values[::-1], color=palette[::-1],
                    edgecolor='none', height=0.6)
            ax.set_xlabel('Messages', fontsize=10)
            plt.tight_layout()
            st.pyplot(fig)

        with col2:
            st.dataframe(new_df, use_container_width=True, hide_index=True)

        st.html('<div style="height: 1px; background: linear-gradient(90deg, transparent, rgba(37,211,102,0.2), transparent); margin: 2rem 0;"></div>')

    # ── Word Cloud ─────────────────────────────────────────────
    st.html("""
    <div style="display: flex; align-items: center; gap: 0.75rem; margin: 1rem 0 1.25rem;
                opacity: 0; animation: slideInLeft 0.6s cubic-bezier(0.16, 1, 0.3, 1) forwards;">
        <div style="display: inline-flex; align-items: center; justify-content: center;
                    width: 40px; height: 40px; border-radius: 12px;
                    background: rgba(37, 211, 102, 0.1); font-size: 1.2rem;">☁️</div>
        <div style="font-size: 1.5rem; font-weight: 700; letter-spacing: -0.02em;
                    color: #e8eaed;">Word Cloud</div>
    </div>
    """)

    df_wc = helper.create_wordcloud(selected_user, df)
    fig, ax = plt.subplots(figsize=(10, 5))
    ax.imshow(df_wc, interpolation='bilinear')
    ax.axis('off')
    plt.tight_layout(pad=0)
    st.pyplot(fig)

    # ── Most Common Words ──────────────────────────────────────
    st.html("""
    <div style="display: flex; align-items: center; gap: 0.75rem; margin: 1.5rem 0 1.25rem;
                opacity: 0; animation: slideInLeft 0.6s cubic-bezier(0.16, 1, 0.3, 1) forwards;">
        <div style="display: inline-flex; align-items: center; justify-content: center;
                    width: 40px; height: 40px; border-radius: 12px;
                    background: rgba(37, 211, 102, 0.1); font-size: 1.2rem;">🔤</div>
        <div style="font-size: 1.5rem; font-weight: 700; letter-spacing: -0.02em;
                    color: #e8eaed;">Most Common Words</div>
    </div>
    """)

    most_common_df = helper.most_common_words(selected_user, df)
    fig, ax = plt.subplots(figsize=(10, 6))
    ax.barh(most_common_df[0][::-1], most_common_df[1][::-1],
            color=CHART_COLORS['secondary'], edgecolor='none', height=0.6)
    ax.set_xlabel('Frequency', fontsize=10)
    plt.tight_layout()
    st.pyplot(fig)

    st.html('<div style="height: 1px; background: linear-gradient(90deg, transparent, rgba(37,211,102,0.2), transparent); margin: 2rem 0;"></div>')

    # ── Emoji Analysis ─────────────────────────────────────────
    st.html("""
    <div style="display: flex; align-items: center; gap: 0.75rem; margin: 1rem 0 1.25rem;
                opacity: 0; animation: slideInLeft 0.6s cubic-bezier(0.16, 1, 0.3, 1) forwards;">
        <div style="display: inline-flex; align-items: center; justify-content: center;
                    width: 40px; height: 40px; border-radius: 12px;
                    background: rgba(37, 211, 102, 0.1); font-size: 1.2rem;">😄</div>
        <div style="font-size: 1.5rem; font-weight: 700; letter-spacing: -0.02em;
                    color: #e8eaed;">Emoji Analysis</div>
    </div>
    """)

    emoji_df = helper.emoji_helper(selected_user, df)

    col1, col2 = st.columns(2)

    with col1:
        if not emoji_df.empty:
            st.dataframe(emoji_df.head(15), use_container_width=True, hide_index=True)
        else:
            st.info("No emojis found in this chat.")

    with col2:
        if not emoji_df.empty:
            fig, ax = plt.subplots(figsize=(6, 6))
            top_emojis = emoji_df.head(5)
            wedge_colors = CHART_COLORS['gradient'][:len(top_emojis)]
            wedges, texts, autotexts = ax.pie(
                top_emojis['Count'],
                labels=top_emojis['Emoji'],
                autopct='%1.1f%%',
                startangle=90,
                colors=wedge_colors,
                wedgeprops={'edgecolor': '#0a0f1a', 'linewidth': 2},
                textprops={'fontsize': 14},
            )
            for t in autotexts:
                t.set_fontsize(10)
                t.set_color('#e8eaed')
            plt.tight_layout()
            st.pyplot(fig)

    # ── Footer ─────────────────────────────────────────────────
    st.html("""
    <div style="height: 1px; background: linear-gradient(90deg, transparent, rgba(37,211,102,0.2), transparent); margin: 2rem 0;"></div>
    <div style="text-align: center; padding: 2rem 0 1rem; color: #9aa0a6; font-size: 0.8rem;
                opacity: 0; animation: fadeIn 1s ease 0.5s forwards;">
        💬  WhatsApp Chat Analyzer &nbsp;·&nbsp; Built with Streamlit &nbsp;·&nbsp;
        Analyze your conversations with style
    </div>
    """)