import streamlit as st
import pandas as pd
from io import BytesIO
from fpdf import FPDF
import os
from datetime import datetime
import re
import numpy as np

# ------------------ CONFIG ------------------
st.set_page_config(page_title="CRM Sales", layout="wide")
st.title("📊 CRM Sales")

# ------------------ DEBUG INFO ------------------
#st.write("✅ App is loading...")
#st.write(f"Current working directory: {os.getcwd()}")

# ------------------ 1. POWER BI DASHBOARD ------------------
st.subheader("📈 Power BI Dashboard (Live Embed)")

# OPTION 1: Hardcode your URL here (replace YOUR_URL_HERE with your actual embed URL)
POWERBI_EMBED_URL = "https://app.powerbi.com/reportEmbed?reportId=f35c07a6-66ff-4829-9612-873c9364caf5&autoAuth=true&ctid=604f1a96-cbe8-43f8-abbf-f8eaf5d85730"

# OPTION 2: Or let user input it
if not POWERBI_EMBED_URL:
    powerbi_url = st.text_input(
        "🔗 Paste your Power BI 'Publish to Web' embed URL here:",
        placeholder="https://app.powerbi.com/view?r=...",
        help="Get this from: File → Embed report → Publish to web (public) in Power BI Desktop"
    )
else:
    powerbi_url = POWERBI_EMBED_URL
    st.info(f"✅ Using saved Power BI embed URL")

if powerbi_url and powerbi_url.strip():
    try:
        st.markdown(f"""
        <iframe width="100%" height="600"
        src="{powerbi_url}"
        frameborder="0" allowFullScreen="true"></iframe>
        """, unsafe_allow_html=True)
        st.success("✅ Power BI dashboard loaded!")
        # Show the URL so you can copy it permanently
        if not POWERBI_EMBED_URL:
            with st.expander("💾 Save this URL permanently"):
                st.code(f'POWERBI_EMBED_URL = "{powerbi_url}"')
                st.caption("Copy the line above and paste it at line 18 of your app.py to avoid entering it each time.")
    except Exception as e:
        st.error(f"❌ Error loading dashboard: {e}")
else:
    st.info("""
    **📖 How to get your embed URL (FREE METHOD):**
    
    1. Open your report in **Power BI Desktop**
    2. Click **File → Embed report → Publish to web (public)**
    3. Click **Create embed code** and accept terms
    4. Copy the **URL** from the iframe (looks like `https://app.powerbi.com/view?r=...`)
    5. Paste it in the box above ⬆️
    
    ⚠️ **Important:** This makes your dashboard publicly viewable by anyone with the link.
    
    **Alternative:** If "Publish to Web" is disabled, you'll need to:
    - Contact your IT admin to enable it, OR
    - Use screenshots instead (export images) or secure embedding with Power BI Service
    """)

st.caption("💡 Once you have the URL, paste it in the code at line 18 to make it permanent.")

# ------------------ 2. LOAD MULTIPLE DATASETS ------------------
@st.cache_data
def load_datasets():
    """Load datasets with error handling for each file"""
    data = {}
    dataset_files = {
        "Accounts": "Datasets/accounts.csv",
        "Products": "Datasets/products.csv",
        "Data_Dictionary": "Datasets/data_dictionary.csv",
        "Sales_Pipeline": "Datasets/sales_pipeline.csv",
        "Sales_Teams": "Datasets/sales_teams.csv"
    }
    
    for name, filepath in dataset_files.items():
        try:
            if os.path.exists(filepath):
                data[name] = pd.read_csv(filepath)
                st.success(f"✅ Loaded {name} from {filepath}")
            else:
                st.warning(f"⚠️ File not found: {filepath}")
                data[name] = pd.DataFrame()
        except Exception as e:
            st.error(f"❌ Error loading {name}: {e}")
            data[name] = pd.DataFrame()
    
    return data

# Load datasets
st.subheader("📂 Loading Datasets...")
data_dict = load_datasets()

# Check if Datasets folder exists
if not os.path.exists("Datasets"):
    st.error("❌ 'Datasets' folder not found! Please create it and add your CSV files.")
    st.info("""
    **Expected folder structure:**
    ```
    your_project/
    ├── app.py
    └── Datasets/
        ├── accounts.csv
        ├── data_dictionary.csv
        ├── products.csv
        ├── sales_pipeline.csv
        └── sales_teams.csv
    ```
    """)

# Display dataset overview
st.subheader("🗂️ Datasets Overview")
for name, df in data_dict.items():
    if not df.empty:
        st.write(f"**{name} Dataset** — {len(df)} rows × {len(df.columns)} columns")
        with st.expander(f"View {name} Data (first 5 rows)"):
            st.dataframe(df.head())
    else:
        st.write(f"**{name} Dataset** — No data available")

st.divider()

# ------------------ 2.5 INTERACTIVE CHARTS ------------------
st.subheader("📊 Interactive Data Visualizations")

# Add option to show/hide visualizations
show_viz = st.checkbox("📊 Show Visualizations", value=False, help="Check this to load charts (may take a moment)")

if show_viz and (not data_dict['Products'].empty or not data_dict['Sales_Pipeline'].empty or not data_dict['Accounts'].empty):
    
    tab1, tab2, tab3 = st.tabs(["📈 Sales Pipeline", "💰 Products", "🏢 Accounts"])
    
    with tab1:
        if not data_dict['Sales_Pipeline'].empty:
            df_pipeline = data_dict['Sales_Pipeline']
            
            col1, col2 = st.columns(2)
            
            with col1:
                st.markdown("#### Deals by Stage")
                if 'deal_stage' in df_pipeline.columns:
                    stage_counts = df_pipeline['deal_stage'].value_counts().head(8)
                    st.bar_chart(stage_counts, height=300)
                else:
                    st.info("💡 Column 'deal_stage' not found")
            
            with col2:
                st.markdown("#### Top 10 Sales Agents")
                if 'sales_agent' in df_pipeline.columns:
                    agent_counts = df_pipeline['sales_agent'].value_counts().head(10)
                    st.bar_chart(agent_counts, height=300)
                else:
                    st.info("💡 Column 'sales_agent' not found")
        else:
            st.warning("⚠️ Sales Pipeline dataset is empty")
    
    with tab2:
        if not data_dict['Products'].empty:
            df_products = data_dict['Products']
            
            col1, col2 = st.columns(2)
            
            with col1:
                st.markdown("#### Products by Series")
                if 'series' in df_products.columns:
                    series_counts = df_products['series'].value_counts().head(8)
                    st.bar_chart(series_counts, height=300)
                else:
                    st.info("💡 Column 'series' not found")
            
            with col2:
                st.markdown("#### Product Count Summary")
                st.metric("Total Products", len(df_products))
                if 'sales_price' in df_products.columns:
                    st.metric("Avg Price", f"${df_products['sales_price'].mean():,.2f}")
                    st.metric("Max Price", f"${df_products['sales_price'].max():,.2f}")
        else:
            st.warning("⚠️ Products dataset is empty")
    
    with tab3:
        if not data_dict['Accounts'].empty:
            df_accounts = data_dict['Accounts']
            
            col1, col2 = st.columns(2)
            
            with col1:
                st.markdown("#### Accounts by Sector")
                if 'sector' in df_accounts.columns:
                    sector_counts = df_accounts['sector'].value_counts().head(8)
                    st.bar_chart(sector_counts, height=300)
                else:
                    st.info("💡 Column 'sector' not found")
            
            with col2:
                st.markdown("#### Account Summary")
                st.metric("Total Accounts", len(df_accounts))
                if 'revenue' in df_accounts.columns:
                    st.metric("Total Revenue", f"${df_accounts['revenue'].sum():,.0f}")
                    st.metric("Avg Revenue", f"${df_accounts['revenue'].mean():,.0f}")
        else:
            st.warning("⚠️ Accounts dataset is empty")
else:
    if not show_viz:
        st.info("👆 Check the box above to view interactive charts")
    else:
        st.warning("⚠️ No data available for visualizations")

st.divider()

# ------------------ 3. KPI SUMMARY ------------------
st.subheader("📊 Key Performance Indicators")

col1, col2, col3, col4, col5 = st.columns(5)

# Calculate KPIs from actual data
total_accounts = len(data_dict['Accounts']) if not data_dict['Accounts'].empty else 0
total_products = len(data_dict['Products']) if not data_dict['Products'].empty else 0
total_data_dict = len(data_dict['Data_Dictionary']) if not data_dict['Data_Dictionary'].empty else 0
total_sales_pipeline = len(data_dict['Sales_Pipeline']) if not data_dict['Sales_Pipeline'].empty else 0
total_sales_teams = len(data_dict['Sales_Teams']) if not data_dict['Sales_Teams'].empty else 0

col1.metric("🏢 Accounts Records", f"{total_accounts:,}")
col2.metric("📦 Products Records", f"{total_products:,}")
col3.metric("📋 Data Dictionary Fields", f"{total_data_dict:,}")
col4.metric("💼 Sales Pipeline Records", f"{total_sales_pipeline:,}")
col5.metric("👥 Sales Teams Records", f"{total_sales_teams:,}")

st.divider()

# ------------------ 4. CHATBOT (IMPROVED WITH DATA UNDERSTANDING) ------------------
st.subheader("💬 BI Assistant - Dataset & Power BI Expert")

#st.info("💡 Ask questions like: 'Products with series GTX' or 'Sales agent with biggest close value'")

# Initialize chat history
if 'chat_history' not in st.session_state:
    st.session_state.chat_history = []

def find_dataset(question):
    """Find dataset mentioned in question - handles underscores and variations"""
    q = question.lower().replace('_', ' ').replace('-', ' ')
    
    for name, df in data_dict.items():
        if df.empty:
            continue
        # Check multiple variations
        name_variations = [
            name.lower(),
            name.lower().replace('_', ' '),
            name.lower().replace('_', ''),
            name.lower().split('_')[0]  # First word only
        ]
        for variation in name_variations:
            if variation in q:
                return name, df
    return None, None

def find_column_fuzzy(df, search_terms):
    """Find column by fuzzy matching"""
    if df is None or df.empty:
        return None
    for term in search_terms:
        for col in df.columns:
            if term.lower() in col.lower().replace('_', ' '):
                return col
    return None

def generate_response(question):
    """Enhanced chatbot"""
    q = question.lower().strip()
    
    # 1. TOP/BIGGEST/HIGHEST - CHECK THIS FIRST! (before filter queries)
    if any(word in q for word in ['biggest', 'highest', 'top', 'largest', 'most', 'maximum', 'best']):
        
        # Find dataset
        dataset_name, target_df = find_dataset(q)
        
        # If no dataset explicitly mentioned, try to infer from context
        if target_df is None:
            if 'agent' in q:
                dataset_name, target_df = 'Sales_Pipeline', data_dict.get('Sales_Pipeline', pd.DataFrame())
            elif 'product' in q:
                dataset_name, target_df = 'Products', data_dict.get('Products', pd.DataFrame())
            elif 'account' in q:
                dataset_name, target_df = 'Accounts', data_dict.get('Accounts', pd.DataFrame())
        
        if target_df is not None and not target_df.empty:
            # Find grouping column
            group_keywords = ['agent', 'account', 'product', 'team', 'company', 'sector', 'office', 'manager']
            group_column = None
            for keyword in group_keywords:
                if keyword in q:
                    group_column = find_column_fuzzy(target_df, [keyword, 'sales ' + keyword, 'sales_' + keyword, 'regional ' + keyword])
                    if group_column:
                        break
            
            # Find measure column - prioritize close_value and deal_value
            measure_column = None
            numeric_cols = target_df.select_dtypes(include=[np.number]).columns.tolist()
            
            # First, look for specific close/deal value columns
            priority_columns = ['close_value', 'close value', 'deal_value', 'deal value', 'close', 'deal', 'value']
            for col_name in priority_columns:
                measure_column = find_column_fuzzy(target_df, [col_name])
                if measure_column and measure_column in numeric_cols:
                    break
            
            # If still not found, search by keywords in question
            if not measure_column:
                measure_keywords = ['value', 'revenue', 'sales', 'amount', 'price']
                for keyword in measure_keywords:
                    if keyword in q:
                        measure_column = find_column_fuzzy(target_df, [keyword])
                        if measure_column and measure_column in numeric_cols:
                            break
            
            # Last resort: use first numeric column
            if not measure_column and numeric_cols:
                measure_column = numeric_cols[0]
            
            if group_column and measure_column:
                try:
                    # Check if question asks for single biggest or aggregated totals
                    is_single_biggest = 'biggest' in q or 'largest' in q or 'highest' in q or any(word in q for word in ['with biggest', 'with largest', 'with highest', 'with most'])
                    
                    if is_single_biggest and not any(word in q for word in ['total', 'sum', 'all']):
                        # Find the single record with max value
                        max_idx = target_df[measure_column].idxmax()
                        max_row = target_df.loc[max_idx]
                        agent_name = max_row[group_column]
                        max_value = max_row[measure_column]
                        
                        # Simple direct answer
                        return f"{agent_name} with {max_value:,.0f} {measure_column}"
                    else:
                        # Aggregate by summing all values per group
                        num_results = 10
                        numbers = re.findall(r'\d+', q)
                        if numbers:
                            num_results = min(int(numbers[0]), 50)
                        
                        result = target_df.groupby(group_column)[measure_column].sum().sort_values(ascending=False).head(num_results)
                        
                        result_df = pd.DataFrame({
                            group_column: result.index,
                            f'Total {measure_column}': result.values
                        })
                        
                        return (
                            f"🏆 **Top {len(result_df)} {dataset_name} by total {measure_column}:**",
                            result_df
                        )
                except Exception as e:
                    return f"⚠️ Error: {str(e)}\n\nAvailable columns: {', '.join(target_df.columns)}"
            else:
                return f"⚠️ Need both grouping and measure columns.\n\n**Available columns in {dataset_name}:** {', '.join(target_df.columns)}\n**Numeric columns:** {', '.join(numeric_cols)}"
    
    # 2. FILTER QUERIES - "products with series GTX" (moved AFTER top/biggest check)
    if any(word in q for word in ['with', 'where', 'containing', 'like', 'having', 'give me']) and not any(word in q for word in ['biggest', 'highest', 'top', 'largest', 'most']):
        
        # Find dataset
        dataset_name, target_df = find_dataset(q)
        
        if target_df is not None and not target_df.empty:
            # Extract filter column and value
            filter_column = None
            filter_value = None
            
            # Try multiple patterns
            patterns = [
                r'with\s+(\w+)\s+([\w]+)',          # "with series GTX"
                r'where\s+(\w+)\s+(?:is|=)\s+([\w]+)',  # "where status is won"
                r'(\w+)\s+(?:is|=)\s+([\w]+)',      # "series is GTX"
                r'give\s+me\s+\w+\s+with\s+(\w+)\s+([\w]+)',  # "give me products with series GTX"
            ]
            
            for pattern in patterns:
                match = re.search(pattern, q)
                if match:
                    potential_col = match.group(1)
                    potential_val = match.group(2)
                    filter_column = find_column_fuzzy(target_df, [potential_col])
                    if filter_column:
                        filter_value = potential_val
                        break
            
            # If patterns failed, try keyword detection
            if not filter_column:
                keywords = ['series', 'status', 'stage', 'office', 'sector', 'product', 'account', 
                           'deal', 'stage', 'agent', 'team', 'regional']
                for keyword in keywords:
                    if keyword in q:
                        filter_column = find_column_fuzzy(target_df, [keyword])
                        if filter_column:
                            # Extract value after keyword
                            words = q.split()
                            try:
                                for i, word in enumerate(words):
                                    if keyword in word and i + 1 < len(words):
                                        filter_value = words[i + 1]
                                        break
                            except:
                                pass
                            break
            
            if filter_column and filter_value:
                try:
                    filtered_df = target_df[
                        target_df[filter_column].astype(str).str.lower().str.contains(filter_value.lower(), na=False)
                    ]
                    
                    if not filtered_df.empty:
                        return (
                            f"🔍 **Found {len(filtered_df)} {dataset_name} where {filter_column} contains '{filter_value}':**",
                            filtered_df
                        )
                    else:
                        unique_vals = target_df[filter_column].dropna().unique()[:10]
                        return f"❌ No records found. Available {filter_column} values: {', '.join(map(str, unique_vals))}"
                except Exception as e:
                    return f"⚠️ Error filtering: {str(e)}"
            else:
                return f"⚠️ Couldn't find filter column in {dataset_name}. Available columns: {', '.join(target_df.columns)}"
    
    # 2. TOP/BIGGEST/HIGHEST - "sales agent with biggest close value"
    if any(word in q for word in ['biggest', 'highest', 'top', 'largest', 'most', 'maximum', 'best']):
        
        # Find dataset
        dataset_name, target_df = find_dataset(q)
        
        # If no dataset explicitly mentioned, try to infer from context
        if target_df is None:
            if 'agent' in q:
                dataset_name, target_df = 'Sales_Pipeline', data_dict.get('Sales_Pipeline', pd.DataFrame())
            elif 'product' in q:
                dataset_name, target_df = 'Products', data_dict.get('Products', pd.DataFrame())
            elif 'account' in q:
                dataset_name, target_df = 'Accounts', data_dict.get('Accounts', pd.DataFrame())
        
        if target_df is not None and not target_df.empty:
            # Find grouping column
            group_keywords = ['agent', 'account', 'product', 'team', 'company', 'sector', 'office', 'manager']
            group_column = None
            for keyword in group_keywords:
                if keyword in q:
                    group_column = find_column_fuzzy(target_df, [keyword, 'sales ' + keyword, 'sales_' + keyword, 'regional ' + keyword])
                    if group_column:
                        break
            
            # Find measure column - prioritize close_value and deal_value
            measure_column = None
            numeric_cols = target_df.select_dtypes(include=[np.number]).columns.tolist()
            
            # First, look for specific close/deal value columns
            priority_columns = ['close_value', 'close value', 'deal_value', 'deal value', 'close', 'deal', 'value']
            for col_name in priority_columns:
                measure_column = find_column_fuzzy(target_df, [col_name])
                if measure_column and measure_column in numeric_cols:
                    break
            
            # If still not found, search by keywords in question
            if not measure_column:
                measure_keywords = ['value', 'revenue', 'sales', 'amount', 'price']
                for keyword in measure_keywords:
                    if keyword in q:
                        measure_column = find_column_fuzzy(target_df, [keyword])
                        if measure_column and measure_column in numeric_cols:
                            break
            
            # Last resort: use first numeric column
            if not measure_column and numeric_cols:
                measure_column = numeric_cols[0]
            
            if group_column and measure_column:
                try:
                    # Check if question asks for single biggest or aggregated totals
                    is_single_biggest = 'biggest' in q or 'largest' in q or 'highest' in q or any(word in q for word in ['with biggest', 'with largest', 'with highest', 'with most'])
                    
                    if is_single_biggest and not any(word in q for word in ['total', 'sum', 'all']):
                        # Find the single record with max value
                        max_idx = target_df[measure_column].idxmax()
                        max_row = target_df.loc[max_idx]
                        agent_name = max_row[group_column]
                        max_value = max_row[measure_column]
                        
                        # Simple direct answer
                        return f"{agent_name} with {max_value:,.0f} {measure_column}"
                    else:
                        # Aggregate by summing all values per group
                        num_results = 10
                        numbers = re.findall(r'\d+', q)
                        if numbers:
                            num_results = min(int(numbers[0]), 50)
                        
                        result = target_df.groupby(group_column)[measure_column].sum().sort_values(ascending=False).head(num_results)
                        
                        result_df = pd.DataFrame({
                            group_column: result.index,
                            f'Total {measure_column}': result.values
                        })
                        
                        return (
                            f"🏆 **Top {len(result_df)} {dataset_name} by total {measure_column}:**",
                            result_df
                        )
                except Exception as e:
                    return f"⚠️ Error: {str(e)}\n\nAvailable columns: {', '.join(target_df.columns)}"
            else:
                return f"⚠️ Need both grouping and measure columns.\n\n**Available columns in {dataset_name}:** {', '.join(target_df.columns)}\n**Numeric columns:** {', '.join(numeric_cols)}"
    
    # 3. BOTTOM/LOWEST
    if any(word in q for word in ['smallest', 'lowest', 'bottom', 'minimum', 'worst', 'least']):
        
        dataset_name, target_df = find_dataset(q)
        
        if target_df is not None and not target_df.empty:
            group_keywords = ['agent', 'account', 'product', 'team', 'company']
            group_column = None
            for keyword in group_keywords:
                if keyword in q:
                    group_column = find_column_fuzzy(target_df, [keyword, 'sales_' + keyword])
                    if group_column:
                        break
            
            measure_keywords = ['value', 'revenue', 'sales', 'amount', 'price']
            measure_column = None
            numeric_cols = target_df.select_dtypes(include=[np.number]).columns.tolist()
            
            for keyword in measure_keywords:
                if keyword in q:
                    measure_column = find_column_fuzzy(target_df, [keyword])
                    if measure_column and measure_column in numeric_cols:
                        break
            
            if not measure_column and numeric_cols:
                measure_column = numeric_cols[0]
            
            if group_column and measure_column:
                try:
                    num_results = 10
                    result = target_df.groupby(group_column)[measure_column].sum().sort_values(ascending=True).head(num_results)
                    
                    result_df = pd.DataFrame({
                        group_column: result.index,
                        f'Total {measure_column}': result.values
                    })
                    
                    return (
                        f"📉 **Bottom {len(result_df)} {dataset_name} by {measure_column}:**",
                        result_df
                    )
                except Exception as e:
                    return f"⚠️ Error: {str(e)}"
    
    # 4. COLUMNS
    if 'column' in q or 'field' in q:
        dataset_name, target_df = find_dataset(q)
        if target_df is not None:
            return f"📋 **{dataset_name} Columns:**\n\n{', '.join(target_df.columns)}"
        
        # Show all if no specific dataset
        response = "📋 **All Dataset Columns:**\n\n"
        for name, df in data_dict.items():
            if not df.empty:
                response += f"**{name}:** {', '.join(df.columns)}\n\n"
        return response
    
    # 5. COUNT/ROWS
    if any(word in q for word in ['how many', 'count', 'records', 'rows', 'total']):
        dataset_name, target_df = find_dataset(q)
        if target_df is not None:
            return f"📊 **{dataset_name}:** {len(target_df):,} records"
        
        # Show all counts
        response = "📊 **Record Counts:**\n\n"
        total = 0
        for name, df in data_dict.items():
            if not df.empty:
                response += f"- **{name}**: {len(df):,} records\n"
                total += len(df)
        response += f"\n**Total:** {total:,} records"
        return response
    
    # 6. SHOW/PREVIEW/LIST
    if any(word in q for word in ['show', 'display', 'preview', 'list', 'view', 'see', 'give me']):
        dataset_name, target_df = find_dataset(q)
        if target_df is not None:
            num_rows = 10
            numbers = re.findall(r'\d+', q)
            if numbers:
                num_rows = min(int(numbers[0]), len(target_df))
            return (f"📄 **{dataset_name} ({num_rows} of {len(target_df)} rows):**", target_df.head(num_rows))
        
        return f"Please specify dataset. Available: {', '.join([n for n, df in data_dict.items() if not df.empty])}"
    
    # 7. STATISTICS
    if any(word in q for word in ['statistic', 'summary', 'describe', 'stats']):
        dataset_name, target_df = find_dataset(q)
        if target_df is not None:
            return (f"📈 **{dataset_name} Statistics:**", target_df.describe())
        return "Please specify which dataset"
    
    # 8. POWER BI
    if 'power bi' in q or 'powerbi' in q or 'kpi' in q or 'dax' in q:
        if 'kpi' in q or 'measure' in q:
            return """📊 **Creating KPIs in Power BI:**

1. Modeling → New Measure
2. Write DAX: `Total = SUM(Table[Column])`
3. Use Card visual
4. Add formatting

**Common DAX:**
- `SUM(Table[Column])`
- `AVERAGE(Table[Column])`
- `COUNT(Table[Column])`"""
        
        if 'dax' in q:
            return """📐 **DAX Formulas:**
- `Total = SUM(Table[Column])`
- `Avg = AVERAGE(Table[Column])`
- `YTD = TOTALYTD(SUM(Sales[Amount]), Dates[Date])`"""
        
        if 'publish' in q or 'embed' in q:
            return """🌐 **Publishing:**
Free: File → Publish to web (public)
Pro: File → Publish to Power BI Service"""
        
        return "💡 I can help with: KPIs, DAX, publishing"
    
    # DEFAULT HELP
    available = [n for n, df in data_dict.items() if not df.empty]
    return f"""🤖 **I can help with:**

**🔍 Filter:**
- "Products with series GTX"
- "Sales pipeline where stage is won"

**🏆 Rankings:**
- "Sales agent with biggest close value"
- "Top 10 products"

**📊 Info:**
- "Show me Products"
- "How many Accounts?"
- "Products columns"
- "Sales pipeline statistics"

**📈 Power BI:**
- "Create KPI"
- "DAX formulas"

**Available datasets:** {', '.join(available)}

Type your question naturally!"""

# Chat input
question = st.text_input("Ask a question:", 
                        key="question_input",
                        placeholder="e.g., Products with series GTX")

if question:
    st.session_state.chat_history.append({"role": "user", "content": question})
    
    response = generate_response(question)
    
    if isinstance(response, tuple):
        text_response, df_response = response
        st.session_state.chat_history.append({"role": "assistant", "content": text_response})
        st.write(text_response)
        st.dataframe(df_response, use_container_width=True)
    else:
        st.session_state.chat_history.append({"role": "assistant", "content": response})
        st.markdown(response)

# Chat history
if len(st.session_state.chat_history) > 2:
    with st.expander("💬 Chat History"):
        for msg in st.session_state.chat_history[:-2]:
            if msg["role"] == "user":
                st.write(f"**You:** {msg['content']}")
            else:
                content = msg['content'][:200] + "..." if len(msg['content']) > 200 else msg['content']
                st.write(f"**Assistant:** {content}")

if st.button("🗑️ Clear Chat"):
    st.session_state.chat_history = []
    st.rerun()

st.divider()

# ------------------ 7. MACHINE LEARNING - RANDOM FOREST ------------------
st.subheader("🤖 Machine Learning - Sales Prediction Model")

st.info("💡 Train a Random Forest model to predict deal outcomes or close values")

# Check if we have Sales_Pipeline data
if not data_dict['Sales_Pipeline'].empty:
    df_ml = data_dict['Sales_Pipeline'].copy()
    
    # ML Model Type Selection
    ml_task = st.radio(
        "Select Prediction Task:",
        ["Predict Deal Stage", "Predict Close Value"],
        horizontal=True
    )
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        if ml_task == "Predict Deal Stage":
            st.markdown("### Classification Model")
            st.write("Predict which stage a deal will reach based on features")
            
            # Check if required columns exist
            required_cols = ['deal_stage', 'sales_agent', 'close_value', 'account']
            missing_cols = [col for col in required_cols if col not in df_ml.columns]
            
            if missing_cols:
                st.error(f"❌ Missing required columns: {', '.join(missing_cols)}")
                st.write(f"Available columns: {', '.join(df_ml.columns)}")
            else:
                if st.button("🚀 Train Classification Model", type="primary"):
                    with st.spinner("Training Random Forest model..."):
                        try:
                            from sklearn.ensemble import RandomForestClassifier
                            from sklearn.model_selection import train_test_split
                            from sklearn.preprocessing import LabelEncoder
                            from sklearn.metrics import accuracy_score, classification_report
                            
                            # Prepare data
                            df_clean = df_ml.dropna(subset=['deal_stage', 'sales_agent', 'close_value'])
                            
                            # Encode categorical variables
                            le_agent = LabelEncoder()
                            le_stage = LabelEncoder()
                            
                            df_clean['agent_encoded'] = le_agent.fit_transform(df_clean['sales_agent'])
                            df_clean['stage_encoded'] = le_stage.fit_transform(df_clean['deal_stage'])
                            
                            # Features and target
                            X = df_clean[['agent_encoded', 'close_value']].values
                            y = df_clean['stage_encoded'].values
                            
                            # Split data
                            X_train, X_test, y_train, y_test = train_test_split(
                                X, y, test_size=0.2, random_state=42
                            )
                            
                            # Train Random Forest
                            rf_model = RandomForestClassifier(
                                n_estimators=100,
                                max_depth=10,
                                random_state=42,
                                n_jobs=-1
                            )
                            rf_model.fit(X_train, y_train)
                            
                            # Predictions
                            y_pred = rf_model.predict(X_test)
                            accuracy = accuracy_score(y_test, y_pred)
                            
                            # Display results
                            st.success(f"✅ Model trained successfully!")
                            
                            col_a, col_b, col_c = st.columns(3)
                            col_a.metric("Accuracy", f"{accuracy*100:.1f}%")
                            col_b.metric("Training Samples", len(X_train))
                            col_c.metric("Test Samples", len(X_test))
                            
                            # Feature importance
                            st.markdown("#### Feature Importance")
                            importance_df = pd.DataFrame({
                                'Feature': ['Sales Agent', 'Close Value'],
                                'Importance': rf_model.feature_importances_
                            }).sort_values('Importance', ascending=False)
                            
                            st.bar_chart(importance_df.set_index('Feature'))
                            
                            # Sample predictions
                            st.markdown("#### Sample Predictions")
                            sample_results = pd.DataFrame({
                                'Actual Stage': le_stage.inverse_transform(y_test[:10]),
                                'Predicted Stage': le_stage.inverse_transform(y_pred[:10])
                            })
                            st.dataframe(sample_results, use_container_width=True)
                            
                        except ImportError:
                            st.error("❌ scikit-learn not installed. Run: pip install scikit-learn")
                        except Exception as e:
                            st.error(f"❌ Error training model: {str(e)}")
        
        else:  # Predict Close Value
            st.markdown("### Regression Model")
            st.write("Predict the close value of deals based on features")
            
            required_cols = ['close_value', 'sales_agent', 'deal_stage']
            missing_cols = [col for col in required_cols if col not in df_ml.columns]
            
            if missing_cols:
                st.error(f"❌ Missing required columns: {', '.join(missing_cols)}")
            else:
                if st.button("🚀 Train Regression Model", type="primary"):
                    with st.spinner("Training Random Forest model..."):
                        try:
                            from sklearn.ensemble import RandomForestRegressor
                            from sklearn.model_selection import train_test_split
                            from sklearn.preprocessing import LabelEncoder
                            from sklearn.metrics import mean_absolute_error, r2_score
                            
                            # Prepare data
                            df_clean = df_ml.dropna(subset=['close_value', 'sales_agent', 'deal_stage'])
                            df_clean = df_clean[df_clean['close_value'] > 0]  # Remove zero values
                            
                            # Encode categorical variables
                            le_agent = LabelEncoder()
                            le_stage = LabelEncoder()
                            
                            df_clean['agent_encoded'] = le_agent.fit_transform(df_clean['sales_agent'])
                            df_clean['stage_encoded'] = le_stage.fit_transform(df_clean['deal_stage'])
                            
                            # Features and target
                            X = df_clean[['agent_encoded', 'stage_encoded']].values
                            y = df_clean['close_value'].values
                            
                            # Split data
                            X_train, X_test, y_train, y_test = train_test_split(
                                X, y, test_size=0.2, random_state=42
                            )
                            
                            # Train Random Forest
                            rf_model = RandomForestRegressor(
                                n_estimators=100,
                                max_depth=10,
                                random_state=42,
                                n_jobs=-1
                            )
                            rf_model.fit(X_train, y_train)
                            
                            # Predictions
                            y_pred = rf_model.predict(X_test)
                            mae = mean_absolute_error(y_test, y_pred)
                            r2 = r2_score(y_test, y_pred)
                            
                            # Display results
                            st.success(f"✅ Model trained successfully!")
                            
                            col_a, col_b, col_c = st.columns(3)
                            col_a.metric("R² Score", f"{r2:.3f}")
                            col_b.metric("Mean Abs Error", f"${mae:,.0f}")
                            col_c.metric("Samples", len(X_train))
                            
                            # Feature importance
                            st.markdown("#### Feature Importance")
                            importance_df = pd.DataFrame({
                                'Feature': ['Sales Agent', 'Deal Stage'],
                                'Importance': rf_model.feature_importances_
                            }).sort_values('Importance', ascending=False)
                            
                            st.bar_chart(importance_df.set_index('Feature'))
                            
                            # Sample predictions
                            st.markdown("#### Sample Predictions vs Actual")
                            sample_results = pd.DataFrame({
                                'Actual Value': y_test[:10],
                                'Predicted Value': y_pred[:10],
                                'Difference': y_test[:10] - y_pred[:10]
                            })
                            st.dataframe(sample_results.style.format({
                                'Actual Value': '${:,.0f}',
                                'Predicted Value': '${:,.0f}',
                                'Difference': '${:,.0f}'
                            }), use_container_width=True)
                            
                        except ImportError:
                            st.error("❌ scikit-learn not installed. Run: pip install scikit-learn")
                        except Exception as e:
                            st.error(f"❌ Error training model: {str(e)}")
    
    with col2:
        st.markdown("### Model Info")
        st.info("""
        **Random Forest** is an ensemble learning method that:
        
        ✅ Handles non-linear relationships
        ✅ Works with categorical data
        ✅ Provides feature importance
        ✅ Resistant to overfitting
        
        **Parameters:**
        - 100 decision trees
        - Max depth: 10
        - 80/20 train-test split
        """)
        
        st.markdown("### Tips")
        st.success("""
        📊 **For best results:**
        - More data = better predictions
        - Clean data = higher accuracy
        - Feature engineering helps
        """)

else:
    st.warning("⚠️ Sales Pipeline dataset required for ML models")
    st.info("Load the Sales_Pipeline.csv file to use machine learning features")

st.divider()

# ------------------ 5. PDF REPORT GENERATION (FIXED) ------------------

class StyledPDF(FPDF):
    def header(self):
        # Title block with background
        self.set_fill_color(40, 116, 166)  # blue-ish
        self.rect(0, 0, self.w, 20, 'F')
        self.set_xy(10, 6)
        self.set_font('Arial', 'B', 14)
        self.set_text_color(255, 255, 255)
        self.cell(0, 10, 'Business Intelligence Report', align='C')
        self.ln(10)

    def footer(self):
        self.set_y(-15)
        self.set_font('Arial', 'I', 8)
        self.set_text_color(100, 100, 100)
        ts = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        self.cell(0, 10, f'Generated on {ts} - Page {self.page_no()}', align='C')


def safe_truncate(text, max_length=80):
    """Safely truncate text to avoid rendering issues"""
    if len(text) > max_length:
        return text[:max_length] + "..."
    return text


def dataframe_to_table_lines(df, max_rows=10):
    """Create a simple table-like representation for the PDF"""
    lines = []
    cols = list(df.columns)
    
    # Split columns into chunks if too many
    if len(cols) > 8:
        col_preview = ", ".join(cols[:8]) + f"... ({len(cols)-8} more)"
    else:
        col_preview = ", ".join(cols)
    
    lines.append(f'Total Rows: {len(df):,}')
    lines.append(f'Total Columns: {len(cols)}')
    lines.append(f'Column Names: {col_preview}')
    
    return lines


def generate_pdf(data_dict):
    """Generate a beautified PDF report with proper error handling"""
    pdf = StyledPDF()
    pdf.set_auto_page_break(auto=True, margin=15)
    pdf.add_page()
    pdf.set_left_margin(15)
    pdf.set_right_margin(15)
    
    # Introduction
    pdf.set_font('Arial', 'B', 12)
    pdf.set_text_color(40, 40, 40)
    pdf.cell(0, 10, 'Dataset Summary Report', ln=1)
    pdf.ln(5)
    
    # Process each dataset
    for name, df in data_dict.items():
        if not df.empty:
            # Section header
            pdf.set_fill_color(240, 240, 240)
            pdf.set_font('Arial', 'B', 11)
            pdf.set_text_color(10, 10, 10)
            pdf.cell(0, 8, f'{name} Dataset', ln=1, fill=True)
            pdf.ln(2)

            # Summary information
            pdf.set_font('Arial', '', 10)
            pdf.set_text_color(60, 60, 60)
            
            lines = dataframe_to_table_lines(df)
            for line in lines:
                # Use safe truncation for long lines
                safe_line = safe_truncate(line, 90)
                # Add indent by adjusting x position, then write line
                x_pos = pdf.get_x()
                pdf.set_x(x_pos + 10)
                pdf.multi_cell(0, 6, safe_line)
                pdf.set_x(x_pos)  # Reset x position
            
            pdf.ln(3)
        else:
            # Empty dataset
            pdf.set_font('Arial', 'I', 10)
            pdf.set_text_color(150, 150, 150)
            pdf.cell(0, 6, f'{name} Dataset: No data available', ln=1)
            pdf.ln(2)
    
    # Overall summary section
    pdf.ln(5)
    pdf.set_font('Arial', 'B', 12)
    pdf.set_text_color(40, 40, 40)
    pdf.cell(0, 10, 'Overall Summary', ln=1)
    pdf.ln(2)
    
    pdf.set_font('Arial', '', 10)
    pdf.set_text_color(60, 60, 60)
    
    loaded_count = sum(1 for df in data_dict.values() if not df.empty)
    total_rows = sum(len(df) for df in data_dict.values() if not df.empty)
    total_cols = sum(len(df.columns) for df in data_dict.values() if not df.empty)
    
    summary_lines = [
        f'Total Datasets Loaded: {loaded_count}',
        f'Total Records: {total_rows:,}',
        f'Total Columns: {total_cols}'
    ]
    
    for line in summary_lines:
        x_pos = pdf.get_x()
        pdf.set_x(x_pos + 10)
        pdf.cell(0, 6, line, ln=1)
        pdf.set_x(x_pos)
    
    # Footer note
    pdf.ln(10)
    pdf.set_font('Arial', 'I', 9)
    pdf.set_text_color(120, 120, 120)
    pdf.multi_cell(0, 5, 'This report provides a high-level overview of all loaded datasets. For detailed analysis, please refer to the interactive dashboard.')
    
    # Return PDF as bytes
    output = pdf.output(dest='S')
    # Handle both old and new fpdf versions
    if isinstance(output, (bytes, bytearray)):
        return bytes(output)
    else:
        return output.encode('latin-1')


# Usage in Streamlit
st.subheader("📄 Download Business Summary Report")

if st.button("Generate PDF Report"):
    try:
        pdf_data = generate_pdf(data_dict)
        st.download_button(
            label="📥 Download PDF Summary",
            data=pdf_data,
            file_name="BI_Summary_Report.pdf",
            mime="application/pdf"
        )
        st.success("✅ PDF generated successfully!")
    except Exception as e:
        st.error(f"❌ Error generating PDF: {e}")
        # More detailed error information for debugging
        st.exception(e)

st.divider()

# ------------------ 6. FEEDBACK SECTION ------------------
st.subheader("📝 Feedback")
feedback = st.text_area("Leave your feedback:")
if st.button("Submit Feedback"):
    if feedback.strip():
        try:
            with open("feedback.txt", "a", encoding="utf-8") as f:
                f.write(f"{feedback}\n{'='*50}\n")
            st.success("✅ Feedback saved! Thank you.")
        except Exception as e:
            st.error(f"❌ Error saving feedback: {e}")
    else:
        st.warning("⚠️ Please enter some feedback before submitting.")

# ------------------ SIDEBAR INFO ------------------
st.sidebar.title("ℹ️ About")
st.sidebar.info("""
This BI Dashboard displays:
- Power BI Reports
- Multiple Dataset Analysis  
- KPI Metrics
- AI Assistant (dataset-aware)
- PDF Report Generation
""")

st.sidebar.title("📁 Dataset Structure")
for name, df in data_dict.items():
    if not df.empty:
        st.sidebar.write(f"**{name}**: {len(df)} rows, {len(df.columns)} cols")
    else:
        st.sidebar.write(f"**{name}**: No data")

st.sidebar.success("🚀 Application is running!")
st.sidebar.write(f"📍 Working directory: {os.getcwd()}")