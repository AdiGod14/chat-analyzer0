import streamlit as st
import matplotlib.pyplot as plt
import preprocessor, helper
import seaborn as sns

# Set page config for layout and favicon
st.set_page_config(page_title="WhatsApp Chat Analyser", layout="wide", initial_sidebar_state="expanded")

st.title("Chat Analyser 📊")
st.sidebar.subheader("Upload Exported WhatsApp Chat")
uploaded_file = st.sidebar.file_uploader("Choose a file")

# Add image in sidebar for upload section
st.sidebar.image("img.png", use_column_width=True)

if uploaded_file is not None:
    # To read file as bytes:
    bytes_data = uploaded_file.getvalue()
    data = bytes_data.decode("utf-8")
    df = preprocessor.preprocess(data)

    # Fetch unique users
    user_list = df['user'].unique().tolist()
    user_list.sort()
    user_list.insert(0, "Overall")
    selected_user = st.sidebar.selectbox("Show analysis for", user_list)

    # Progress bar while analyzing
    if st.sidebar.button("Analyse"):
        with st.spinner('Analyzing...'):
            # Fetch statistics
            st.write("Analysis: ")
            num_messages, words, avg_words, media, links = helper.fetch_stats(selected_user, df)
            col1, col2, col3, col4, col5 = st.columns(5)

            with col1:
                st.subheader("Total Messages")
                st.title(num_messages)
            with col2:
                st.subheader("Total Words")
                st.title(words)
            with col3:
                st.subheader("Average words per message")
                st.title(avg_words)
            with col4:
                st.subheader("Media messages")
                st.title(media)
            with col5:
                st.subheader("Total Links Shared")
                st.title(links)

            # Tabs for organized display
            tab1, tab2, tab3, tab4, tab5, tab6, tab7, tab8 = st.tabs(["Busiest Users", "Word Cloud", "Most Common Words",
                                                                       "Emoji Count", "Timeline", "Daily Timeline",
                                                                       "Weekly Activity", "Weekly Heatmap"])

            with tab1:
                if selected_user == 'Overall':
                    st.title('Busiest Users')
                    x, new_df = helper.fetch_busy(df)
                    fig, ax = plt.subplots()

                    col1, col2 = st.columns(2)
                    with col1:
                        ax.bar(x.index, x.values, color='olive')
                        plt.xticks(rotation='vertical')
                        st.pyplot(fig)
                    with col2:
                        st.dataframe(new_df)

            with tab2:
                st.title("Word Cloud")
                df_wc = helper.create_wc(selected_user, df)
                fig, ax = plt.subplots()
                ax.imshow(df_wc)
                st.pyplot(fig)

            with tab3:
                st.title("Most Common Words")
                common_df = helper.common_words(selected_user, df)
                fig, ax = plt.subplots()
                ax.barh(common_df[0], common_df[1])
                st.pyplot(fig)

                st.title("Most Common Words (with stop words)")
                stop_common_df = helper.stop_common_words(selected_user, df)
                fig, ax = plt.subplots()
                ax.barh(stop_common_df[0], stop_common_df[1])
                st.pyplot(fig)

            with tab4:
                st.title("Emoji Count")
                col1, col2 = st.columns(2)
                emoji_df = helper.emoji_cnt(selected_user, df)
                with col1:
                    st.dataframe(emoji_df)
                with col2:
                    emoji_font_name = 'Segoe UI Emoji'
                    fig, ax = plt.subplots()
                    wedges, texts, autotexts = ax.pie(emoji_df[1].head(10), labels=emoji_df[0].head(10), autopct='%1.1f%%',
                                                      startangle=140)

                    for text in texts + autotexts:
                        text.set_fontname(emoji_font_name)
                    ax.axis('equal')
                    st.pyplot(fig)

            with tab5:
                st.title("Timeline")
                timeline = helper.monthly_timeline(selected_user, df)
                fig, ax = plt.subplots()
                ax.plot(timeline['time'], timeline['messages'])
                plt.xticks(rotation='vertical')
                st.pyplot(fig)

            with tab6:
                st.title("Daily Timeline")
                daily_timeline = helper.daily_timeline(selected_user, df)
                fig, ax = plt.subplots()
                ax.plot(daily_timeline['only_date'], daily_timeline['messages'], color='cyan')
                plt.xticks(rotation='vertical')
                st.pyplot(fig)

            with tab7:
                st.title("Weekly Activity")
                col1, col2 = st.columns(2)

                with col1:
                    st.header("Most Busy Day")
                    busy_day = helper.weekly_activity(selected_user, df)
                    fig, ax = plt.subplots()
                    ax.bar(busy_day.index, busy_day.values)
                    st.pyplot(fig)

                with col2:
                    st.header("Most Busy Month")
                    busy_month = helper.month_activity(selected_user, df)
                    fig, ax = plt.subplots()
                    ax.bar(busy_month.index, busy_month.values, color='maroon')
                    plt.xticks(rotation='vertical')
                    st.pyplot(fig)

            with tab8:
                st.title("Weekly Activity Heatmap")
                activity_heatmap = helper.heatmap(selected_user, df)
                fig, ax = plt.subplots()
                sns.set_style("darkgrid")  # Custom Seaborn style
                ax = sns.heatmap(activity_heatmap, cmap='coolwarm')
                st.pyplot(fig)

# About section with expander
with st.sidebar.expander("About this analyser"):
    st.write(
        "This is a WhatsApp Chat Analysis tool designed for informative purposes. I am working on including Sentiment Analysis in this. This application is a work in progress."
    )

# Custom CSS styles for fonts
st.markdown(
    """
    <style>
    .reportview-container {
        font-family: "Helvetica", sans-serif;
    }
    </style>
    """,
    unsafe_allow_html=True
)
