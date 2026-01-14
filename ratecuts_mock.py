import json
import numpy as np
import matplotlib.pyplot as plt
from scipy.stats import norm

# Load fixed mock data
with open("kalshi_ratecuts.json") as f:
    data = json.load(f)

contracts = data['contracts']
contracts.sort(key=lambda x: x['title'])

thresholds = []
yes_prices = []
for c in contracts:
    num_cuts = int(c['title'].split()[0].replace('≥', '').replace('+',''))
    thresholds.append(num_cuts)
    yes_prices.append(c['yes_price'])

thresholds = np.array(thresholds)
yes_prices = np.array(yes_prices)

# Compute bin probabilities: exactly N cuts
pdf = yes_prices[:-1] - yes_prices[1:]
pdf = np.append(pdf, yes_prices[-1])  # last bin = last yes price

# Normalize to sum = 1
pdf /= pdf.sum()

# Print probabilities
for cut, p in zip(thresholds, pdf):
    print(f"{cut} cuts: {p:.2%}")

# Plot
plt.figure(figsize=(10, 6))
plt.bar(thresholds, pdf, width=0.8, alpha=0.6, label="Mock Kalshi PDF")

mean_est = np.sum(thresholds * pdf)
std_est = np.sqrt(np.sum(pdf * (thresholds - mean_est)**2))

x = np.linspace(thresholds.min(), thresholds.max(), 200)
plt.plot(x, norm.pdf(x, mean_est, std_est) * (thresholds[1] - thresholds[0]),
         'r-', label='Normal fit')

plt.xlabel("Number of Rate Cuts in 2025")
plt.ylabel("Probability")
plt.title("Kalshi Ladder — Fed Rate Cuts (Mock Data)")
plt.legend()
plt.grid(True)
plt.show()