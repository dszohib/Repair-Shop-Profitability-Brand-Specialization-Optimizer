import streamlit as st
import pandas as pd
import plotly.express as px
from pulp import *

st.set_page_config(page_title="Auto Shop Optimizer", layout="wide")
st.title("🔧 Auto Repair Shop Profitability Optimizer")

@st.cache_data
def load_data():
    brands = pd.read_csv('brand_profitability.csv')
    repairs = pd.read_csv('repair_opportunities.csv')
    return brands, repairs

brands, repairs = load_data()

st.sidebar.header("Shop Parameters")
weekly_hours = st.sidebar.number_input("Weekly labor hours", 40, 160, 80)
avg_hours_per_job = st.sidebar.number_input("Avg hours per repair", 1.0, 4.0, 2.0)
annual_capacity = (weekly_hours / avg_hours_per_job) * 52

st.subheader("Brand Profitability (After License Cost)")
fig = px.bar(brands, x='brand', y='annual_profit_after_license', title='Annual Profit by Brand')
st.plotly_chart(fig)

st.subheader("Optimal License Selection")
# Solve knapsack
prob = LpProblem("License_Selection", LpMaximize)
x = {row['brand']: LpVariable(f"license_{row['brand']}", cat='Binary') for _, row in brands.iterrows()}
prob += lpSum([x[b] * brands[brands['brand']==b]['annual_profit_after_license'].values[0] for b in x])
total_jobs = lpSum([x[b] * brands[brands['brand']==b]['annual_jobs'].values[0] for b in x])
prob += total_jobs <= annual_capacity
prob.solve()
selected = [b for b in x if x[b].varValue == 1]
st.success(f"Recommended brands: {', '.join(selected)}")
st.metric("Estimated Annual Profit", f"${value(prob.objective):,.0f}")

st.caption("Model uses linear programming to select brands maximizing profit under labor capacity.")