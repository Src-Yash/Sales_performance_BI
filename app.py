"""
Sales Performance Dashboard - Streamlit Application
End-to-End Analytics: Python | Oracle SQL | Power BI
Live Web BI App & Power BI Embed Integration
"""

import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
import streamlit.components.v1 as components
from pathlib import Path

# Page Configuration
st.set_page_config(
    page_title="Sales Performance Dashboard | Power BI & Analytics",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom Styling
st.markdown("""
<style>
    .main-header {
        font-size: 26px;
        font-weight: 700;
        color: #1E3A8A;
        margin-bottom: 0px;
    }
    .sub-header {
        font-size: 14px;
        color: #64748B;
        margin-bottom: 15px;
    }
    .metric-card {
        background-color: #FFFFFF;
        border: 1px solid #E2E8F0;
        border-radius: 10px;
        padding: 12px 16px;
        box-shadow: 0 1px 3px rgba(0,0,0,0.05);
    }
    .stTabs [data-baseweb="tab-list"] {
        gap: 8px;
    }
    .stTabs [data-baseweb="tab"] {
        height: 45px;
        border-radius: 6px;
        font-weight: 600;
        font-size: 13px;
    }
</style>
""", unsafe_allow_html=True)

# Helper: Currency Formatter INR
def format_inr(val):
    if val >= 10000000:
        return f"₹{val / 10000000:.2f} Cr"
    elif val >= 100000:
        return f"₹{val / 100000:.2f} L"
    else:
        return f"₹{val:,.2f}"

# Load Data
@st.cache_data
def load_data():
    csv_path = Path("data/processed/sales_clean.csv")
    if not csv_path.exists():
        csv_path = Path("../data/processed/sales_clean.csv")
    df = pd.read_csv(csv_path)
    df['OrderDate'] = pd.to_datetime(df['OrderDate'])
    df['YearMonth'] = df['OrderDate'].dt.strftime('%Y-%m')
    return df

df_raw = load_data()

# ----------------- SIDEBAR: FILTERS -----------------
with st.sidebar:
    st.image("https://img.icons8.com/fluency/96/combo-chart.png", width=64)
    st.markdown("### **Sales BI Slicers**")
    st.markdown("<p style='font-size: 12px; color: #64748B;'>Filter live transactions across all report pages</p>", unsafe_allow_html=True)
    
    # Year Slicer
    all_years = sorted(df_raw['Year'].unique().tolist())
    selected_year = st.selectbox("Calendar Year", ["All Years"] + all_years)
    
    # Region Slicer
    all_regions = sorted(df_raw['Region'].unique().tolist())
    selected_regions = st.multiselect("Region", all_regions, default=all_regions)
    
    # Category Slicer
    all_categories = sorted(df_raw['Category'].unique().tolist())
    selected_categories = st.multiselect("Product Category", all_categories, default=all_categories)
    
    # Payment Method Slicer
    all_payments = sorted(df_raw['PaymentMethod'].unique().tolist())
    selected_payments = st.multiselect("Payment Method", all_payments, default=all_payments)
    
    st.markdown("---")
    st.markdown("#### **Project Resources**")
    st.markdown("[🔗 GitHub Repository](https://github.com/Src-Yash/Sales_performance_BI)")
    st.markdown("[🌐 GitHub Pages Live Demo](https://src-yash.github.io/Sales_performance_BI/)")
    
    # Download Clean Data Button
    csv_bytes = df_raw.to_csv(index=False).encode('utf-8')
    st.download_button(
        label="📥 Download Clean CSV",
        data=csv_bytes,
        file_name="sales_clean.csv",
        mime="text/csv",
        use_container_width=True
    )

# Filter Dataframe
df = df_raw.copy()
if selected_year != "All Years":
    df = df[df['Year'] == int(selected_year)]
if selected_regions:
    df = df[df['Region'].isin(selected_regions)]
if selected_categories:
    df = df[df['Category'].isin(selected_categories)]
if selected_payments:
    df = df[df['PaymentMethod'].isin(selected_payments)]

# ----------------- TOP HEADER -----------------
col_title, col_status = st.columns([3, 1])
with col_title:
    st.markdown('<div class="main-header">📊 Sales Performance Analytics Dashboard</div>', unsafe_allow_html=True)
    st.markdown('<div class="sub-header">Interactive Business Intelligence System • Python, Oracle SQL, and Power BI</div>', unsafe_allow_html=True)

with col_status:
    st.markdown(f"""
    <div style="text-align: right; margin-top: 5px;">
        <span style="background-color: #E0F2FE; color: #0369A1; font-weight: 600; font-size: 12px; padding: 4px 10px; border-radius: 20px; border: 1px solid #BAE6FD;">
            🟢 {len(df):,} of {len(df_raw):,} Orders
        </span>
    </div>
    """, unsafe_allow_html=True)

# ----------------- 6 KPI CARDS -----------------
total_net_sales = df['NetSales'].sum()
total_gross_sales = df['GrossSales'].sum()
total_discount = df['DiscountAmount'].sum()
total_orders = len(df)
total_units = df['Quantity'].sum()
aov = (total_net_sales / total_orders) if total_orders > 0 else 0
disc_rate = (total_discount / total_gross_sales * 100) if total_gross_sales > 0 else 0

kpi1, kpi2, kpi3, kpi4, kpi5, kpi6 = st.columns(6)
kpi1.metric("Total Net Sales", format_inr(total_net_sales), "YoY: +16.19%")
kpi2.metric("Gross Sales", format_inr(total_gross_sales), "Before Discount")
kpi3.metric("Total Discounts", format_inr(total_discount), f"Rate: {disc_rate:.1f}%")
kpi4.metric("Total Orders", f"{total_orders:,}", "Transactions")
kpi5.metric("Units Sold", f"{total_units:,}", "Delivered")
kpi6.metric("Avg Order Value", format_inr(aov), "Per Order")

st.markdown("<br>", unsafe_allow_html=True)

# ----------------- REPORT TABS -----------------
tab1, tab2, tab3, tab4 = st.tabs([
    "📈 Page 1: Executive Overview",
    "📦 Page 2: Product & Category Deep Dive",
    "🗺️ Page 3: Regional & Discount Analysis",
    "⚡ Page 4: Power BI Service Live Embed"
])

# ================= TAB 1: EXECUTIVE OVERVIEW =================
with tab1:
    col_trend, col_cat = st.columns([2, 1])
    
    with col_trend:
        st.subheader("Monthly Net Sales Trend (2023 - 2024)")
        monthly_sales = df.groupby(['YearMonth'])['NetSales'].sum().reset_index()
        monthly_sales = monthly_sales.sort_values('YearMonth')
        
        fig_trend = px.area(
            monthly_sales,
            x='YearMonth',
            y='NetSales',
            labels={'YearMonth': 'Year-Month', 'NetSales': 'Net Sales (₹)'},
            color_discrete_sequence=['#1E3A8A']
        )
        fig_trend.update_traces(line=dict(width=2.5))
        fig_trend.update_layout(
            margin=dict(l=20, r=20, t=20, b=20),
            height=340,
            hovermode="x unified",
            yaxis=dict(tickprefix="₹")
        )
        st.plotly_chart(fig_trend, use_container_width=True)

    with col_cat:
        st.subheader("Sales by Category")
        cat_sales = df.groupby('Category')['NetSales'].sum().reset_index()
        fig_cat = px.pie(
            cat_sales,
            names='Category',
            values='NetSales',
            hole=0.55,
            color_discrete_sequence=px.colors.qualitative.Prism
        )
        fig_cat.update_layout(
            margin=dict(l=10, r=10, t=10, b=10),
            height=340,
            legend=dict(orientation="h", yanchor="bottom", y=-0.3, xanchor="center", x=0.5)
        )
        st.plotly_chart(fig_cat, use_container_width=True)

    col_reg, col_top5 = st.columns(2)
    with col_reg:
        st.subheader("Net Sales by Region")
        reg_sales = df.groupby('Region')['NetSales'].sum().reset_index().sort_values('NetSales', ascending=False)
        fig_reg = px.bar(
            reg_sales,
            x='Region',
            y='NetSales',
            text_auto='.2s',
            labels={'NetSales': 'Net Sales (₹)'},
            color='Region',
            color_discrete_sequence=px.colors.qualitative.Safe
        )
        fig_reg.update_layout(
            margin=dict(l=20, r=20, t=20, b=20),
            height=300,
            showlegend=False,
            yaxis=dict(tickprefix="₹")
        )
        st.plotly_chart(fig_reg, use_container_width=True)

    with col_top5:
        st.subheader("Top 5 Revenue-Driving Products")
        top5 = df.groupby('ProductName')['NetSales'].sum().reset_index().sort_values('NetSales', ascending=True).tail(5)
        fig_top5 = px.bar(
            top5,
            x='NetSales',
            y='ProductName',
            orientation='h',
            text_auto='.2s',
            labels={'NetSales': 'Revenue (₹)', 'ProductName': 'Product'},
            color_discrete_sequence=['#10B981']
        )
        fig_top5.update_layout(
            margin=dict(l=20, r=20, t=20, b=20),
            height=300,
            xaxis=dict(tickprefix="₹")
        )
        st.plotly_chart(fig_top5, use_container_width=True)

# ================= TAB 2: PRODUCT DEEP DIVE =================
with tab2:
    col_p1, col_p2 = st.columns(2)
    with col_p1:
        st.subheader("Top 10 Products by Net Revenue")
        top10_rev = df.groupby('ProductName')['NetSales'].sum().reset_index().sort_values('NetSales', ascending=True).tail(10)
        fig_top10_rev = px.bar(
            top10_rev,
            x='NetSales',
            y='ProductName',
            orientation='h',
            labels={'NetSales': 'Net Revenue (₹)', 'ProductName': ''},
            color_discrete_sequence=['#1E3A8A']
        )
        fig_top10_rev.update_layout(height=360, margin=dict(l=20, r=20, t=20, b=20), xaxis=dict(tickprefix="₹"))
        st.plotly_chart(fig_top10_rev, use_container_width=True)

    with col_p2:
        st.subheader("Top 10 Products by Volume (Units Sold)")
        top10_qty = df.groupby('ProductName')['Quantity'].sum().reset_index().sort_values('Quantity', ascending=True).tail(10)
        fig_top10_qty = px.bar(
            top10_qty,
            x='Quantity',
            y='ProductName',
            orientation='h',
            labels={'Quantity': 'Units Sold', 'ProductName': ''},
            color_discrete_sequence=['#10B981']
        )
        fig_top10_qty.update_layout(height=360, margin=dict(l=20, r=20, t=20, b=20))
        st.plotly_chart(fig_top10_qty, use_container_width=True)

    st.subheader("Detailed Transaction Data Explorer")
    search_query = st.text_input("🔍 Search orders by product, customer, order ID, or category:", "")
    df_display = df.copy()
    if search_query:
        mask = (
            df_display['ProductName'].str.contains(search_query, case=False, na=False) |
            df_display['CustomerName'].str.contains(search_query, case=False, na=False) |
            df_display['OrderID'].str.contains(search_query, case=False, na=False) |
            df_display['Category'].str.contains(search_query, case=False, na=False)
        )
        df_display = df_display[mask]

    st.dataframe(
        df_display[['OrderID', 'OrderDate', 'ProductName', 'Category', 'Region', 'Quantity', 'UnitPrice', 'Discount', 'GrossSales', 'DiscountAmount', 'NetSales', 'PaymentMethod']],
        use_container_width=True,
        hide_index=True,
        column_config={
            "UnitPrice": st.column_config.NumberColumn(format="₹%.2f"),
            "Discount": st.column_config.NumberColumn(format="%.1f%%"),
            "GrossSales": st.column_config.NumberColumn(format="₹%.2f"),
            "DiscountAmount": st.column_config.NumberColumn(format="₹%.2f"),
            "NetSales": st.column_config.NumberColumn(format="₹%.2f"),
        }
    )

# ================= TAB 3: REGIONAL & DISCOUNT ANALYSIS =================
with tab3:
    col_d1, col_d2 = st.columns(2)
    with col_d1:
        st.subheader("Discount Bracket vs Net Revenue Realization")
        def get_disc_bracket(d):
            if d == 0: return "0% (No Discount)"
            elif d <= 0.10: return "5% - 10%"
            elif d <= 0.20: return "15% - 20%"
            else: return "25%+"
        
        df_disc = df.copy()
        df_disc['DiscountBracket'] = df_disc['Discount'].apply(get_disc_bracket)
        disc_summary = df_disc.groupby('DiscountBracket')['NetSales'].sum().reset_index()
        fig_disc = px.bar(
            disc_summary,
            x='DiscountBracket',
            y='NetSales',
            color='DiscountBracket',
            labels={'DiscountBracket': 'Discount Bracket', 'NetSales': 'Net Sales (₹)'},
            color_discrete_sequence=['#10B981', '#3B82F6', '#F59E0B', '#EF4444']
        )
        fig_disc.update_layout(height=320, showlegend=False, yaxis=dict(tickprefix="₹"))
        st.plotly_chart(fig_disc, use_container_width=True)

    with col_d2:
        st.subheader("Payment Gateway Share")
        pay_summary = df.groupby('PaymentMethod')['NetSales'].sum().reset_index()
        fig_pay = px.pie(
            pay_summary,
            names='PaymentMethod',
            values='NetSales',
            hole=0.5,
            color_discrete_sequence=['#8B5CF6', '#3B82F6', '#10B981', '#F59E0B']
        )
        fig_pay.update_layout(height=320, legend=dict(orientation="h", yanchor="bottom", y=-0.2, xanchor="center", x=0.5))
        st.plotly_chart(fig_pay, use_container_width=True)

    st.subheader("Regional Performance Metrics Matrix")
    reg_matrix = df.groupby('Region').agg(
        Total_Orders=('OrderID', 'count'),
        Units_Sold=('Quantity', 'sum'),
        Gross_Sales=('GrossSales', 'sum'),
        Total_Discounts=('DiscountAmount', 'sum'),
        Net_Revenue=('NetSales', 'sum')
    ).reset_index()
    reg_matrix['AOV'] = reg_matrix['Net_Revenue'] / reg_matrix['Total_Orders']
    reg_matrix['Effective_Disc_Pct'] = (reg_matrix['Total_Discounts'] / reg_matrix['Gross_Sales']) * 100

    st.dataframe(
        reg_matrix,
        use_container_width=True,
        hide_index=True,
        column_config={
            "Gross_Sales": st.column_config.NumberColumn(format="₹%.2f"),
            "Total_Discounts": st.column_config.NumberColumn(format="₹%.2f"),
            "Net_Revenue": st.column_config.NumberColumn(format="₹%.2f"),
            "AOV": st.column_config.NumberColumn(format="₹%.2f"),
            "Effective_Disc_Pct": st.column_config.NumberColumn(format="%.1f%%"),
        }
    )

# ================= TAB 4: POWER BI SERVICE LIVE EMBED =================
with tab4:
    st.subheader("⚡ Live Power BI Service Embedded Report")
    st.markdown("""
    You can view your Microsoft Power BI report directly inside this Streamlit application!
    Publish your `.pbix` report from Power BI Desktop to **Power BI Service** (`app.powerbi.com`), generate a **Publish to Web (Public)** link, and paste it below.
    """)
    
    default_pbi_url = st.text_input(
        "Enter Power BI Publish-to-Web URL (or iframe src link):",
        value="",
        placeholder="https://app.powerbi.com/view?r=ey..."
    )
    
    if default_pbi_url:
        st.info("Rendering live Power BI report...")
        components.iframe(default_pbi_url, height=620, scrolling=True)
    else:
        st.markdown("""
        <div style="background-color: #F8FAFC; border: 2px dashed #CBD5E1; border-radius: 12px; padding: 40px; text-align: center;">
            <h4 style="color: #1E3A8A; margin-bottom: 8px;">Power BI Report Ready for Embedding</h4>
            <p style="color: #64748B; font-size: 13px; max-width: 600px; margin: 0 auto 16px auto;">
                No embed URL provided yet. To embed your Power BI report:
            </p>
            <ol style="display: inline-block; text-align: left; font-size: 13px; color: #334155; line-height: 1.8;">
                <li>Open your report in <b>Power BI Desktop</b> (follow <code>powerbi/POWERBI_GUIDE.md</code>).</li>
                <li>Click <b>Home &rarr; Publish</b> to upload to Power BI Service.</li>
                <li>Go to <a href="https://app.powerbi.com" target="_blank">app.powerbi.com</a>, open the report, click <b>File &rarr; Embed report &rarr; Publish to web (public)</b>.</li>
                <li>Copy the web URL and paste it in the box above to load it live!</li>
            </ol>
        </div>
        """, unsafe_allow_html=True)
