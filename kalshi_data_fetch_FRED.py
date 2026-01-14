import matplotlib.pyplot as plt
import numpy as np
import scipy.stats as stats

# 1. Inputs from your Model
mean_yield = 4.18   # The number your Random Forest predicted
volatility = 0.09   # The RMSE (Uncertainty) from your model
strikes = [4.10, 4.15, 4.20, 4.25, 4.30] # Kalshi Ladder

# 2. Setup the Plot
x = np.linspace(mean_yield - 0.4, mean_yield + 0.4, 1000)
y = stats.norm.pdf(x, mean_yield, volatility)

plt.figure(figsize=(12, 7))

# 3. Draw the Bell Curve
plt.plot(x, y, color='navy', lw=3, label=f'Model Forecast\nMean={mean_yield}%, Vol={volatility}%')
plt.fill_between(x, y, alpha=0.1, color='navy')

# 4. Draw Current Yield (Reference)
plt.axvline(x=4.139, color='green', linestyle='--', label='Current Yield (Dec 5)')

# 5. Draw and Label Each Strike
for i, strike in enumerate(strikes):
    # Calculate Probability (Area to the RIGHT of the strike)
    prob_yes = (1 - stats.norm.cdf(strike, mean_yield, volatility)) * 100
    
    # Draw vertical line
    plt.axvline(x=strike, color='gray', linestyle=':', alpha=0.5)
    
    # Add Label with Box
    text_y = max(y) * (0.25 + (i % 2) * 0.15) # Stagger heights to avoid overlapping
    label = f"Strike >{strike}%\nWin Prob: {prob_yes:.1f}%"
    
    plt.text(strike, text_y, label, ha='center', fontsize=9, 
             bbox=dict(boxstyle="round,pad=0.3", fc="white", ec="black", alpha=0.8))

# 6. Final Polish
plt.title('Prediction Model: Probability Distribution vs. Kalshi Ladder', fontsize=14)
plt.xlabel('10-Year Treasury Yield (%)', fontsize=12)
plt.ylabel('Probability Density', fontsize=12)
plt.legend(loc='upper left')
plt.grid(True, alpha=0.3)
plt.xlim(4.00, 4.40) # Zoom in on the action

plt.show()