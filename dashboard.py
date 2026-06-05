import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np
from pathlib import Path
import warnings
warnings.filterwarnings('ignore')

Path('output').mkdir(exist_ok=True)
sns.set_style("whitegrid")
plt.rcParams['figure.figsize'] = (14, 8)

fb_df = pd.read_csv('01_facebook_ads.csv')
google_df = pd.read_csv('02_google_ads.csv')
tiktok_df = pd.read_csv('03_tiktok_ads.csv')

fb_unified = pd.DataFrame({
    'date': pd.to_datetime(fb_df['date']),
    'platform': 'Facebook',
    'impressions': fb_df['impressions'],
    'clicks': fb_df['clicks'],
    'spend': fb_df['spend'],
    'conversions': fb_df['conversions'],
})

google_unified = pd.DataFrame({
    'date': pd.to_datetime(google_df['date']),
    'platform': 'Google Ads',
    'impressions': google_df['impressions'],
    'clicks': google_df['clicks'],
    'spend': google_df['cost'],
    'conversions': google_df['conversions'],
})

tiktok_unified = pd.DataFrame({
    'date': pd.to_datetime(tiktok_df['date']),
    'platform': 'TikTok',
    'impressions': tiktok_df['impressions'],
    'clicks': tiktok_df['clicks'],
    'spend': tiktok_df['cost'],
    'conversions': tiktok_df['conversions'],
})

unified_df = pd.concat([fb_unified, google_unified, tiktok_unified], ignore_index=True)
unified_df['ctr'] = (unified_df['clicks'] / unified_df['impressions']).fillna(0) * 100
unified_df['cpc'] = unified_df['spend'] / unified_df['clicks'].replace(0, np.nan)
unified_df['cpa'] = unified_df['spend'] / unified_df['conversions'].replace(0, np.nan)

print("Generating dashboard...")

colors = ['#4267B2', '#EA4335', '#25F4EE']

fig = plt.figure(figsize=(16, 12))
gs = fig.add_gridspec(3, 2, hspace=0.3, wspace=0.3)
fig.suptitle('Marketing Analytics Dashboard', fontsize=16, fontweight='bold', y=0.98)

ax1 = fig.add_subplot(gs[0, 0])
platform_spend = unified_df.groupby('platform')['spend'].sum().sort_values(ascending=False)
bars = ax1.bar(platform_spend.index, platform_spend.values, color=colors, alpha=0.8)
ax1.set_title('Total Spend', fontweight='bold')
ax1.set_ylabel('Spend ($)')
for bar in bars:
    ax1.text(bar.get_x() + bar.get_width()/2., bar.get_height(), f'${bar.get_height():,.0f}', 
            ha='center', va='bottom', fontweight='bold', fontsize=9)
ax1.grid(axis='y', alpha=0.3)

ax2 = fig.add_subplot(gs[0, 1])
platform_conversions = unified_df.groupby('platform')['conversions'].sum().sort_values(ascending=False)
bars = ax2.bar(platform_conversions.index, platform_conversions.values, color=colors, alpha=0.8)
ax2.set_title('Total Conversions', fontweight='bold')
ax2.set_ylabel('Conversions')
for bar in bars:
    ax2.text(bar.get_x() + bar.get_width()/2., bar.get_height(), f'{int(bar.get_height())}', 
            ha='center', va='bottom', fontweight='bold', fontsize=9)
ax2.grid(axis='y', alpha=0.3)

ax3 = fig.add_subplot(gs[1, 0])
platform_ctr = unified_df.groupby('platform')['ctr'].mean().sort_values(ascending=False)
bars = ax3.bar(platform_ctr.index, platform_ctr.values, color=colors, alpha=0.8)
ax3.set_title('Avg CTR', fontweight='bold')
ax3.set_ylabel('CTR (%)')
for bar in bars:
    ax3.text(bar.get_x() + bar.get_width()/2., bar.get_height(), f'{bar.get_height():.2f}%', 
            ha='center', va='bottom', fontweight='bold', fontsize=9)
ax3.grid(axis='y', alpha=0.3)

ax4 = fig.add_subplot(gs[1, 1])
platform_cpa = unified_df.groupby('platform')['cpa'].mean().sort_values(ascending=False)
bars = ax4.bar(platform_cpa.index, platform_cpa.values, color=colors, alpha=0.8)
ax4.set_title('Avg CPA', fontweight='bold')
ax4.set_ylabel('CPA ($)')
for bar in bars:
    ax4.text(bar.get_x() + bar.get_width()/2., bar.get_height(), f'${bar.get_height():.2f}', 
            ha='center', va='bottom', fontweight='bold', fontsize=9)
ax4.grid(axis='y', alpha=0.3)

ax5 = fig.add_subplot(gs[2, 0])
daily_platform = unified_df.groupby(['date', 'platform']).agg({
    'spend': 'sum'
}).reset_index()
for platform in daily_platform['platform'].unique():
    data = daily_platform[daily_platform['platform'] == platform]
    ax5.plot(data['date'], data['spend'], marker='o', label=platform, linewidth=2, markersize=4)
ax5.set_title('Daily Spend Trend', fontweight='bold')
ax5.set_ylabel('Spend ($)')
ax5.legend(loc='upper left', fontsize=8)
ax5.grid(alpha=0.3)
plt.setp(ax5.xaxis.get_majorticklabels(), rotation=45, fontsize=8)

ax6 = fig.add_subplot(gs[2, 1])
daily_platform_conv = unified_df.groupby(['date', 'platform']).agg({
    'conversions': 'sum'
}).reset_index()
for platform in daily_platform_conv['platform'].unique():
    data = daily_platform_conv[daily_platform_conv['platform'] == platform]
    ax6.plot(data['date'], data['conversions'], marker='s', label=platform, linewidth=2, markersize=4)
ax6.set_title('Daily Conversions Trend', fontweight='bold')
ax6.set_ylabel('Conversions')
ax6.legend(loc='upper left', fontsize=8)
ax6.grid(alpha=0.3)
plt.setp(ax6.xaxis.get_majorticklabels(), rotation=45, fontsize=8)

plt.savefig('output/dashboard.png', dpi=300, bbox_inches='tight')
print("Dashboard saved.")
plt.close()

unified_df.to_csv('output/unified_data.csv', index=False)
print("Data exported.")
print("Done.")
