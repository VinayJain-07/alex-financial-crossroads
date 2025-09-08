"""
Alex: Financial Crossroads - Interactive Financial Demo
"""
import streamlit as st
import plotly.graph_objects as go
import plotly.express as px
import pandas as pd
import numpy as np
import sys
import os

# Add the parent directory to Python path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Import our finance functions
try:
    from api.finance.tvm import (
        npv, pv_single, fv_single, calculate_mortgage_payment, 
        bond_price, monte_carlo_npv, irr
    )
    MODULES_LOADED = True
except ImportError as e:
    st.error(f"Could not import finance modules: {e}")
    MODULES_LOADED = False

# Page configuration
st.set_page_config(
    page_title="Alex: Financial Crossroads",
    page_icon="💰",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main-title {
        color: #2E86AB;
        text-align: center;
        font-size: 2.5rem;
        margin-bottom: 2rem;
    }
    .metric-positive {
        color: #28a745;
        font-weight: bold;
    }
    .metric-negative {
        color: #dc3545;
        font-weight: bold;
    }
    .scenario-info {
        background-color: #f8f9fa;
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 4px solid #2E86AB;
        margin: 1rem 0;
    }
</style>
""", unsafe_allow_html=True)

def main():
    if not MODULES_LOADED:
        st.error("Finance modules not available. Please check the installation.")
        return
    
    # Main title
    st.markdown('<h1 class="main-title">🎯 Alex: Financial Crossroads</h1>', 
                unsafe_allow_html=True)
    
    # Scenario selection
    scenario = st.selectbox(
        "Choose Your Financial Scenario:",
        ["Green Tech Investment Analysis", "Mortgage Comparison", "Bond Portfolio Analysis", "Financial Calculators"]
    )
    
    if scenario == "Green Tech Investment Analysis":
        green_tech_scenario()
    elif scenario == "Mortgage Comparison":
        mortgage_scenario()
    elif scenario == "Bond Portfolio Analysis":
        bond_scenario()
    elif scenario == "Financial Calculators":
        calculator_tools()

def green_tech_scenario():
    st.markdown("""
    <div class="scenario-info">
    <h3>🌱 Green Tech Investment Scenario</h3>
    <p><strong>Your Role:</strong> Financial Analyst at GreenFuture Ventures</p>
    <p><strong>Decision:</strong> Evaluate a $2M solar panel manufacturing facility investment</p>
    <p><strong>Goal:</strong> Determine if this project creates shareholder value</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Sidebar controls
    st.sidebar.header("🎛️ Investment Parameters")
    
    # Investment details
    initial_investment = st.sidebar.slider("Initial Investment ($M)", 0.5, 5.0, 2.0, 0.1)
    project_years = st.sidebar.slider("Project Duration (years)", 5, 20, 10)
    discount_rate = st.sidebar.slider("Required Return (%)", 5.0, 15.0, 10.0, 0.5) / 100
    
    # Revenue assumptions
    st.sidebar.subheader("Revenue Projections")
    year1_revenue = st.sidebar.slider("Year 1 Revenue ($M)", 0.1, 1.0, 0.4, 0.05)
    revenue_growth = st.sidebar.slider("Annual Revenue Growth (%)", -5.0, 15.0, 5.0, 0.5) / 100
    
    # Cost assumptions
    st.sidebar.subheader("Cost Structure")
    operating_margin = st.sidebar.slider("Operating Margin (%)", 10.0, 50.0, 25.0, 1.0) / 100
    tax_rate = st.sidebar.slider("Tax Rate (%)", 15.0, 35.0, 25.0, 1.0) / 100
    
    # Calculate cash flows
    cash_flows = generate_project_cash_flows(
        initial_investment, project_years, year1_revenue, 
        revenue_growth, operating_margin, tax_rate
    )
    
    # Calculate key metrics
    project_npv = npv(discount_rate, cash_flows)
    project_irr = irr(cash_flows)
    payback_period = calculate_payback(cash_flows)
    
    # Display key metrics
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        npv_color = "metric-positive" if project_npv > 0 else "metric-negative"
        st.metric("Net Present Value", f"${project_npv/1_000_000:.2f}M")
    
    with col2:
        if project_irr:
            irr_color = "metric-positive" if project_irr > discount_rate else "metric-negative"
            st.metric("Internal Rate of Return", f"{project_irr:.1%}")
        else:
            st.metric("Internal Rate of Return", "No Solution")
    
    with col3:
        roi = ((sum(cash_flows) / abs(cash_flows[0])) - 1) * 100
        st.metric("Total ROI", f"{roi:.1f}%")
    
    with col4:
        if payback_period:
            st.metric("Payback Period", f"{payback_period:.1f} years")
        else:
            st.metric("Payback Period", "Never")
    
    # Investment decision
    st.subheader("📊 Investment Decision")
    
    if project_npv > 0:
        st.success(f"✅ **ACCEPT PROJECT** - NPV of ${project_npv/1_000_000:.2f}M indicates this project will create shareholder value")
        decision_score = 85 + min(15, int((project_npv / 1_000_000) * 5))
        st.info(f"🎯 **Decision Quality Score: {decision_score}/100**")
    else:
        st.error(f"❌ **REJECT PROJECT** - Negative NPV of ${project_npv/1_000_000:.2f}M indicates this project will destroy shareholder value")
        decision_score = max(20, 60 + int((project_npv / 1_000_000) * 10))
        st.info(f"🎯 **Decision Quality Score: {decision_score}/100**")
    
    # Visualizations
    col1, col2 = st.columns(2)
    
    with col1:
        # Cash flow chart
        fig_cf = create_cash_flow_chart(cash_flows, project_years)
        st.plotly_chart(fig_cf, use_container_width=True)
    
    with col2:
        # Cumulative NPV chart
        fig_npv = create_cumulative_npv_chart(cash_flows, discount_rate, project_years)
        st.plotly_chart(fig_npv, use_container_width=True)
    
    # Monte Carlo simulation
    if st.checkbox("🎲 Run Monte Carlo Risk Analysis"):
        run_monte_carlo_analysis(cash_flows, discount_rate)

def generate_project_cash_flows(investment, years, year1_rev, growth, margin, tax_rate):
    """Generate project cash flows with realistic assumptions"""
    cash_flows = [-investment * 1_000_000]  # Initial investment
    
    for year in range(1, years + 1):
        # Revenue with growth
        revenue = year1_rev * 1_000_000 * (1 + growth) ** (year - 1)
        
        # Operating income
        operating_income = revenue * margin
        
        # Depreciation (straight-line)
        annual_depreciation = (investment * 1_000_000) / years
        
        # Taxable income
        taxable_income = operating_income - annual_depreciation
        
        # Taxes
        taxes = max(0, taxable_income * tax_rate)
        
        # After-tax cash flow (add back non-cash depreciation)
        cash_flow = taxable_income - taxes + annual_depreciation
        
        cash_flows.append(cash_flow)
    
    return cash_flows

def calculate_payback(cash_flows):
    """Calculate simple payback period"""
    cumulative = cash_flows[0]  # Start with initial investment (negative)
    
    for i, cf in enumerate(cash_flows[1:], 1):
        cumulative += cf
        if cumulative >= 0:
            # Linear interpolation for fractional year
            previous_cumulative = cumulative - cf
            fraction = abs(previous_cumulative) / cf
            return i - 1 + fraction
    
    return None

def create_cash_flow_chart(cash_flows, years):
    """Create interactive cash flow chart"""
    periods = ["Initial"] + [f"Year {i}" for i in range(1, years + 1)]
    colors = ['red'] + ['green' if cf > 0 else 'red' for cf in cash_flows[1:]]
    
    fig = go.Figure()
    fig.add_trace(go.Bar(
        x=periods,
        y=[cf/1_000_000 for cf in cash_flows],
        marker_color=colors,
        text=[f"${cf/1_000_000:.2f}M" for cf in cash_flows],
        textposition='auto',
        name="Cash Flow"
    ))
    
    fig.update_layout(
        title="Project Cash Flows ($M)",
        xaxis_title="Period",
        yaxis_title="Cash Flow ($M)",
        showlegend=False,
        hovermode='x'
    )
    
    return fig

def create_cumulative_npv_chart(cash_flows, discount_rate, years):
    """Create cumulative NPV progression chart"""
    periods = ["Initial"] + [f"Year {i}" for i in range(1, years + 1)]
    cumulative_npv = []
    running_npv = 0
    
    for i, cf in enumerate(cash_flows):
        pv_cf = cf / (1 + discount_rate) ** i
        running_npv += pv_cf
        cumulative_npv.append(running_npv / 1_000_000)
    
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=periods,
        y=cumulative_npv,
        mode='lines+markers',
        name='Cumulative NPV',
        line=dict(color='blue', width=3),
        marker=dict(size=8)
    ))
    
    # Add break-even line
    fig.add_hline(y=0, line_dash="dash", line_color="gray", 
                annotation_text="Break-even")
    
    fig.update_layout(
        title="Cumulative NPV Progression",
        xaxis_title="Period",
        yaxis_title="Cumulative NPV ($M)"
    )
    
    return fig

def run_monte_carlo_analysis(cash_flows, discount_rate):
    """Run and display Monte Carlo analysis"""
    st.subheader("🎲 Monte Carlo Risk Analysis")
    
    col1, col2 = st.columns(2)
    
    with col1:
        revenue_vol = st.slider("Revenue Volatility (%)", 5, 30, 15) / 100
        rate_vol = st.slider("Discount Rate Volatility (%)", 0.5, 3.0, 1.0) / 100
    
    with col2:
        num_sims = st.slider("Number of Simulations", 1000, 10000, 5000, 1000)
    
    if st.button("Run Simulation"):
        with st.spinner("Running Monte Carlo simulation..."):
            results = monte_carlo_npv(cash_flows, discount_rate, revenue_vol, rate_vol, num_sims)
        
        # Display results
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.metric("Mean NPV", f"${results['mean']/1_000_000:.2f}M")
            st.metric("Standard Deviation", f"${results['std']/1_000_000:.2f}M")
        
        with col2:
            st.metric("5th Percentile (VaR)", f"${results['percentile_5']/1_000_000:.2f}M")
            st.metric("95th Percentile", f"${results['percentile_95']/1_000_000:.2f}M")
        
        with col3:
            st.metric("Probability of Profit", f"{results['probability_positive']:.1%}")
            st.metric("Range", f"${(results['max']-results['min'])/1_000_000:.2f}M")
        
        # Histogram
        fig_hist = go.Figure()
        fig_hist.add_trace(go.Histogram(
            x=[r/1_000_000 for r in results['results']],
            nbinsx=50,
            name='NPV Distribution',
            marker_color='lightblue',
            opacity=0.7
        ))
        
        fig_hist.add_vline(x=results['percentile_5']/1_000_000, 
                        line_dash="dash", line_color="red",
                        annotation_text="5% VaR")
        fig_hist.add_vline(x=0, line_dash="solid", line_color="black",
                        annotation_text="Break-even")
        
        fig_hist.update_layout(
            title="Monte Carlo NPV Distribution",
            xaxis_title="NPV ($M)",
            yaxis_title="Frequency"
        )
        
        st.plotly_chart(fig_hist, use_container_width=True)

def mortgage_scenario():
    st.subheader("🏠 Mortgage Analysis Tool")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.write("**15-Year Mortgage**")
        loan_amount = st.number_input("Loan Amount ($)", value=300000, min_value=50000)
        rate_15 = st.number_input("Interest Rate (%) - 15 Year", value=4.5, min_value=0.1) / 100
        
        payment_15 = calculate_mortgage_payment(loan_amount, rate_15, 15)
        total_15 = payment_15 * 15 * 12
        interest_15 = total_15 - loan_amount
        
        st.metric("Monthly Payment", f"${payment_15:,.2f}")
        st.metric("Total Interest", f"${interest_15:,.2f}")
        st.metric("Total Paid", f"${total_15:,.2f}")
    
    with col2:
        st.write("**30-Year Mortgage**")
        rate_30 = st.number_input("Interest Rate (%) - 30 Year", value=5.0, min_value=0.1) / 100
        
        payment_30 = calculate_mortgage_payment(loan_amount, rate_30, 30)
        total_30 = payment_30 * 30 * 12
        interest_30 = total_30 - loan_amount
        
        st.metric("Monthly Payment", f"${payment_30:,.2f}")
        st.metric("Total Interest", f"${interest_30:,.2f}")
        st.metric("Total Paid", f"${total_30:,.2f}")
    
    # Comparison
    st.subheader("📊 Comparison Analysis")
    
    savings_monthly = payment_15 - payment_30
    savings_total = interest_30 - interest_15
    
    if savings_monthly > 0:
        st.info(f"The 30-year mortgage saves ${abs(savings_monthly):,.2f} per month")
    else:
        st.info(f"The 15-year mortgage costs ${abs(savings_monthly):,.2f} more per month")
    
    st.success(f"Total interest savings with 15-year: ${savings_total:,.2f}")

def bond_scenario():
    st.subheader("💎 Bond Analysis Tool")
    
    col1, col2 = st.columns(2)
    
    with col1:
        face_value = st.number_input("Face Value ($)", value=1000, min_value=100)
        coupon_rate = st.number_input("Annual Coupon Rate (%)", value=5.0, min_value=0.0) / 100
        years_to_maturity = st.number_input("Years to Maturity", value=10, min_value=1)
        yield_to_maturity = st.number_input("Yield to Maturity (%)", value=6.0, min_value=0.1) / 100
    
    with col2:
        price = bond_price(face_value, coupon_rate, years_to_maturity, yield_to_maturity)
        
        st.metric("Bond Price", f"${price:.2f}")
        
        if price > face_value:
            st.success("Premium Bond (Price > Face Value)")
        elif price < face_value:
            st.warning("Discount Bond (Price < Face Value)")
        else:
            st.info("Par Bond (Price = Face Value)")
        
        current_yield = (coupon_rate * face_value) / price
        st.metric("Current Yield", f"{current_yield:.2%}")

def calculator_tools():
    st.subheader("🧮 Financial Calculator Tools")
    
    tab1, tab2, tab3 = st.tabs(["Time Value of Money", "Investment Analysis", "Loan Calculators"])
    
    with tab1:
        col1, col2 = st.columns(2)
        
        with col1:
            st.write("**Future Value Calculator**")
            pv_input = st.number_input("Present Value ($)", value=1000.0, min_value=0.01)
            rate_input = st.number_input("Annual Rate (%)", value=5.0, min_value=0.0) / 100
            years_input = st.number_input("Years", value=10, min_value=1)
            
            fv_result = fv_single(pv_input, rate_input, years_input)
            st.success(f"**Future Value: ${fv_result:,.2f}**")
        
        with col2:
            st.write("**Present Value Calculator**")
            fv_input = st.number_input("Future Value ($)", value=1000.0, min_value=0.01, key="fv")
            rate_input2 = st.number_input("Annual Rate (%)", value=5.0, min_value=0.0, key="rate2") / 100
            years_input2 = st.number_input("Years", value=10, min_value=1, key="years2")
            
            pv_result = pv_single(fv_input, rate_input2, years_input2)
            st.success(f"**Present Value: ${pv_result:,.2f}**")
    
    with tab2:
        st.write("**NPV Calculator**")
        
        # Cash flow input
        st.write("Enter cash flows (comma-separated, first value should be negative initial investment):")
        cash_flow_input = st.text_input("Cash Flows", value="-1000, 300, 300, 300, 300")
        discount_rate_input = st.number_input("Discount Rate (%)", value=10.0, min_value=0.0) / 100
        
        try:
            cash_flows_list = [float(x.strip()) for x in cash_flow_input.split(',')]
            project_npv = npv(discount_rate_input, cash_flows_list)
            project_irr = irr(cash_flows_list)
            
            col1, col2 = st.columns(2)
            with col1:
                st.metric("NPV", f"${project_npv:.2f}")
            with col2:
                if project_irr:
                    st.metric("IRR", f"{project_irr:.2%}")
                else:
                    st.metric("IRR", "No Solution")
            
        except ValueError:
            st.error("Please enter valid cash flows separated by commas")
    
    with tab3:
        st.write("**Comprehensive Mortgage Calculator**")
        
        loan_amt = st.number_input("Loan Amount ($)", value=250000, min_value=1000)
        rate = st.number_input("Annual Interest Rate (%)", value=5.0, min_value=0.1) / 100
        term = st.number_input("Loan Term (years)", value=30, min_value=1)
        
        monthly_pmt = calculate_mortgage_payment(loan_amt, rate, term)
        total_paid = monthly_pmt * term * 12
        total_interest = total_paid - loan_amt
        
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("Monthly Payment", f"${monthly_pmt:,.2f}")
        with col2:
            st.metric("Total Interest", f"${total_interest:,.2f}")
        with col3:
            st.metric("Total Amount Paid", f"${total_paid:,.2f}")

if __name__ == "__main__":
    main()
