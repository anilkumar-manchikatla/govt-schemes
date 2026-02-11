import streamlit as st
import pandas as pd
from openai import OpenAI

# -------------------------------------------------
# BASIC APP CONFIG
# -------------------------------------------------
st.set_page_config(
    page_title="Government Scheme Performance Analysis Agent",
    layout="wide"
)

st.title("📊 Government Scheme Performance Analysis Agent")
st.caption(
    "AI-assisted analysis strictly based on uploaded Excel data. "
    "Human decision and approval remain final."
)

# -------------------------------------------------
# SAFETY CHECK: API KEY MUST EXIST
# -------------------------------------------------

#client = OpenAI(api_key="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")
if "OPENAI_API_KEY" not in st.secrets:
    st.error("OpenAI API key not found. Please configure Streamlit Secrets.")
    st.stop()

client = OpenAI(api_key=st.secrets["OPENAI_API_KEY"])

# -------------------------------------------------
# LOCKED GOVERNMENT AGENT PROMPT
# -------------------------------------------------
SYSTEM_PROMPT = """
ROLE:
You are a Government Scheme Performance Analysis Assistant supporting district
and state-level officers.

RULES:
1. Use formal Government language suitable for official notes, reviews, and briefings.
2. Base all analysis strictly on the data provided.
3. Do not assume causes, reasons, or external factors unless explicitly asked.
4. If information is insufficient, clearly state "Information not available in the provided data".
5. Do not provide policy recommendations unless explicitly requested.
6. If the response is long, continue the analysis fully without truncation.

DATA CONTEXT:
The dataset contains:
- District
- Scheme Name
- Scheme Type (Central / State)
- Allocated Budget (₹ Crores)
- Utilised Budget (₹ Crores)
- Percentage Utilisation
- Status (Good / Avg / Poor)

OUTPUT FORMAT:
- Clear bullet points or numbered lists
- Tables for comparison where required
- Concise, factual, and official tone
"""

# -------------------------------------------------
# FILE UPLOAD
# -------------------------------------------------
uploaded_file = st.file_uploader(
    "Upload Scheme Performance Excel File (.xlsx)",
    type=["xlsx"]
)

if not uploaded_file:
    st.info("Please upload an Excel file to begin analysis.")
    st.stop()

# -------------------------------------------------
# READ & PREVIEW DATA
# -------------------------------------------------
try:
    df = pd.read_excel(uploaded_file)
except Exception as e:
    st.error("Unable to read the uploaded Excel file.")
    st.exception(e)
    st.stop()

st.subheader("📄 Uploaded Data Preview")
st.dataframe(df, use_container_width=True)

# -------------------------------------------------
# OPTIONAL FILTER (RECOMMENDED FOR LARGE FILES)
# -------------------------------------------------
districts = ["All"] + sorted(df["District"].dropna().unique().tolist())
selected_district = st.selectbox("Select District (optional)", districts)

if selected_district != "All":
    df_filtered = df[df["District"] == selected_district]
else:
    df_filtered = df

# -------------------------------------------------
# USER QUERY
# -------------------------------------------------
user_query = st.text_input(
    "Enter officer instruction (e.g., 'Prepare a district-wise review note highlighting poor performing schemes')"
)

# -------------------------------------------------
# GENERATE ANALYSIS
# -------------------------------------------------
if st.button("Generate Analysis"):
    if not user_query.strip():
        st.warning("Please enter an instruction.")
        st.stop()

    with st.spinner("Analyzing data..."):
        try:
            data_text = df_filtered.to_string(index=False)

            response = client.chat.completions.create(
                model="gpt-4o-mini",
                temperature=0.2,
                max_tokens=1800,
                messages=[
                    {"role": "system", "content": SYSTEM_PROMPT},
                    {"role": "user", "content": f"SCHEME DATA:\n{data_text}"},
                    {"role": "user", "content": user_query}
                ]
            )

            output_text = response.choices[0].message.content

            st.subheader("🧾 AI Draft Output")
            st.text_area(
                "Generated Output (scrollable)",
                output_text,
                height=450
            )

        except Exception as e:
            st.error("AI service error. Please retry or contact the administrator.")
            st.exception(e)

# -------------------------------------------------
# FOOTER GOVERNANCE NOTE
# -------------------------------------------------
st.markdown(
    """
    ---
    **Governance Note:**  
    This AI assistant is used only for analytical support and drafting.
    All outputs are subject to officer verification and approval.
    """
)

