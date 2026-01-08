import streamlit as st
import pandas as pd
import plotly.express as px

# --- 1. PAGE CONFIGURATION ---
st.set_page_config(
    page_title="Intertech Ramen Intelligence",
    page_icon="🍜",
    layout="wide"
)

# --- 2. DATA LOADING & CLEANING ---
@st.cache_data
def load_data():
    df = pd.read_csv('ramen-ratings.csv')
    
    # Clean 'Stars' column (remove 'Unrated' and convert to numeric)
    df['Stars'] = pd.to_numeric(df['Stars'], errors='coerce')
    df = df.dropna(subset=['Stars'])
    
    # Clean Country Names
    df['Country'] = df['Country'].replace({
        'United States': 'USA',
        'Holland': 'Netherlands'
    })
    
    # Handle missing styles
    df['Style'] = df['Style'].fillna('Unknown')
    
    return df

df = load_data()

# --- 3. SIDEBAR FILTERS ---
st.sidebar.title("Intertech ARD Systems")
st.sidebar.subheader("Food Analytics Division")
st.sidebar.markdown("---")

countries = st.sidebar.multiselect("Select Countries", options=sorted(df['Country'].unique()), default=['Japan', 'South Korea', 'Thailand', 'USA'])
styles = st.sidebar.multiselect("Select Styles", options=df['Style'].unique(), default=df['Style'].unique())

filtered_df = df[(df['Country'].isin(countries)) & (df['Style'].isin(styles))]

# --- 4. MAIN INTERFACE ---
st.title("🍜 Global Ramen Intelligence Portal")
st.markdown("Developed by **Intertech ARD Systems** | Analyzing thousands of reviews for the perfect slurp.")

# Metrics Row
col1, col2, col3, col4 = st.columns(4)
col1.metric("Total Reviews", len(filtered_df))
col2.metric("Avg Rating", f"{filtered_df['Stars'].mean():.2f} ⭐")
col3.metric("Top Brand", filtered_df['Brand'].mode()[0] if not filtered_df.empty else "N/A")
col4.metric("Countries Analyzed", filtered_df['Country'].nunique())

st.divider()

# --- 5. VISUALIZATIONS ---
tab1, tab2 = st.tabs(["📊 Market Insights", "🔎 Review Explorer"])

with tab1:
    row1_col1, row1_col2 = st.columns(2)
    
    with row1_col1:
        st.subheader("Top 10 Countries by Average Rating")
        avg_rating = filtered_df.groupby('Country')['Stars'].mean().reset_index().sort_values('Stars', ascending=False).head(10)
        fig_avg = px.bar(avg_rating, x='Stars', y='Country', orientation='h', 
                         color='Stars', color_continuous_scale='Viridis',
                         labels={'Stars': 'Average Stars'})
        fig_avg.update_layout(yaxis={'categoryorder':'total ascending'})
        st.plotly_chart(fig_avg, use_container_width=True)

    with row1_col2:
        st.subheader("Distribution by Packaging Style")
        fig_style = px.pie(filtered_df, names='Style', hole=0.4, 
                           color_discrete_sequence=px.colors.qualitative.Pastel)
        st.plotly_chart(fig_style, use_container_width=True)

    st.divider()
    
    st.subheader("Brand Popularity vs. Quality")
    brand_stats = filtered_df.groupby('Brand').agg({'Stars': 'mean', 'Review #': 'count'}).reset_index()
    brand_stats.columns = ['Brand', 'Avg Rating', 'Review Count']
    brand_stats = brand_stats[brand_stats['Review Count'] > 5] # Filter for brands with significant reviews
    
    fig_scatter = px.scatter(brand_stats, x='Review Count', y='Avg Rating', hover_name='Brand',
                             size='Review Count', color='Avg Rating',
                             title="Brands with > 5 Reviews: Popularity vs. Rating")
    st.plotly_chart(fig_scatter, use_container_width=True)

with tab2:
    st.subheader("Browse the Database")
    search = st.text_input("Search Variety or Brand (e.g., 'Spicy', 'Nissin')")
    
    display_df = filtered_df.copy()
    if search:
        display_df = display_df[
            display_df['Variety'].str.contains(search, case=False) | 
            display_df['Brand'].str.contains(search, case=False)
        ]
    
    st.dataframe(display_df[['Brand', 'Variety', 'Style', 'Country', 'Stars']], use_container_width=True)
    
    st.download_button(
        label="Download Filtered Data",
        data=display_df.to_csv(index=False),
        file_name="ramen_intelligence_data.csv",
        mime="text/csv"
    )

# --- FOOTER ---
st.sidebar.markdown("---")
st.sidebar.write("**Intertech ARD Systems**")
st.sidebar.write("#intertechardsystems #jassim #roboverse")