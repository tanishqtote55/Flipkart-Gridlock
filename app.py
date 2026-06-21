import streamlit as st
import pandas as pd
import folium
from streamlit_folium import st_folium
import plotly.express as px
import datetime

# --- CONFIG & THEME ---
st.set_page_config(page_title="Traffic AI: Predictive Parking Enforcement", layout="wide")

# --- DATA LOADING ---
@st.cache_data
def load_data():
    file_path = "jan to may police violation_anonymized791b166 (1).zip"
    # To keep it lightweight and fast during dev, we can specify columns.
    usecols = ['id', 'latitude', 'longitude', 'violation_type', 'created_datetime', 'junction_name', 'police_station']
    df = pd.read_csv(file_path, usecols=usecols)
    df.dropna(subset=['latitude', 'longitude'], inplace=True)
    
    # Clean datetime
    df['created_datetime'] = pd.to_datetime(df['created_datetime'], errors='coerce')
    df.dropna(subset=['created_datetime'], inplace=True)
    
    # Feature Engineering
    df['hour'] = df['created_datetime'].dt.hour
    df['day_of_week'] = df['created_datetime'].dt.day_name()
    
    # Spatial Binning (~110m bins)
    df['lat_bin'] = df['latitude'].round(3)
    df['lon_bin'] = df['longitude'].round(3)
    df['location_bin'] = df['lat_bin'].astype(str) + ", " + df['lon_bin'].astype(str)
    
    return df

with st.spinner('Loading and processing violation dataset...'):
    df = load_data()

# --- ANALYTICS ---
# Midnight-6AM violations
midnight_6am = df[(df['hour'] >= 0) & (df['hour'] <= 6)]

# Group by location bin
bin_stats = df.groupby(['lat_bin', 'lon_bin', 'location_bin']).agg(
    total_violations=('id', 'count'),
    primary_junction=('junction_name', lambda x: x.mode()[0] if not x.mode().empty else "Unknown")
).reset_index()

# Vulnerability Factor
midnight_stats = midnight_6am.groupby('location_bin').agg(
    midnight_violations=('id', 'count')
).reset_index()

bin_stats = pd.merge(bin_stats, midnight_stats, on='location_bin', how='left').fillna(0)

# Vulnerability Factor: Base factor 1.0 + (midnight_violations / total_violations)
bin_stats['vulnerability_factor'] = 1.0 + (bin_stats['midnight_violations'] / bin_stats['total_violations'])
# Damage Score = Count * Vulnerability Factor
bin_stats['damage_score'] = bin_stats['total_violations'] * bin_stats['vulnerability_factor']
bin_stats['damage_score'] = bin_stats['damage_score'].round(2)

# --- PREDICTIVE DISPATCH LOGIC ---
# Forecast based on Day of Week and Hour
forecast_df = df.groupby(['day_of_week', 'hour', 'location_bin']).size().reset_index(name='avg_count')
# We take the mean across all weeks
weeks_in_data = df['created_datetime'].dt.isocalendar().week.nunique()
if weeks_in_data == 0: weeks_in_data = 1
forecast_df['avg_count'] = forecast_df['avg_count'] / weeks_in_data

tomorrow = datetime.datetime.now() + datetime.timedelta(days=1)
tomorrow_day = tomorrow.strftime('%A')
tomorrow_forecast = forecast_df[forecast_df['day_of_week'] == tomorrow_day]
top_prediction = tomorrow_forecast.sort_values(by='avg_count', ascending=False).head(1)

# --- UI LAYOUT ---
st.title("🚦 Traffic AI: Predictive Parking Enforcement")
st.markdown("*Telling you exactly where, when, and why—before the traffic jams start.*")

st.markdown("---")

# Predictive Alert Panel
st.subheader("🚨 Actionable Dispatch Panel")
if not top_prediction.empty:
    pred_row = top_prediction.iloc[0]
    pred_bin = pred_row['location_bin']
    # Get junction name for this bin
    pred_junction = bin_stats[bin_stats['location_bin'] == pred_bin]['primary_junction'].values
    pred_junction_name = pred_junction[0] if len(pred_junction) > 0 else pred_bin
    
    # Improve UX by handling "No Junction"
    if pred_junction_name == "No Junction":
        pred_junction_name = f"Zone at coordinates {pred_bin}"
        
    pred_hour = pred_row['hour']
    pred_count = int(pred_row['avg_count'])
    
    st.error(f"**Predictive Alert:** High violation spike expected at **{pred_junction_name}** tomorrow ({tomorrow_day}) around **{pred_hour}:00** to **{(pred_hour+1)%24}:00**. Expected violations: ~{pred_count}. **Recommend dispatching 1 patrol unit.**")
else:
    st.info("No significant spikes predicted for tomorrow.")

st.markdown("---")

col1, col2 = st.columns([2, 1])

with col1:
    st.subheader("🗺️ Live Geospatial Hotspot Map")
    # Map rendering
    # Center around average lat/lon
    center_lat = df['latitude'].mean()
    center_lon = df['longitude'].mean()
    m = folium.Map(location=[center_lat, center_lon], zoom_start=12)
    
    # Plot top 100 hotspots to prevent lag
    top_bins = bin_stats.sort_values(by='damage_score', ascending=False).head(100)
    for idx, row in top_bins.iterrows():
        # Color logic based on Damage Score
        score = row['damage_score']
        if score > top_bins['damage_score'].quantile(0.75):
            color = 'red'
        elif score > top_bins['damage_score'].quantile(0.25):
            color = 'orange'
        else:
            color = 'green'
            
        popup_text = f"<b>Junction:</b> {row['primary_junction']}<br><b>Damage Score:</b> {score}<br><b>Total Violations:</b> {row['total_violations']}"
            
        folium.CircleMarker(
            location=[row['lat_bin'], row['lon_bin']],
            radius=5 + (score / top_bins['damage_score'].max()) * 15,
            popup=folium.Popup(popup_text, max_width=300),
            color=color,
            fill=True,
            fill_color=color,
            fill_opacity=0.7
        ).add_to(m)
        
    st_folium(m, width=800, height=500)

with col2:
    st.subheader("🔥 Junction Urgency Leaderboard")
    leaderboard = top_bins[['primary_junction', 'damage_score', 'total_violations', 'vulnerability_factor']].copy()
    leaderboard.columns = ['Junction / Zone', 'Damage Score', 'Total Violations', 'Vulnerability Factor']
    leaderboard['Vulnerability Factor'] = leaderboard['Vulnerability Factor'].round(2)
    
    # Prettify the "No Junction" names slightly if needed, but keeping as is is fine.
    st.dataframe(leaderboard.head(10), width='stretch', hide_index=True)

st.markdown("---")

st.subheader("⏰ Danger Window Chart")
hourly_counts = df.groupby('hour').size().reset_index(name='Violation Count')
fig = px.bar(hourly_counts, x='hour', y='Violation Count', 
             title='Total Violations by Hour of Day',
             labels={'hour': 'Hour of Day (0-23)'},
             color='Violation Count',
             color_continuous_scale='Reds')
fig.update_layout(xaxis=dict(tickmode='linear', tick0=0, dtick=1))
st.plotly_chart(fig, width='stretch')
