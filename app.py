import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from wordcloud import WordCloud
import re
import nltk
from nltk.corpus import stopwords
from arabic_reshaper import reshape
from bidi.algorithm import get_display

# تحميل الأدوات اللازمة لمعالجة اللغة
nltk.download('stopwords')
stop_words = set(stopwords.words('arabic'))

# دالة لتنظيف النص العربي (مقتبسة من مشروعك)
def clean_text(text):
    text = re.sub(r'[^\w\s]', '', str(text))  # إزالة الرموز
    text = re.sub(r'\d+', '', text)           # إزالة الأرقام
    words = text.split()
    words = [w for words in words if w not in stop_words] # إزالة كلمات التوقف
    return " ".join(words)

# دالة لإصلاح عرض اللغة العربية في الرسوم البيانية
def fix_arabic(text):
    return get_display(reshape(text))

# إعدادات الصفحة
st.set_page_config(page_title="تحليل مشاعر العملاء", layout="wide")

st.title("📊 لوحة تحكم تحليل مشاعر مراجعات العملاء")
st.write("هذا التطبيق يقوم بتحليل المراجعات واستخراج رؤى تفاعلية.")

# رفع الملف
uploaded_file = st.sidebar.file_uploader("قم برفع ملف البيانات (CSV)", type=["csv"])

if uploaded_file is not None:
    df = pd.read_csv(uploaded_file)
    
    # معالجة سريعة للبيانات
    if 'Score' in df.columns and 'Text' in df.columns:
        # تصنيف المشاعر بناءً على الـ Score
        def get_sentiment(score):
            if score > 3: return 'Positive'
            elif score == 3: return 'Neutral'
            else: return 'Negative'
            
        df['Sentiment'] = df['Score'].apply(get_sentiment)
        df['Cleaned_Text'] = df['Text'].apply(clean_text)

        # عرض عينة من البيانات
        if st.checkbox("عرض عينة من البيانات"):
            st.write(df.head())

        # تقسيم الصفحة لأعمدة
        col1, col2 = st.columns(2)

        with col1:
            st.subheader("📈 توزيع التقييمات")
            fig, ax = plt.subplots()
            sns.countplot(data=df, x='Score', palette='viridis', ax=ax)
            ax.set_title(fix_arabic('توزيع تقييمات العملاء'))
            st.pyplot(fig)

        with col2:
            st.subheader("🥧 نسبة رضا العملاء")
            sentiment_counts = df['Sentiment'].value_counts()
            fig, ax = plt.subplots()
            ax.pie(sentiment_counts, labels=sentiment_counts.index, autopct='%1.1f%%', colors=['#66b3ff','#99ff99','#ff9999'])
            st.pyplot(fig)

        # سحابة الكلمات
        st.subheader("☁️ سحابة الكلمات (الأكثر تكراراً)")
        all_words = ' '.join([text for text in df['Cleaned_Text']])
        if all_words:
            # معالجة الكلمات العربية للسحابة
            reshaped_text = reshape(all_words)
            bidi_text = get_display(reshaped_text)
            
            wordcloud = WordCloud(font_path='Arial', # تأكد من وجود خط يدعم العربية
                                  width=800, height=400, 
                                  background_color='white').generate(bidi_text)
            fig, ax = plt.subplots(figsize=(10, 5))
            ax.imshow(wordcloud, interpolation='bilinear')
            ax.axis('off')
            st.pyplot(fig)
    else:
        st.error("تأكد أن الملف يحتوي على أعمدة باسم 'Score' و 'Text'")
else:
    st.info("💡 يرجى رفع ملف CSV من القائمة الجانبية للبدء.")