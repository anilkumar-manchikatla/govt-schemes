import streamlit as st
import pandas as pd
from openai import OpenAI

# ---------------------------------------
# STREAMLIT CONFIG
# ---------------------------------------
st.set_page_config(
    page_title="Government Scheme Analysis Agent",
    layout="wide"
)

st.title("📊 Government Scheme Performance Analysis Agent")
st.caption("AI-assisted analysis based strictly on uploaded Excel data. Human decision remains final.")

# ---------------------------------------
# OPENAI CLIENT (API KEY FROM STREAMLIT SECRETS)
# ---------------------------------------
client = OpenAI(api_key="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")

# ---------------------------------------
# FIXED GOVT AGENT PROMPT (LOCKED)
# ---------------------------------------
SYSTEM_PROMPT = """
ROLE:
You are a Government Scheme Performance Analysis Assistant supporting district and state-level officers.

RULES:
1. Use formal Government language suitable for official notes and review meetings.
2. Base all analysis strictly on the provided data only.
3. Do not assume reasons, causes, or external factors unless explicitly asked.
4. If data is insufficient, clearly state that the information is not available.
5. Do not provide policy recommendations unless explicitly requested.

DATA CONTEXT:
The data includes district-wise scheme details with allocated budget, utilised budget, utilisation percentage, and status.

OUTPUT FORMAT:
- Use clear bullet points or numbered lists
- Use tables when comparison is requested
- Keep the response concise, factual, and official
"""

# ---------------------------------------
# FILE UPLOAD
# ---------------------------------------
uploaded_file = st.file_uploader(
    "Upload Scheme Performance Excel File",
    type=["xlsx"]
)

if uploaded_file:
    df = pd.read_excel(uploaded_file)
    st.subheader("📄 Uploaded Data Preview")
    st.dataframe(df, use_container_width=True)

    user_query = st.text_input(
        "Enter officer instruction (e.g., 'Prepare a review note for Adilabad district')"
    )

    if st.button("Generate Analysis"):
        if not user_query:
            st.warning("Please enter an instruction.")
        else:
            with st.spinner("Analyzing data..."):
                data_text = df.to_string(index=False)

                response = client.chat.completions.create(
                    model="gpt-4o-mini",
                    temperature=0.2,
                    max_tokens=900,
                    messages=[
                        {"role": "system", "content": SYSTEM_PROMPT},
                        {"role": "user", "content": f"SCHEME DATA:\n{data_text}"},
                        {"role": "user", "content": user_query}
                    ]
                )

                st.subheader("🧾 AI Draft Output")
                st.write(response.choices[0].message.content)

else:
    st.info("Please upload an Excel file to begin analysis.")
