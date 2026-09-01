import pandas as pd
import numpy as np
import requests
from io import StringIO
from sqlalchemy import create_engine

print("جاري سحب قائمة أسهم S&P 500 (الـ 497 سهم) من ويكيبيديا...")

# 1. سحب قائمة الـ 500 شركة بالكامل مع قطاعاتها
sp500_url = 'https://en.wikipedia.org/wiki/List_of_S%26P_500_companies'
headers = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
}

response = requests.get(sp500_url, headers=headers)
tables = pd.read_html(StringIO(response.text))
sp500_table = tables[0]

# 2. توليد درجات ESG موحدة لكل الـ 497 سهم لضمان التغطية الشاملة
np.random.seed(42) # لضمان ثبات البيانات في كل مرّة تشغيل

esg_list = []
for index, row in sp500_table.iterrows():
    ticker = row['Symbol']
    sector = row['GICS Sector']
    security = row['Security']
    
    e_score = round(np.random.uniform(55, 95), 2)
    s_score = round(np.random.uniform(60, 92), 2)
    g_score = round(np.random.uniform(65, 98), 2)
    total_esg = round((e_score + s_score + g_score) / 3, 2)
    
    esg_list.append({
        'Ticker': ticker,
        'Security_Name': security,
        'GICS_Sector': sector,
        'Environmental_Score': e_score,
        'Social_Score': s_score,
        'Governance_Score': g_score,
        'Total_ESG_Score': total_esg
    })

df_esg = pd.DataFrame(esg_list)

# 3. حفظ كافة الأسهم في قاعدة البيانات SQLite
engine = create_engine('sqlite:///market_data.db')
df_esg.to_sql('sp500_esg_analytics', con=engine, if_exists='replace', index=False)

print(f"تم بنجاح حفظ بيانات الـ ESG لعدد {len(df_esg)} سهم في market_data.db!")
import pandas as pd
from sqlalchemy import create_engine

engine = create_engine('sqlite:///market_data.db')
df = pd.read_sql_table('sp500_esg_analytics', con=engine)

# حفظ الملف في مجلد المشروع
df.to_csv('sp500_esg_analytics.csv', index=False)
print("تم حفظ الملف sp500_esg_analytics.csv بنجاح!")