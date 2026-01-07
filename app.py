import streamlit as st
import os
import json
import pandas as pd
from dotenv import load_dotenv
from src.extractor import DocumentExtractor
from src.file_manager import FileManager

# Load environment variables
load_dotenv()

# Page Configuration
st.set_page_config(
    page_title="Document Extractor AI",
    page_icon="📄",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
    <style>
    .stButton>button {
        width: 100%;
        border-radius: 8px;
        font-weight: 600;
    }
    div[data-testid="stExpander"] div[role="button"] p {
        font-size: 1rem;
        font-weight: 600;
    }
    .reportview-container {
        background: #f0f2f6;
    }
    </style>
""", unsafe_allow_html=True)

# Initialize Services
if 'file_manager' not in st.session_state:
    st.session_state.file_manager = FileManager()



# --- Sidebar: Configuration ---
with st.sidebar:
    st.title("⚙️ Configuration")
    
    st.subheader("Model Provider")
    provider = st.radio("Select Provider", ["Groq (Llama 4 Scout)", "Gemini (Google)"], horizontal=True)
    
    st.subheader("API Access")
    if provider == "Groq (Llama 4 Scout)":
        api_key_input = st.text_input("Groq API Key", type="password", key="groq_key_input")
        api_key = api_key_input if api_key_input else os.getenv("GROQ_API_KEY")
        if not api_key:
            st.error("⚠️ Groq API Key is required.")
            st.stop()
        extractor = DocumentExtractor(api_key=api_key, provider="groq")
        st.success("✅ Groq Connected")
    else:
        gemini_key_input = st.text_input("Gemini API Key", type="password", key="gemini_key_input")
        gemini_key = gemini_key_input if gemini_key_input else os.getenv("GEMINI_API_KEY")
        if not gemini_key:
            st.error("⚠️ Gemini API Key is required.")
            st.stop()
        extractor = DocumentExtractor(api_key=None, provider="gemini", gemini_api_key=gemini_key)
        st.success("✅ Gemini Connected")
    
    st.markdown("---")


# --- Main Content ---
st.title("📄 Document Extractor AI")
st.markdown("Transform your documents (PDF, DOCX, TXT, Images) into structured data using **Llama Vision**.")

tabs = st.tabs(["📤 Extract", "💾 Saved Records"])

# --- Tab 1: Extraction ---
with tabs[0]:
    col1, col2 = st.columns([1, 2])
    
    with col1:
        st.subheader("1. Setup")
        uploaded_file = st.file_uploader("Upload Document", type=["pdf", "docx", "txt", "jpg", "jpeg", "png"])
        
        with st.expander("Custom Fields (Optional)"):
            st.caption("Leave empty to automatically extract all relevant fields.")
            custom_fields_input = st.text_input("Add specific fields (comma separated)", placeholder="e.g. Validator Name, Tax ID")
            custom_fields = [f.strip() for f in custom_fields_input.split(',')] if custom_fields_input else []

    with col2:
        st.subheader("2. Preview & Process")
        if uploaded_file:
            # File Preview
            file_bytes = uploaded_file.read()
            
            if uploaded_file.type.startswith('image'):
                st.image(file_bytes, caption="Document Preview", use_container_width=True)
            else:
                st.info(f"📄 {uploaded_file.name} ready for processing.")

            # Processing Action
            if st.button("🚀 Extract Data", type="primary"):
                with st.status("🤖 Processing Document...", expanded=True) as status:
                    st.write("Reading file content...")
                    status.update(label="Analyzing with Llama AI...", state="running")
                    
                    extracted_data = extractor.process_file(uploaded_file.name, file_bytes, custom_fields)
                    
                    if "error" in extracted_data:
                        status.update(label="Extraction Failed", state="error")
                        st.error(f"❌ {extracted_data['error']}")
                    else:
                        status.update(label="Extraction Complete!", state="complete")
                        st.session_state.current_data = extracted_data
                        st.session_state.current_filename = uploaded_file.name
                        st.rerun()

    # --- Result Section ---
    if 'current_data' in st.session_state:
        st.divider()
        st.subheader("3. Review & Save")
        
        with st.form("data_review_form"):
            data = st.session_state.current_data
            
            # Convert QueryDict/Dict to DataFrame for editing
            df_data = [{"Field": k, "Value": str(v) if v is not None else ""} for k, v in data.items()]
            
            st.info("💡 Tip: You can edit values, rename fields, and **delete rows** (select row and press Del) below.")
            
            edited_df = st.data_editor(
                df_data,
                num_rows="dynamic",
                column_config={
                    "Field": st.column_config.TextColumn("Field Name", required=True),
                    "Value": st.column_config.TextColumn("Extracted Value", required=True)
                },
                use_container_width=True,
                hide_index=True
            )
            
            # Convert back to dictionary
            edited_data = {row["Field"]: row["Value"] for row in edited_df}
            
            st.markdown("---")
            submit_col1, submit_col2 = st.columns([1, 3])
            with submit_col1:
                # Save as File Logic
                if st.form_submit_button("💾 Save as File", type="primary"):
                    saved_name = st.session_state.file_manager.save_record(st.session_state.current_filename, edited_data)
                    st.success(f"Record saved as '{saved_name}.json'!")
                    st.session_state.last_saved_data = edited_data
            



# --- Tab 2: Saved Records (File System) ---
with tabs[1]:
    st.subheader("📂 Saved Records")
    
    # List all files
    records = st.session_state.file_manager.list_records()
    
    if records:
        for rec in records:
            filename = rec['filename']
            file_path = rec['path']
            # Create a container for each file
            with st.container():
                col_name, col_actions = st.columns([3, 1])
                
                with col_name:
                    with st.expander(f"📄 {filename} (Saved: {rec['created_at']})"):
                        # Read data when expanded to avoid loading everything at once
                        file_data = st.session_state.file_manager.read_record(filename)
                        if file_data:
                            st.json(file_data)
                            
                            # Download Buttons inside the View
                            dl_col1, dl_col2 = st.columns(2)
                            with dl_col1:
                                # Prepare Excel
                                excel_path = st.session_state.file_manager.export_to_excel(file_data, filename.replace(".json", ""))
                                if excel_path:
                                    with open(excel_path, "rb") as f:
                                        st.download_button(
                                            f"📥 Download Excel", 
                                            f, 
                                            file_name=f"{filename.replace('.json', '')}.xlsx",
                                            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                                            key=f"dl_xls_{filename}"
                                        )
                            with dl_col2:
                                # Download JSON
                                st.download_button(
                                    "📥 Download JSON", 
                                    data=json.dumps(file_data, indent=4), 
                                    file_name=filename, 
                                    mime="application/json",
                                    key=f"dl_json_{filename}"
                                )
                
                with col_actions:
                    # Rename Action
                    new_name = st.text_input(f"Rename {filename}", placeholder="New Name", key=f"rename_{filename}", label_visibility="collapsed")
                    if st.button("Rename", key=f"btn_rename_{filename}"):
                        if new_name:
                            success = st.session_state.file_manager.rename_record(filename, new_name)
                            if success:
                                st.success("Renamed!")
                                st.rerun()
                            else:
                                st.error("Failed.")
                    
                    # Delete Action
                    if st.button("🗑️ Delete", key=f"btn_del_{filename}", type="secondary"):
                        st.session_state.file_manager.delete_record(filename)
                        st.warning("Deleted!")
                        st.rerun()
                
                st.divider()
    else:
        st.info("No saved records found. Extract some documents to see them here!")
