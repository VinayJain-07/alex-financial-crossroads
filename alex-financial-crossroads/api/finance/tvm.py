"""
Time Value of Money calculations for Alex: Financial Crossroads
"""
import numpy as np
from typing import Optional

def pv_single(fv: float, rate: float, periods: int) -> float:
    """Calculate Present Value of a single future cash flow
    
    Args:
        fv: Future Value
        rate: Annual interest rate (as decimal, e.g., 0.05 for 5%)
        periods: Number of years
    
    Returns:
        Present Value
    
    Example:
        >>> pv_single(1000, 0.05, 10)
        613.91
    """
    return fv / (1 + rate) ** periods

def fv_single(pv: float, rate: float, periods: int) -> float:
    """Calculate Future Value of a single present cash flow"""
    return pv * (1 + rate) ** periods

def npv(rate: float, cash_flows: list) -> float:
    """Calculate Net Present Value of cash flows
    
    Args:
        rate: Discount rate (as decimal)
        cash_flows: List of cash flows (negative for outflows)
    
    Returns:
        Net Present Value
    """
    return sum(cf / (1 + rate) ** i for i, cf in enumerate(cash_flows))

def irr(cash_flows: list, guess: float = 0.1, max_iterations: int = 1000) -> Optional[float]:
    """Calculate Internal Rate of Return using iterative method"""
    from scipy.optimize import fsolve
    
    def npv_function(rate):
        return npv(rate, cash_flows)
    
    try:
        result = fsolve(npv_function, guess)[0]
        # Verify the solution
        if abs(npv_function(result)) < 1e-6:
            return result
        return None
    except:
        return None

def pv_annuity(pmt: float, rate: float, periods: int) -> float:
    """Calculate Present Value of an annuity"""
    if rate == 0:
        return pmt * periods
    return pmt * (1 - (1 + rate) ** (-periods)) / rate

def calculate_mortgage_payment(principal: float, annual_rate: float, years: int) -> float:
    """Calculate monthly mortgage payment"""
    monthly_rate = annual_rate / 12
    num_payments = years * 12
    
    if monthly_rate == 0:
        return principal / num_payments
    
    return principal * (monthly_rate * (1 + monthly_rate) ** num_payments) / \
           ((1 + monthly_rate) ** num_payments - 1)

def bond_price(face_value: float, coupon_rate: float, years_to_maturity: float, 
               yield_to_maturity: float, payment_frequency: int = 2) -> float:
    """Calculate bond price given yield"""
    if years_to_maturity <= 0:
        return face_value
    
    periods = int(years_to_maturity * payment_frequency)
    period_coupon = (coupon_rate * face_value) / payment_frequency
    period_yield = yield_to_maturity / payment_frequency
    
    if period_yield == 0:
        return face_value + (period_coupon * periods)
    
    # Present value of coupon payments
    pv_coupons = period_coupon * (1 - (1 + period_yield) ** (-periods)) / period_yield
    
    # Present value of face value
    pv_face = face_value / (1 + period_yield) ** periods
    
    return pv_coupons + pv_face

def monte_carlo_npv(base_cash_flows: list, base_rate: float, 
                   revenue_volatility: float = 0.1, rate_volatility: float = 0.01,
                   simulations: int = 1000) -> dict:
    """Run Monte Carlo simulation on NPV"""
    np.random.seed(42)  # For reproducible results
    
    results = []
    
    for _ in range(simulations):
        # Sample random variables
        revenue_multiplier = np.random.normal(1.0, revenue_volatility)
        rate_adjustment = np.random.normal(0, rate_volatility)
        
        # Adjust cash flows and rate
        adjusted_flows = [base_cash_flows[0]]  # Keep initial investment
        adjusted_flows.extend([cf * revenue_multiplier for cf in base_cash_flows[1:]])
        adjusted_rate = max(0.001, base_rate + rate_adjustment)  # Ensure positive rate
        
        # Calculate NPV for this scenario
        scenario_npv = npv(adjusted_rate, adjusted_flows)
        results.append(scenario_npv)
    
    results = np.array(results)
    
    return {
        'mean': float(np.mean(results)),
        'std': float(np.std(results)),
        'min': float(np.min(results)),
        'max': float(np.max(results)),
        'percentile_5': float(np.percentile(results, 5)),
        'percentile_95': float(np.percentile(results, 95)),
        'probability_positive': float(np.mean(results > 0)),
        'results': results.tolist()
    }

# Test functions
if __name__ == "__main__":
    # Test calculations
    print("Testing TVM functions:")
    print(f"PV of $1000 in 10 years at 5%: ${pv_single(1000, 0.05, 10):.2f}")
    print(f"FV of $1000 for 10 years at 5%: ${fv_single(1000, 0.05, 10):.2f}")
    
    # Test NPV
    cash_flows = [-1000, 300, 300, 300, 300]
    project_npv = npv(0.1, cash_flows)
    print(f"Project NPV: ${project_npv:.2f}")
    
    # Test IRR
    project_irr = irr(cash_flows)
    if project_irr:
        print(f"Project IRR: {project_irr:.2%}")
