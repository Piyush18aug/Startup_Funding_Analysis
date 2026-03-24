from flask import Flask, render_template, request, jsonify
import pandas as pd
import numpy as np

app = Flask(__name__)

@app.route('/')
def home():
    return render_template('dashboard.html')

@app.route('/analyze', methods=['POST'])
def analyze():
    try:
        file = request.files.get('file')
        if not file:
            return jsonify({'error': 'Please upload a CSV file!'})

        df = pd.read_csv(file)
        df.columns = [c.strip().lower().replace(' ', '_') for c in df.columns]

        required_cols = ['year', 'month', 'startup_name', 'investor', 'industry',
                         'city', 'investment_type', 'amount', 'age']
        for col in required_cols:
            if col not in df.columns:
                return jsonify({'error': f'Missing column: {col}'})

        df = df.fillna('Unknown')
        df['amount'] = df['amount'].astype(float)

        total_funding = df['amount'].sum()
        total_startups = df['startup_name'].nunique()
        total_investors = df['investor'].nunique()
        avg_funding = round(total_funding / total_startups, 2) if total_startups else 0

        top_startup = df.groupby('startup_name')['amount'].sum().idxmax()
        top_investor = df.groupby('investor')['amount'].sum().idxmax()

        funding_trend = df.groupby('year')['amount'].sum().reset_index()
        funding_month = (
            df.groupby('month')['amount'].sum()
            .reindex(['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec'])
            .fillna(0).reset_index()
        )
        top_industries = df.groupby('industry')['amount'].sum().nlargest(5).reset_index()
        top_cities = df.groupby('city')['amount'].sum().nlargest(5).reset_index()
        top_startups = df.groupby('startup_name')['amount'].sum().nlargest(5).reset_index()
        top_investors = df.groupby('investor')['amount'].sum().nlargest(5).reset_index()
        invest_types = df.groupby('investment_type')['amount'].sum().reset_index()
        age_vs_funding = df.groupby('age')['amount'].mean().reset_index()
        avg_by_year = df.groupby('year')['amount'].mean().reset_index()
        cumulative = funding_trend.copy()
        cumulative['amount'] = cumulative['amount'].cumsum()

        def safe(val): return float(val) if isinstance(val, (np.int64, np.float64)) else val

        data = {
            'totals': {
                'funding': round(float(total_funding), 2),
                'startups': int(total_startups),
                'investors': int(total_investors),
                'avg_funding': round(float(avg_funding), 2)
            },
            'top_startup': str(top_startup),
            'top_investor': str(top_investor),
            'trend': {'labels': funding_trend['year'].astype(str).tolist(),
                      'values': list(map(safe, funding_trend['amount']))},
            'months': {'labels': funding_month['month'].tolist(),
                       'values': list(map(safe, funding_month['amount']))},
            'industries': {'labels': top_industries['industry'].tolist(),
                           'values': list(map(safe, top_industries['amount']))},
            'cities': {'labels': top_cities['city'].tolist(),
                       'values': list(map(safe, top_cities['amount']))},
            'startups': {'labels': top_startups['startup_name'].tolist(),
                         'values': list(map(safe, top_startups['amount']))},
            'investors': {'labels': top_investors['investor'].tolist(),
                          'values': list(map(safe, top_investors['amount']))},
            'investmentTypes': {'labels': invest_types['investment_type'].tolist(),
                                'values': list(map(safe, invest_types['amount']))},
            'age': {'labels': age_vs_funding['age'].astype(str).tolist(),
                    'values': list(map(safe, age_vs_funding['amount']))},
            'avg_by_year': {'labels': avg_by_year['year'].astype(str).tolist(),
                            'values': list(map(safe, avg_by_year['amount']))},
            'cumulative': {'labels': cumulative['year'].astype(str).tolist(),
                           'values': list(map(safe, cumulative['amount']))},
        }

        return jsonify(data)

    except Exception as e:
        return jsonify({'error': str(e)})

if __name__ == '__main__':
    app.run(debug=True)
