import streamlit as st
from summarizer import (
    get_summary_from_url,
    setup_summarizer_deps,
    get_summary_from_file,
    get_video_metadata)

@st.cache_resource
def perform_initial_setup():
    setup_summarizer_deps()
    
perform_initial_setup()

st.set_page_config(
    page_title="Podcast Essentials",
    page_icon="🎙️",
    layout="wide",
    initial_sidebar_state="expanded"
)

def run():
    with st.sidebar:
        st.header("⚙️ Configuration")
        mode = st.radio("Input Source", ["YouTube URL", "Transcript File"])
        st.divider()
        
        length = st.select_slider(
            "Summary Detail Level",
            options=["Very Brief", "Brief", "Balanced", "Detailed", "Comprehensive"],
            value="Balanced"
        )
        
        length_map = {
            "Very Brief": 2,
            "Brief": 3,
            "Balanced": 5,
            "Detailed": 8,
            "Comprehensive": 10
        }
        sentence_count = length_map[length]
        
        st.caption(f"Target length: ~{sentence_count} sentences")
    st.markdown(
        """
        <h1 style='text-align: center; margin-bottom: 2rem;'>Podcast Essentials</h1>
        """, 
        unsafe_allow_html=True
    )

    _, col_input, _ = st.columns([1, 2, 1])
    url = None

    with col_input:
        if mode == "YouTube URL":
            url = st.text_input(
                "Paste YouTube Link", 
                placeholder="https://youtube.com/watch?v=...", 
                help="Paste the full URL of the podcast video"
            )
            uploaded = None
        else:
            uploaded = st.file_uploader("Upload Transcript", type=["txt"])
            url = None

    _, col_btn, _ = st.columns([5, 2, 5])
    
    with col_btn:
        st.write("") 
        summarize_btn = st.button("✨ Generate Summary", type="primary", use_container_width=True)

    if summarize_btn:
        if not url and not uploaded:
            with col_input:
                st.error("Please provide a source first.")
            return
        st.divider()
        
        metadata = get_video_metadata(url)
        res_col1, res_col2 = st.columns([1, 2])
        
        with res_col1:
            if uploaded == None:
                st.subheader("Video Info")
                
                if metadata:
                    if metadata['thumbnail']:
                        st.image(metadata['thumbnail'], use_container_width=True)
                    
                    st.markdown(f"**{metadata['title']}**")
                    st.caption(f"Channel: {metadata['author']}")
                    st.markdown(f"[▶️ Watch on YouTube]({url})")
                else:
                    st.warning("Could not fetch video info.")

        summary_items = []
        full_transcript_text = ""
        
        with res_col2:
            st.subheader("📝 Summary")
            
            
            
            with st.status("Processing...", expanded=True) as status:
                
                st.write("Generating summary...")
                
                if mode == "YouTube URL":
                    summary_items, full_transcript_text = get_summary_from_url(url, sentence_count)
                else:
                    summary_items = get_summary_from_file(uploaded, sentence_count)

                st.write("Formatting output...")
                
                formatted_summary = "\n".join(
                            [f"- **{item['time']}**: {item['text']}" if item['time'] not in [None, "N/A"] else f"- {item['text']}"
                            for item in summary_items])
                
                
                status.update(label="Complete!", state="complete", expanded=False)
            
            st.info(formatted_summary)
                
            if full_transcript_text:
                st.download_button(
                    label="📄 Download Full Transcript",
                    data=full_transcript_text,
                    file_name="transcript.txt",
                    mime="text/plain"
                )

if __name__ == "__main__":
    run()