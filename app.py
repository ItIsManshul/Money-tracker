import streamlit as st
import pandas as pd
import os
from datetime import datetime

# --- Minimal Custom CSS for modern look ---
st.markdown("""
    <style>
    body, .main {
        background-color: #f5f6fa !important;
        font-family: 'Inter', sans-serif;
        color: #2e3440;
    }
    .money-jar-header {
        font-size: 2.7rem;
        font-weight: 900;
        letter-spacing: -1px;
        display: flex;
        align-items: center;
        gap: 0.6rem;
        margin-bottom: 1rem;
        margin-top: 4px;
        color: #1f3a93; /* dark blue */
    }
    .heading-bar {
        width: 50px;
        height: 5px;
        background: linear-gradient(90deg,#1f3a93,#2980b9 95%);
        border-radius: 3px;
        margin: 0 0 1.5rem 3.5px;
    }
    .jar-metric-cards {
        display: flex;
        gap: 2.2rem;
        flex-wrap: wrap;
    }
    .jar-card {
        background: #fff;
        border-radius: 1.1rem;
        box-shadow: 0 4px 28px 0 rgba(100,120,185,.10);
        padding: 2.2rem 2.75rem 1.6rem 2.75rem;
        flex: 1 1 225px;
        transition: box-shadow 0.2s;
        min-width: 220px;
    }
    .jar-card:hover {
        box-shadow: 0 8px 34px 0 rgba(48,78,160,0.13);
    }
    .jar-label {
        font-size: 1.05rem;
        font-weight: 600;
        margin-bottom: 1.1rem;
        letter-spacing: .05em;
        text-align: center;
        color: #34495e; /* slate gray */
    }
    .jar-amount {
        font-size: 2.45rem;
        font-weight: 700;
        text-align: center;
        margin-bottom: -0.6rem;
        margin-top: -10px;
        color: #2e5130; /* greenish by default */
    }
    .jar-amount.neg {
        color: #c0392b; /* red if overspent */
    }
    .jar-delta {
        font-size: 1rem;
        text-align: center;
        margin-bottom: 4px;
        color: #c0392b; /* red */
    }
    .jar-budget {
        font-size: 1rem;
        color: #2980b9; /* blue accent */
        text-align: center;
        margin-bottom: 8px;
    }
    .jar-other-label {
        color: #7f8c8d; /* muted gray */
        font-size: 1rem;
        text-align: center;
        margin-top: 7px;
    }
    .content-padding {
        padding-right: 2rem;
        padding-left: 2rem;
    }
    </style>
""", unsafe_allow_html=True)

DATA_FILE = "transactions.csv"

# Initialize or load dataframe in session state
if 'df' not in st.session_state:
    if os.path.exists(DATA_FILE):
        temp_df = pd.read_csv(DATA_FILE)
        temp_df['date'] = pd.to_datetime(temp_df['date'], errors='coerce')
        temp_df = temp_df.dropna(subset=['date'])
        st.session_state.df = temp_df
    else:
        st.session_state.df = pd.DataFrame(columns=["date", "description", "amount", "category"])

df = st.session_state.df

# Initialize flag for showing success
if 'just_added' not in st.session_state:
    st.session_state.just_added = False
if 'last_added_msg' not in st.session_state:
    st.session_state.last_added_msg = ""

# Sidebar budgets
st.sidebar.header("Monthly Budgets")
pocket_budget = st.sidebar.number_input("Pocket Money Budget", min_value=0, value=350)
food_budget = st.sidebar.number_input("Food Budget", min_value=0, value=600)

# Sidebar reset
st.sidebar.header("Reset Month")
confirm_reset = st.sidebar.checkbox("Confirm Reset All Transactions")
if st.sidebar.button("🔄 Reset Month"):
    if confirm_reset:
        st.session_state.df = pd.DataFrame(columns=["date", "description", "amount", "category"])
        st.session_state.df.to_csv(DATA_FILE, index=False)
        st.rerun()
    else:
        st.sidebar.warning("⚠️ Please check 'Confirm Reset All Transactions' to proceed.")

# Navigation
page = st.sidebar.radio("Navigate", ["🏠 Dashboard", "📊 Graphs", "➕ Add Transaction", "📜 History"])

now = datetime.now()
df['date'] = pd.to_datetime(df['date'], errors='coerce')
df = df.dropna(subset=['date'])
df_this_month = df[(df['date'].dt.year == now.year) & (df['date'].dt.month == now.month)]

spent_pocket = df_this_month[df_this_month['category'] == "Pocket Money"]['amount'].sum()
spent_food = df_this_month[df_this_month['category'] == "Food"]['amount'].sum()
spent_other = df_this_month[df_this_month['category'] == "Other"]['amount'].sum()

remaining_pocket = pocket_budget - spent_pocket
remaining_food = food_budget - spent_food

def status_color(rem, bud):
    if bud == 0:
        return "#222"
    p = rem / bud if bud > 0 else 1
    if p < 0.2:
        return "#d30000"
    elif p < 0.55:
        return "#f4b600"
    return "#219781"

def amount_class(rem, bud):
    return "jar-amount" if rem >= 0 else "jar-amount neg"

# Dashboard
if page == "🏠 Dashboard":
    st.markdown('<div class="money-jar-header">💰 Money Jars Dashboard</div>', unsafe_allow_html=True)
    st.markdown('<div class="heading-bar"></div>', unsafe_allow_html=True)
    st.markdown('<div class="jar-metric-cards content-padding">', unsafe_allow_html=True)

    st.markdown(f"""
      <div class='jar-card'>
        <div class='jar-label'>Pocket Money Left</div>
        <div class='{amount_class(remaining_pocket, pocket_budget)}' style='color:{status_color(remaining_pocket, pocket_budget)}'>${remaining_pocket:.2f}</div>
        <div class='jar-delta'>{'-' if spent_pocket > 0 else ''}${spent_pocket:.2f} spent</div>
        <div class='jar-budget'>Budget: ${pocket_budget:.2f}</div>
      </div>
    """, unsafe_allow_html=True)
    st.progress(min(max(spent_pocket / pocket_budget, 0), 1))

    st.markdown(f"""
      <div class='jar-card'>
        <div class='jar-label'>Food Money Left</div>
        <div class='{amount_class(remaining_food, food_budget)}' style='color:{status_color(remaining_food, food_budget)}'>${remaining_food:.2f}</div>
        <div class='jar-delta'>{'-' if spent_food > 0 else ''}${spent_food:.2f} spent</div>
        <div class='jar-budget'>Budget: ${food_budget:.2f}</div>
      </div>
    """, unsafe_allow_html=True)
    st.progress(min(max(spent_food / food_budget, 0), 1))

    st.markdown(f"""
      <div class='jar-card'>
        <div class='jar-label'>Other Spent This Month</div>
        <div class='jar-amount'>${spent_other:.2f}</div>
        <div class='jar-other-label'>No budget</div>
      </div>
    """, unsafe_allow_html=True)

    st.markdown('</div>', unsafe_allow_html=True)

# Graphs
elif page == "📊 Graphs":
    st.title("📈 Spending & Budget Charts")
    bar_data_remaining = pd.DataFrame({
        "Category": ["Pocket Money", "Food"],
        "Remaining": [remaining_pocket, remaining_food]
    })
    bar_data_spent = pd.DataFrame({
        "Category": ["Pocket Money", "Food", "Other"],
        "Spent": [spent_pocket, spent_food, spent_other]
    })
    st.subheader("How Much Left in Each Jar")
    st.bar_chart(bar_data_remaining.set_index('Category'))
    st.subheader("How Much Spent This Month")
    st.bar_chart(bar_data_spent.set_index('Category'))

# Add Transaction
elif page == "➕ Add Transaction":
    st.title("➕ Add Transaction")
    with st.form("add_txn_form", clear_on_submit=True):
        txn_date = st.date_input("Transaction Date", value=now.date())
        description = st.text_input("Description")
        amount = st.number_input("Amount", min_value=0.0, step=0.01)
        category = st.selectbox("Category", ["Pocket Money", "Food", "Other"])
        submitted = st.form_submit_button("Add")

        if submitted:
            if amount <= 0:
                st.error("Amount must be positive.")
            elif not description.strip():
                st.error("Please enter a description.")
            else:
                new_txn = pd.DataFrame([{
                    "date": txn_date.strftime("%Y-%m-%d"),
                    "description": description,
                    "amount": amount,
                    "category": category
                }])
                st.session_state.df = pd.concat([st.session_state.df, new_txn], ignore_index=True)
                st.session_state.df.to_csv(DATA_FILE, index=False)
                st.session_state.just_added = True
                st.session_state.last_added_msg = f"✅ ${amount:.2f} added to {category}!"

if st.session_state.get('just_added', False):
    st.success(st.session_state.get('last_added_msg', ''))
    # Reset flag after showing message once
    st.session_state.just_added = False
    st.session_state.last_added_msg = ''

# History
elif page == "📜 History":
    st.title("📜 Transaction History")

    with st.expander("Filters"):
        start_date = pd.to_datetime(st.date_input("Start date", value=now.replace(day=1)))
        end_date = pd.to_datetime(st.date_input("End date", value=now))
        selected_category = st.multiselect("Filter by Category", ["Pocket Money", "Food", "Other"], default=["Pocket Money", "Food", "Other"])
        keyword = st.text_input("Search Description")

    filtered_df = st.session_state.df[
        (pd.to_datetime(st.session_state.df['date']) >= start_date) &
        (pd.to_datetime(st.session_state.df['date']) <= end_date) &
        (st.session_state.df['category'].isin(selected_category)) &
        (st.session_state.df['description'].str.contains(keyword, case=False, na=False))
    ].sort_values(by='date', ascending=False)

    disp_df = filtered_df.copy()
    disp_df['date'] = disp_df['date'].dt.strftime("%Y-%m-%d")
    st.dataframe(disp_df.reset_index(drop=True))

