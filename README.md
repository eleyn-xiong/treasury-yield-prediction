# 10-Year Treasury Yield Predictive Model

## 📌 Executive Summary

This project contains the source code and documentation for the **Kalshi Games Entry** submission (Eleyn Xiong). The core objective is to forecast the settlement of the 10-Year Treasury Yield.

Our predictive model forecasts the 10-Year Treasury Yield will settle at **4.18% (±0.09%)** on December 12, 2025.

Based on our ensemble analysis, the market has exhibited short-term volatility. Our model identifies the current momentum as slightly overextended relative to the 30-day volatility baseline, projecting a mean reversion scenario where yields drift higher but stabilize rather than breaking out aggressively.

### 📉 Trade Recommendation

* **Primary:** Long (Bet YES) on strikes < 4.15%.

* **Secondary:** Short (Bet NO) on strikes > 4.25%.

* **Confidence Interval:** High probability that yield remains bounded between 4.09% and 4.27%.

## 🚀 Methodology

We employed a **Random Forest Regressor**, a machine-learning ensemble method aggregating predictions from 200 individual decision trees. This approach was selected over simple linear regression to better capture non-linear market behaviors and regime changes in interest rates.

### Data Architecture

* **Primary Sources:** Yahoo Finance / CBOE Indices.

  * `^TNX` (10-Year Yield)

  * `^IRX` (13-Week Bill)

* **Training Window:** 5 Years of daily OHLCV data (1,305 trading days).

* **Validation:** The model ensures robustness across various market conditions, including rate hikes, cuts, and pauses.

## 📂 Project Structure

```
├── data/
│   ├── raw/
│   │   └── market_data.json       # Historical OHLCV data
│   └── processed/
│       └── features.csv           # Engineered features for training
├── notebooks/
│   └── exploratory_analysis.ipynb # Initial data viz and hypothesis testing
├── src/
│   ├── model.py                   # Random Forest implementation
│   ├── datarobot_scoring.py       # Batch prediction job scripts
│   └── utils.py                   # Helper functions for data cleaning
├── submission/
│   └── Kalshi_Entry_Submission.pdf # Official PDF report
├── requirements.txt               # Python dependencies
└── README.md                      # Project documentation

```

## 🛠️ Installation & Setup

1. **Clone the repository**

   ```
   git clone [https://github.com/yourusername/treasury-yield-prediction.git](https://github.com/yourusername/treasury-yield-prediction.git)
   cd treasury-yield-prediction
   
   ```

2. **Create a virtual environment**

   ```
   python -m venv venv
   source venv/bin/activate  # On Windows use `venv\Scriptsctivate`
   
   ```

3. **Install dependencies**

   ```
   pip install -r requirements.txt
   
   ```

## 💻 Usage

### Local Model Training

To retrain the Random Forest model locally using the JSON data:

```
python src/model.py --input data/raw/market_data.json

```

### DataRobot Integration

This project includes integration scripts for DataRobot Batch Prediction jobs. Ensure you have your `DEPLOYMENT_ID` and API token configured.

```
# Example snippet from src/datarobot_scoring.py
job = dr.BatchPredictionJob.score(
    deployment=DEPLOYMENT_ID,
    intake_settings={
        'type': 'localFile',
        'file': input_file,
    },
    output_settings={
        'type': 'localFile',
        'path': output_file,
    }
)

```

## 📊 Results & Performance

| Metric | Value | 
 | ----- | ----- | 
| **Forecasted Yield** | **4.18%** | 
| **Margin of Error** | ±0.09% | 
| **Model Type** | Random Forest Ensemble (n=200) | 
| **Target Date** | Dec 12, 2025 | 

## 👤 Author

**Eleyn Xiong**

* *Quantitative Analysis & Machine Learning*

* [LinkedIn Profile](https://linkedin.com) | [GitHub Profile](https://github.com)

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.
