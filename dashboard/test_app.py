import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime
from collections import Counter
import re

# Page config
st.set_page_config(
    page_title="Ensemble Sentiment Analysis",
    page_icon="🚀",
    layout="wide"
)

# Load dataset
@st.cache_data
def load_data():
    return pd.read_csv('dataset_ensemble_v4.csv')

# Main dashboard
def main():
    st.title("🚀 Ensemble Sentiment Analysis Dashboard")
    st.markdown("**3-Model Voting System: SVM + Lexicon + IndoBERT | Accuracy: 93.2%**")
    
    df = load_data()
    
    # Sidebar navigation
    st.sidebar.title("📋 Navigation")
    page = st.sidebar.selectbox("Choose Page:", 
        ["📊 Overview", "🔍 Analytics", "📈 Dataset", "🎯 Model Comparison", 
         "📝 Text Analysis", "⏰ Timeline", "🎭 Emotion Analysis"])
    
    st.sidebar.markdown("---")
    st.sidebar.header("📊 Quick Stats")
    st.sidebar.metric("Accuracy", "93.2%")
    st.sidebar.metric("Total Data", f"{len(df):,}")
    st.sidebar.metric("Avg Confidence", f"{df['ensemble_confidence'].mean():.1%}")
    
    # Page routing
    if page == "📊 Overview":
        show_overview(df)
    elif page == "🔍 Analytics":
        show_analytics(df)
    elif page == "📈 Dataset":
        show_dataset(df)
    elif page == "🎯 Model Comparison":
        show_models(df)
    elif page == "📝 Text Analysis":
        show_text_analysis(df)
    elif page == "⏰ Timeline":
        show_timeline(df)
    elif page == "🎭 Emotion Analysis":
        show_emotion_analysis(df)

def show_overview(df):
    st.header("📊 Sentiment Overview")
    
    sentiment_counts = df['final_sentiment'].value_counts()
    total = len(df)
    
    # Metrics row
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Total Comments", f"{total:,}")
    with col2:
        st.metric("🔴 Negative", f"{sentiment_counts.get('negative', 0):,}", 
                 f"{sentiment_counts.get('negative', 0)/total*100:.1f}%")
    with col3:
        st.metric("🟡 Neutral", f"{sentiment_counts.get('neutral', 0):,}", 
                 f"{sentiment_counts.get('neutral', 0)/total*100:.1f}%")
    with col4:
        st.metric("🟢 Positive", f"{sentiment_counts.get('positive', 0):,}", 
                 f"{sentiment_counts.get('positive', 0)/total*100:.1f}%")
    
    # Charts row
    col1, col2 = st.columns(2)
    
    with col1:
        fig_pie = px.pie(
            values=sentiment_counts.values,
            names=sentiment_counts.index,
            title="Sentiment Distribution",
            color_discrete_map={'positive': '#00D4AA', 'negative': '#FF6B6B', 'neutral': '#4ECDC4'},
            hole=0.4
        )
        st.plotly_chart(fig_pie, use_container_width=True)
    
    with col2:
        fig_conf = px.histogram(df, x='ensemble_confidence', nbins=30,
                               title="Confidence Score Distribution",
                               color_discrete_sequence=['#667eea'])
        fig_conf.add_vline(x=df['ensemble_confidence'].mean(), line_dash="dash", 
                          annotation_text=f"Mean: {df['ensemble_confidence'].mean():.2f}")
        st.plotly_chart(fig_conf, use_container_width=True)
    
    # Confidence by sentiment
    st.subheader("📈 Confidence by Sentiment")
    fig_box = px.box(df, x='final_sentiment', y='ensemble_confidence', 
                    color='final_sentiment',
                    color_discrete_map={'positive': '#00D4AA', 'negative': '#FF6B6B', 'neutral': '#4ECDC4'},
                    title="Confidence Distribution per Sentiment")
    st.plotly_chart(fig_box, use_container_width=True)

def show_analytics(df):
    st.header("🔍 Advanced Analytics")
    
    # Model agreement
    df['all_agree'] = (df['original_sentiment'] == df['indobert_sentiment']) & \
                     (df['original_sentiment'] == df['context_aware_sentiment'])
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("🤝 Model Agreement")
        agree_counts = df['all_agree'].value_counts()
        fig_agree = px.pie(values=agree_counts.values, 
                          names=['Disagree', 'All Agree'] if False in agree_counts.index else ['All Agree', 'Disagree'],
                          title="Model Consensus Rate",
                          color_discrete_sequence=['#FF6B6B', '#00D4AA'])
        st.plotly_chart(fig_agree, use_container_width=True)
    
    with col2:
        st.subheader("🎯 Confidence Zones")
        df['conf_zone'] = pd.cut(df['ensemble_confidence'], 
                                bins=[0, 0.7, 0.85, 0.95, 1.0],
                                labels=['Low (<70%)', 'Medium (70-85%)', 'High (85-95%)', 'Very High (>95%)'])
        zone_counts = df['conf_zone'].value_counts()
        fig_zone = px.bar(x=zone_counts.index, y=zone_counts.values,
                         title="Predictions by Confidence Zone",
                         color=zone_counts.index,
                         color_discrete_sequence=['#FF6B6B', '#FFD93D', '#6BCB77', '#00D4AA'])
        st.plotly_chart(fig_zone, use_container_width=True)
    
    # Heatmap: Sentiment vs Confidence
    st.subheader("🔥 Sentiment-Confidence Heatmap")
    df['conf_bin'] = pd.cut(df['ensemble_confidence'], bins=10)
    heatmap_data = pd.crosstab(df['final_sentiment'], df['conf_bin'])
    
    fig_heat = px.imshow(heatmap_data, 
                        title="Sentiment Distribution Across Confidence Levels",
                        labels=dict(x="Confidence Range", y="Sentiment", color="Count"),
                        color_continuous_scale='Blues')
    st.plotly_chart(fig_heat, use_container_width=True)

def show_dataset(df):
    st.header("📈 Dataset Explorer")
    
    col1, col2, col3 = st.columns(3)
    with col1:
        sentiment_filter = st.selectbox("Sentiment:", ['All'] + list(df['final_sentiment'].unique()))
    with col2:
        confidence_min = st.slider("Min Confidence:", 0.0, 1.0, 0.8, 0.05)
    with col3:
        search_text = st.text_input("Search text:", "")
    
    filtered_df = df.copy()
    if sentiment_filter != 'All':
        filtered_df = filtered_df[filtered_df['final_sentiment'] == sentiment_filter]
    filtered_df = filtered_df[filtered_df['ensemble_confidence'] >= confidence_min]
    if search_text:
        filtered_df = filtered_df[filtered_df['text'].str.contains(search_text, case=False, na=False)]
    
    st.write(f"📊 Showing {len(filtered_df):,} of {len(df):,} comments")
    
    display_cols = ['text', 'final_sentiment', 'ensemble_confidence', 
                   'original_sentiment', 'indobert_sentiment', 'context_aware_sentiment']
    st.dataframe(filtered_df.head(100)[display_cols], use_container_width=True)

def show_models(df):
    st.header("🎯 Model Comparison")
    
    # Performance comparison
    col1, col2 = st.columns(2)
    
    with col1:
        models_data = pd.DataFrame({
            'Model': ['SVM', 'Lexicon', 'IndoBERT', 'Ensemble'],
            'Accuracy': [85.3, 82.1, 91.0, 93.2]
        })
        fig = px.bar(models_data, x='Model', y='Accuracy', text='Accuracy',
                    title="Model Accuracy Comparison",
                    color='Accuracy', color_continuous_scale='Greens')
        fig.update_traces(texttemplate='%{text}%', textposition='outside')
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        # Voting patterns
        patterns = []
        for _, row in df.head(2000).iterrows():
            p = f"{row['original_sentiment'][0].upper()}-{row['context_aware_sentiment'][0].upper()}-{row['indobert_sentiment'][0].upper()}"
            patterns.append(p)
        pattern_counts = pd.Series(patterns).value_counts().head(8)
        
        fig_pattern = px.bar(y=pattern_counts.index, x=pattern_counts.values, orientation='h',
                            title="Top Voting Patterns (SVM-Lex-BERT)",
                            labels={'x': 'Count', 'y': 'Pattern'})
        st.plotly_chart(fig_pattern, use_container_width=True)
    
    # Confusion-style matrix
    st.subheader("🔄 Model Agreement Matrix")
    
    agreement_data = {
        'Model Pair': ['SVM vs IndoBERT', 'SVM vs Lexicon', 'IndoBERT vs Lexicon'],
        'Agreement %': [
            (df['original_sentiment'] == df['indobert_sentiment']).mean() * 100,
            (df['original_sentiment'] == df['context_aware_sentiment']).mean() * 100,
            (df['indobert_sentiment'] == df['context_aware_sentiment']).mean() * 100
        ]
    }
    fig_agree = px.bar(agreement_data, x='Model Pair', y='Agreement %', text='Agreement %',
                      title="Pairwise Model Agreement",
                      color='Agreement %', color_continuous_scale='RdYlGn')
    fig_agree.update_traces(texttemplate='%{text:.1f}%', textposition='outside')
    st.plotly_chart(fig_agree, use_container_width=True)

def show_text_analysis(df):
    st.header("📝 Text Analysis")
    
    # Word frequency by sentiment
    st.subheader("🔤 Top Words by Sentiment")
    
    sentiment_choice = st.selectbox("Select Sentiment:", df['final_sentiment'].unique())
    
    texts = ' '.join(df[df['final_sentiment'] == sentiment_choice]['text'].astype(str).tolist())
    words = re.findall(r'\b[a-zA-Z]{3,}\b', texts.lower())
    
    # Remove common stopwords
    stopwords = {'yang', 'dan', 'ini', 'itu', 'untuk', 'dengan', 'tidak', 'ada', 'dari', 'akan', 
                'sudah', 'bisa', 'juga', 'saja', 'harus', 'lebih', 'kalau', 'karena', 'tapi', 'aja'}
    words = [w for w in words if w not in stopwords]
    
    word_freq = Counter(words).most_common(20)
    
    col1, col2 = st.columns(2)
    
    with col1:
        fig_words = px.bar(x=[w[1] for w in word_freq], y=[w[0] for w in word_freq],
                          orientation='h', title=f"Top 20 Words - {sentiment_choice.upper()}",
                          labels={'x': 'Frequency', 'y': 'Word'})
        fig_words.update_layout(yaxis={'categoryorder':'total ascending'})
        st.plotly_chart(fig_words, use_container_width=True)
    
    with col2:
        # Text length analysis
        df['text_length'] = df['text'].str.len()
        fig_len = px.histogram(df, x='text_length', color='final_sentiment',
                              title="Comment Length Distribution",
                              color_discrete_map={'positive': '#00D4AA', 'negative': '#FF6B6B', 'neutral': '#4ECDC4'},
                              nbins=30)
        st.plotly_chart(fig_len, use_container_width=True)
    
    # Sample comments
    st.subheader(f"📄 Sample {sentiment_choice.upper()} Comments")
    samples = df[df['final_sentiment'] == sentiment_choice].sample(min(5, len(df[df['final_sentiment'] == sentiment_choice])))
    for _, row in samples.iterrows():
        st.info(f"**[{row['ensemble_confidence']:.1%}]** {row['text'][:200]}...")

def show_timeline(df):
    st.header("⏰ Timeline Analysis")
    
    if 'published_at' in df.columns:
        df['date'] = pd.to_datetime(df['published_at']).dt.date
        
        # Daily sentiment trend
        daily_sentiment = df.groupby(['date', 'final_sentiment']).size().unstack(fill_value=0)
        
        fig_timeline = px.line(daily_sentiment, title="Daily Sentiment Trend",
                              labels={'value': 'Count', 'date': 'Date'})
        st.plotly_chart(fig_timeline, use_container_width=True)
        
        # Sentiment ratio over time
        st.subheader("📊 Sentiment Ratio Over Time")
        daily_total = daily_sentiment.sum(axis=1)
        daily_ratio = daily_sentiment.div(daily_total, axis=0) * 100
        
        fig_ratio = px.area(daily_ratio, title="Sentiment Proportion Over Time (%)",
                           color_discrete_map={'positive': '#00D4AA', 'negative': '#FF6B6B', 'neutral': '#4ECDC4'})
        st.plotly_chart(fig_ratio, use_container_width=True)
    else:
        st.warning("Timeline data not available (no published_at column)")

def show_emotion_analysis(df):
    st.header("🎭 Emotion Analysis")
    
    if 'emotion' in df.columns:
        # Emotion distribution
        emotion_counts = df['emotion'].value_counts().head(10)
        
        col1, col2 = st.columns(2)
        
        with col1:
            fig_emotion = px.pie(values=emotion_counts.values, names=emotion_counts.index,
                                title="Top 10 Emotions Detected", hole=0.3)
            st.plotly_chart(fig_emotion, use_container_width=True)
        
        with col2:
            # Emotion vs Sentiment
            emotion_sentiment = pd.crosstab(df['emotion'], df['final_sentiment'])
            emotion_sentiment = emotion_sentiment.head(8)  # Top 8 emotions
            
            fig_es = px.bar(emotion_sentiment, barmode='group',
                           title="Emotion vs Sentiment Distribution")
            st.plotly_chart(fig_es, use_container_width=True)
        
        # Emotion-Confidence relationship
        st.subheader("🎯 Emotion Confidence Analysis")
        emotion_conf = df.groupby('emotion')['ensemble_confidence'].mean().sort_values(ascending=False).head(10)
        
        fig_ec = px.bar(x=emotion_conf.index, y=emotion_conf.values,
                       title="Average Confidence by Emotion",
                       labels={'x': 'Emotion', 'y': 'Avg Confidence'})
        st.plotly_chart(fig_ec, use_container_width=True)
    else:
        st.warning("Emotion data not available")

if __name__ == "__main__":
    main()
