"""
Investor ITR & GST Calculator - Streamlit Application

A web application for calculating capital gains, GST, and tax liability
from investment portfolio CSV data using FIFO method.
"""

import streamlit as st
import pandas as pd
import io
from calculator import InvestorCalculator
from datetime import datetime


def main():
    # Page configuration
    st.set_page_config(
        page_title="Investor ITR & GST Calculator",
        page_icon="📊",
        layout="wide",
        initial_sidebar_state="expanded"
    )
    
    # Main title and description
    st.title("📊 Investor ITR & GST Calculator")
    st.markdown("""
    **Calculate your capital gains tax liability with ease!**
    
    This tool helps you calculate:
    - **STCG** (Short Term Capital Gains) - Holdings ≤ 12 months
    - **LTCG** (Long Term Capital Gains) - Holdings > 12 months  
    - **GST on Brokerage** (18% of total brokerage)
    - **Total Taxable Income** including dividends
    
    Uses **FIFO (First In, First Out)** method for matching buy/sell transactions.
    """)
    
    # Sidebar for file upload and instructions
    with st.sidebar:
        st.header("📁 Upload Your Portfolio")
        
        # File uploader
        uploaded_file = st.file_uploader(
            "Choose a CSV file",
            type=['csv'],
            help="Upload your portfolio transactions in CSV format"
        )
        
        st.markdown("---")
        
        # CSV format instructions
        st.subheader("📋 CSV Format Required:")
        st.markdown("""
        **Required Columns:**
        - `Date` - Transaction date (YYYY-MM-DD)
        - `Type` - BUY or SELL
        - `Stock` - Stock/Security name
        - `Qty` - Quantity traded
        - `Price` - Price per unit
        - `Brokerage` - Brokerage charges
        
        **Optional Column:**
        - `Dividend` - Dividend received (if any)
        """)
        
        # Sample data format
        st.subheader("📄 Sample Format:")
        sample_df = pd.DataFrame({
            'Date': ['2023-01-15', '2023-06-20', '2024-02-10'],
            'Type': ['BUY', 'BUY', 'SELL'],
            'Stock': ['RELIANCE', 'RELIANCE', 'RELIANCE'],
            'Qty': [100, 50, 75],
            'Price': [2500.0, 2600.0, 2800.0],
            'Brokerage': [25.0, 15.0, 20.0]
        })
        st.dataframe(sample_df, use_container_width=True)
    
    # Main content area
    if uploaded_file is not None:
        try:
            # Initialize calculator
            calculator = InvestorCalculator()
            
            # Process the uploaded file
            with st.spinner("Processing your portfolio data..."):
                results_df, summary = calculator.process_portfolio(uploaded_file)
            
            # Display results
            if not results_df.empty:
                st.success("✅ Portfolio processed successfully!")
                
                # Summary metrics in columns
                st.subheader("📈 Tax Summary")
                col1, col2, col3, col4 = st.columns(4)
                
                with col1:
                    st.metric(
                        label="Total STCG",
                        value=f"₹{summary['Total STCG']:,.2f}",
                        delta=f"{summary['Total Buy Trades']} buy trades"
                    )
                
                with col2:
                    st.metric(
                        label="Total LTCG", 
                        value=f"₹{summary['Total LTCG']:,.2f}",
                        delta=f"{summary['Total Sell Trades']} sell trades"
                    )
                
                with col3:
                    st.metric(
                        label="Total Dividends",
                        value=f"₹{summary['Total Dividends']:,.2f}"
                    )
                
                with col4:
                    st.metric(
                        label="GST on Brokerage",
                        value=f"₹{summary['Total GST on Brokerage']:,.2f}",
                        delta="18% of brokerage"
                    )
                
                # Key summary box
                st.markdown("---")
                col1, col2 = st.columns([2, 1])
                
                with col1:
                    st.subheader("🎯 Final Tax Calculation")
                    
                    # Create summary dataframe for better display
                    tax_summary = {
                        'Component': [
                            'Short Term Capital Gains (STCG)',
                            'Long Term Capital Gains (LTCG)', 
                            'Dividend Income',
                            'Total Taxable Income'
                        ],
                        'Amount (₹)': [
                            f"{summary['Total STCG']:,.2f}",
                            f"{summary['Total LTCG']:,.2f}",
                            f"{summary['Total Dividends']:,.2f}",
                            f"{summary['Final Taxable Income']:,.2f}"
                        ]
                    }
                    
                    tax_df = pd.DataFrame(tax_summary)
                    st.dataframe(
                        tax_df,
                        use_container_width=True,
                        hide_index=True
                    )
                
                with col2:
                    st.info(f"""
                    **Additional Details:**
                    - Total Brokerage: ₹{summary['Total Brokerage']:,.2f}
                    - GST on Brokerage: ₹{summary['Total GST on Brokerage']:,.2f}
                    - Trades Matched: {summary['Total Trades Matched']}
                    """)
                
                # Detailed trades table
                st.markdown("---")
                st.subheader("📋 Detailed Trade Analysis")
                
                # Add filters
                col1, col2, col3 = st.columns(3)
                
                with col1:
                    stocks = ['All'] + sorted(results_df['Stock'].unique().tolist())
                    selected_stock = st.selectbox("Filter by Stock:", stocks)
                
                with col2:
                    gain_types = ['All', 'STCG', 'LTCG']
                    selected_type = st.selectbox("Filter by Gain Type:", gain_types)
                
                with col3:
                    min_gain = st.number_input("Min Gain/Loss (₹):", value=float(results_df['Gain/Loss'].min()))
                
                # Apply filters
                filtered_df = results_df.copy()
                
                if selected_stock != 'All':
                    filtered_df = filtered_df[filtered_df['Stock'] == selected_stock]
                
                if selected_type != 'All':
                    filtered_df = filtered_df[filtered_df['Type'] == selected_type]
                
                filtered_df = filtered_df[filtered_df['Gain/Loss'] >= min_gain]
                
                # Display filtered results
                st.dataframe(
                    filtered_df,
                    use_container_width=True,
                    hide_index=True
                )
                
                # Download buttons
                st.markdown("---")
                st.subheader("💾 Download Results")
                
                col1, col2 = st.columns(2)
                
                with col1:
                    # Download detailed results
                    csv_buffer = io.StringIO()
                    results_df.to_csv(csv_buffer, index=False)
                    csv_data = csv_buffer.getvalue()
                    
                    st.download_button(
                        label="📥 Download Detailed Trades CSV",
                        data=csv_data,
                        file_name=f"portfolio_analysis_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                        mime="text/csv",
                        help="Download complete trade-by-trade analysis"
                    )
                
                with col2:
                    # Download summary
                    summary_df = pd.DataFrame([summary])
                    summary_csv = io.StringIO()
                    summary_df.to_csv(summary_csv, index=False)
                    summary_data = summary_csv.getvalue()
                    
                    st.download_button(
                        label="📊 Download Tax Summary CSV", 
                        data=summary_data,
                        file_name=f"tax_summary_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                        mime="text/csv",
                        help="Download tax calculation summary"
                    )
                
                # Additional insights
                if len(results_df) > 0:
                    st.markdown("---")
                    st.subheader("📊 Portfolio Insights")
                    
                    col1, col2 = st.columns(2)
                    
                    with col1:
                        # Gain/Loss distribution by type
                        gain_dist = results_df.groupby('Type')['Gain/Loss'].sum()
                        st.bar_chart(gain_dist)
                        st.caption("Capital Gains Distribution (STCG vs LTCG)")
                    
                    with col2:
                        # Top performing stocks
                        stock_performance = results_df.groupby('Stock')['Gain/Loss'].sum().sort_values(ascending=False)
                        st.bar_chart(stock_performance.head(10))
                        st.caption("Top 10 Stocks by Total Gain/Loss")
            
            else:
                st.warning("⚠️ No trades could be matched. Please check your data format.")
        
        except Exception as e:
            st.error(f"❌ Error processing file: {str(e)}")
            st.markdown("""
            **Please check:**
            - CSV file format matches the required structure
            - All required columns are present
            - Date format is YYYY-MM-DD
            - Numeric values are valid
            - Type column contains only 'BUY' or 'SELL'
            """)
    
    else:
        # Landing page content
        st.markdown("---")
        st.subheader("🚀 Get Started")
        st.markdown("""
        1. **Prepare your CSV file** with the required format (see sidebar)
        2. **Upload the file** using the file uploader in the sidebar
        3. **Review the results** including STCG, LTCG, and GST calculations
        4. **Download the analysis** for your tax filing
        """)
        
        # Features highlight
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.markdown("""
            **🔥 Key Features:**
            - FIFO method calculation
            - Automatic STCG/LTCG classification
            - GST calculation on brokerage
            - Dividend income tracking
            """)
        
        with col2:
            st.markdown("""
            **📈 Supported:**
            - Equity transactions
            - Multiple stocks
            - Partial quantity matching
            - Date-based holding period
            """)
        
        with col3:
            st.markdown("""
            **💾 Export Options:**
            - Detailed trade analysis CSV
            - Tax summary CSV  
            - Ready for ITR filing
            - Professional formatting
            """)
    
    # Footer
    st.markdown("---")
    st.markdown("""
    <div style='text-align: center; color: #888;'>
        <p>Investor ITR & GST Calculator | Built with Streamlit</p>
        <p><small>⚠️ This tool is for informational purposes. Please consult a tax professional for official advice.</small></p>
    </div>
    """, unsafe_allow_html=True)


if __name__ == "__main__":
    main()