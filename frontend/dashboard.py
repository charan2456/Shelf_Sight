import streamlit as st
import requests
import pandas as pd
from PIL import Image
import io
import json
import os

st.set_page_config(page_title="ShelfSight Executive Dashboard", layout="wide")

st.title("ShelfSight | Retail AI Platform")
st.markdown("---")

# API Configuration - Production environment handling
API_URL = os.getenv("API_URL", "http://localhost:8000/api/v1")

tabs = st.tabs(["Real-time Analysis", "Historical Trends", "Data Explorer"])

with tabs[0]:
    st.header("Upload Shelf Image")
    uploaded_file = st.file_uploader("Choose a high-resolution shelf photo...", type=["jpg", "jpeg", "png"])
    
    if uploaded_file:
        col1, col2 = st.columns([1, 1])
        
        with col1:
            st.image(uploaded_file, caption="Original Image", use_column_width=True)
            
        with col2:
            if st.button("Run AI Analysis", type="primary"):
                with st.spinner("Executing Tiled Inference & Geometry Engine..."):
                    files = {"file": uploaded_file.getvalue()}
                    response = requests.post(f"{API_URL}/analyze", files=files)
                    
                    if response.status_code == 200:
                        data = response.json()
                        st.success("Analysis Complete!")
                        
                        # Display Elite Metrics
                        m1, m2, m3 = st.columns(3)
                        m1.metric("SKU Count", data["sku_count"])
                        m2.metric("Spatial Density", f"{data['spatial_analysis']['density_score']*100:.1f}%")
                        m3.metric("Gaps Detected", data["spatial_analysis"]["estimated_gaps"])
                        
                        st.json(data)
                    else:
                        st.error(f"Analysis failed: {response.text}")

with tabs[1]:
    st.header("Inventory Accuracy Trends")
    if st.button("Fetch Historical Data"):
        response = requests.get(f"{API_URL}/history")
        if response.status_code == 200:
            history = response.json()
            if history:
                df = pd.DataFrame(history)
                # Display a nice trend chart
                st.line_chart(df.set_index("timestamp")["sku_count"])
                st.table(df[["image_id", "timestamp", "sku_count"]])
            else:
                st.info("No historical data found.")

with tabs[2]:
    st.info("Exploration mode for individual SKU segments and confidence heatmaps.")
